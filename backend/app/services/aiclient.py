import json
import os
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .. import config
from . import keys

MAX_TURNS = 6


class NotConfigured(Exception):
    pass


class ModelError(Exception):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def open_keyed(req: urllib.request.Request, timeout: float):
    return urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout)


def moved(e: urllib.error.HTTPError) -> str:
    """What to say for a redirect answer, or "" for any other status."""
    if not 300 <= e.code < 400:
        return ""
    target = urllib.parse.urljoin(e.url, e.headers.get("Location") or "")
    return f"the address redirects to {urllib.parse.urlsplit(target).hostname}; set that address if it is right"


def settings_path():
    return config.DATA_DIR / "settings.json"


def load_settings() -> dict:
    try:
        return json.loads(settings_path().read_text("utf-8"))
    except (OSError, ValueError):
        return {}


SETTINGS = threading.RLock()


def save_settings(data: dict) -> None:
    config.ensure_data_dir()
    p = settings_path()
    with SETTINGS:
        fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=".settings-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f)
            os.replace(tmp, p)
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise


def _file_secret(group: str | None, field: str):
    def read() -> str | None:
        s = load_settings()
        return ((s.get(group) or {}) if group else s).get(field) or None

    def write(value: str) -> None:
        with SETTINGS:
            s = load_settings()
            (s.setdefault(group, {}) if group else s)[field] = value
            save_settings(s)

    def clear() -> None:
        with SETTINGS:
            s = load_settings()
            box = (s.get(group) or {}) if group else s
            if field in box:
                box.pop(field)
                save_settings(s)

    return read, write, clear


def api_token() -> str:
    return keys.get(keys.API)


def api_token_state() -> tuple[bool, str]:
    held, _, said = keys.summary(keys.API)
    return held or bool(said), said


def set_api_token(value: str) -> None:
    keys.put(keys.API, value)


def endpoint() -> dict:
    from . import providers

    p = providers.active()
    if not p:
        raise NotConfigured("No model provider is chosen. Choose one and its model in the assistant's provider settings; the key stays in the system password store or the engine process's data folder, never in the workbook.")
    wire = providers.wire(p, p["model"])
    path = {"messages": "/messages", "responses": "/responses"}.get(wire, "/chat/completions")
    try:
        headers = providers.headers(p, path)
    except providers.ProviderError as e:
        raise ModelError(str(e))
    return {"kind": wire, "url": providers.url(p, path), "model": p["model"], "headers": headers}


def post(url: str, headers: dict, body: dict) -> dict:
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers}, method="POST")
    try:
        with open_keyed(req, 60) as r:
            return json.loads(r.read(8 * 1024 * 1024))
    except urllib.error.HTTPError as e:
        if moved(e):
            raise ModelError(f"the model endpoint: {moved(e)}")
        raise ModelError(f"the model endpoint answered {e.code}: {e.read(300).decode('utf-8', 'replace')}")
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise ModelError(f"the model endpoint could not be reached: {e}")


def _args(raw) -> dict:
    if isinstance(raw, dict):
        return raw
    try:
        value = json.loads(str(raw or "{}"))
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def turn(ai: dict, system: str, messages: list, tools: list) -> dict:
    if ai["kind"] == "messages":
        body = {"model": ai["model"], "max_tokens": 2048, "system": system, "messages": messages}
        if tools:
            body["tools"] = [{"name": t["name"], "description": t["description"], "input_schema": t["parameters"]} for t in tools]
        out = post(ai["url"], ai["headers"], body)
        text = "".join(b.get("text", "") for b in out.get("content", []) if b.get("type") == "text")
        calls = [{"id": b["id"], "name": b["name"], "args": b.get("input", {})} for b in out.get("content", []) if b.get("type") == "tool_use"]
        return {"text": text, "calls": calls, "raw": {"role": "assistant", "content": out.get("content", [])}}
    if ai["kind"] == "responses":
        body = {"model": ai["model"], "instructions": system, "input": messages}
        if tools:
            body["tools"] = [{"type": "function", **t} for t in tools]
        out = post(ai["url"], ai["headers"], body)
        items = [o for o in out.get("output") or [] if isinstance(o, dict)]
        text = "".join(c.get("text", "") for o in items if o.get("type") == "message" for c in o.get("content") or [] if isinstance(c, dict))
        calls = [{"id": o["call_id"], "name": o["name"], "args": _args(o.get("arguments"))} for o in items if o.get("type") == "function_call" and o.get("call_id") and o.get("name")]
        return {"text": text, "calls": calls, "raw": items}
    body = {"model": ai["model"], "messages": [{"role": "system", "content": system}] + messages}
    if tools:
        body["tools"] = [{"type": "function", "function": t} for t in tools]
    out = post(ai["url"], ai["headers"], body)
    try:
        msg = out["choices"][0]["message"]
    except (KeyError, IndexError, TypeError):
        raise ModelError("the model endpoint answered in a shape FormCel does not read")
    calls = [{"id": c["id"], "name": c["function"]["name"], "args": _args(c["function"].get("arguments"))} for c in msg.get("tool_calls") or []]
    return {"text": msg.get("content") or "", "calls": calls, "raw": msg}


def add_results(ai: dict, messages: list, reply: dict, results: list[tuple[str, str]]) -> None:
    if ai["kind"] == "responses":
        messages.extend(reply["raw"])
        messages.extend({"type": "function_call_output", "call_id": i, "output": c} for i, c in results)
        return
    messages.append(reply["raw"])
    if ai["kind"] == "messages":
        messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": i, "content": c} for i, c in results]})
    else:
        for i, c in results:
            messages.append({"role": "tool", "tool_call_id": i, "content": c})


def cell_answer(prompt: str, data: list[str]) -> str:
    from .hostcalls import esc

    ai = endpoint()
    if not prompt.strip():
        raise NotConfigured("AI needs a prompt as its first argument.")
    system = "You answer inside one spreadsheet cell. Reply with the answer only: no preamble, no markdown, one short line unless the prompt asks for more."
    content = prompt
    for n, block in enumerate(data, 1):
        content += f"\n\nData {n} (tab separated rows):\n{block}" if len(data) > 1 else f"\n\nData (tab separated rows):\n{block}"
    try:
        reply = turn(ai, system, [{"role": "user", "content": content}], [])
    except ModelError as e:
        raise NotConfigured(str(e))
    return "t:" + esc(reply["text"].strip())


TOOLS = [
    {"name": "read_range", "description": "Read the values and formulas of a range in the open workbook, for example Sheet1!A1:D20.", "parameters": {"type": "object", "properties": {"range": {"type": "string"}}, "required": ["range"]}},
    {"name": "create_chart", "description": "Propose a chart of a range, for example Sheet1!A1:C12 with a header row. The user decides whether to insert it. Types: column, column-stacked, bar, bar-stacked, line, area, pie, doughnut, scatter, histogram, waterfall, funnel, radar.", "parameters": {"type": "object", "properties": {"sheet": {"type": "string"}, "range": {"type": "string"}, "type": {"type": "string"}, "title": {"type": "string"}, "byRows": {"type": "boolean"}}, "required": ["range", "type"]}},
    {"name": "create_pivot", "description": "Propose a PivotTable over a source range with a header row, for example Sheet1!A1:D200. rows and cols are field names, values lists {field, func} with func one of sum, count, average, max, min. The user decides whether to build it on a new sheet.", "parameters": {"type": "object", "properties": {"source": {"type": "string"}, "rows": {"type": "array", "items": {"type": "string"}}, "cols": {"type": "array", "items": {"type": "string"}}, "values": {"type": "array", "items": {"type": "object", "properties": {"field": {"type": "string"}, "func": {"type": "string"}}, "required": ["field"]}}, "note": {"type": "string"}}, "required": ["source", "values"]}},
    {"name": "propose_cells", "description": "Propose writing cells starting at a top-left cell. Each value is text, a number, or a formula starting with =. The user decides whether to apply it.", "parameters": {"type": "object", "properties": {"sheet": {"type": "string"}, "start": {"type": "string"}, "rows": {"type": "array", "items": {"type": "array", "items": {"type": ["string", "number"]}}}, "note": {"type": "string"}}, "required": ["start", "rows"]}},
]


def assist(prompt: str, context: dict, read_range) -> dict:
    ai = endpoint()
    system = (
        "You are the assistant inside FormCel, a spreadsheet app. The user has a workbook open. "
        "Use read_range to look at cells and propose_cells to suggest formulas, generated tables, or filled columns; use create_chart and create_pivot when asked for a chart or a PivotTable; the user applies proposals themselves. "
        "Formulas use Excel syntax. Keep replies short. "
        f"Workbook sheets: {', '.join(context.get('sheets', []))}. Active sheet: {context.get('sheet', '')}. Selection: {context.get('selection', '')}."
    )
    selection = context.get("selected")
    if selection:
        system += "\nSelected cells (formulas or values, tab separated rows):\n" + selection
    messages: list = [{"role": "user", "content": prompt}]
    proposals: list[dict] = []
    charts: list[dict] = []
    pivots: list[dict] = []
    text = ""
    for _ in range(MAX_TURNS):
        reply = turn(ai, system, messages, TOOLS)
        text = reply["text"] or text
        if not reply["calls"]:
            break
        results = []
        for c in reply["calls"]:
            if c["name"] == "read_range":
                try:
                    results.append((c["id"], read_range(str(c["args"].get("range", "")))))
                except ValueError as e:
                    results.append((c["id"], f"error: {e}"))
            elif c["name"] == "propose_cells":
                a = c["args"]
                proposals.append({"sheet": a.get("sheet") or context.get("sheet", ""), "start": a.get("start", "A1"), "rows": a.get("rows", []), "note": a.get("note", "")})
                results.append((c["id"], "recorded; the user will decide whether to apply it"))
            elif c["name"] == "create_chart":
                a = c["args"]
                charts.append({"sheet": a.get("sheet") or context.get("sheet", ""), "range": str(a.get("range", "")), "type": str(a.get("type", "column")), "title": str(a.get("title", "")), "byRows": bool(a.get("byRows")), "note": str(a.get("title") or a.get("type") or "chart")})
                results.append((c["id"], "recorded; the user will decide whether to insert it"))
            elif c["name"] == "create_pivot":
                a = c["args"]
                pivots.append({"source": str(a.get("source", "")), "rows": [str(x) for x in a.get("rows", [])], "cols": [str(x) for x in a.get("cols", [])], "values": [{"field": str(v.get("field", "")), "func": str(v.get("func", "sum"))} for v in a.get("values", []) if isinstance(v, dict)], "note": str(a.get("note", ""))})
                results.append((c["id"], "recorded; the user will decide whether to build it"))
            else:
                results.append((c["id"], "unknown tool"))
        add_results(ai, messages, reply, results)
    return {"text": text, "proposals": proposals, "charts": charts, "pivots": pivots}
