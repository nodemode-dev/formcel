import asyncio
import hashlib
import json
import re
import secrets
import time
import unicodedata
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .. import config
from ..services import agent_programs, agents, bridge
from ..version import VERSION
from . import commands
from .terminal import require_local

router = APIRouter()

SUPPORTED = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
INSTRUCTIONS = ("FormCel is a spreadsheet app open on this computer. Every action in its window is a command: find one with "
                "list_commands, read it with describe_command, and run it in the open window with run_command. The person sees "
                "every change happen and is asked in the window before each run_command from an outside agent. Commands take no "
                "file or folder paths from agents: database commands use the workbook's own database. The terminal, Claude Code "
                "and chat commands are the person's own and are refused.")
SWITCH = "Allow outside agents in FormCel's Preferences, Trust Center"
DECLINE_SECONDS = 120
CONSENT_SECONDS = 90
RELOAD_SECONDS = 10
MAX_WAITING = 4
ASK_ARGS_MAX = 20_000
NAME_MAX = 60
BLOCKED = "Agents are blocked in FormCel's Preferences, Trust Center, Outside agents. Only the person at the window can change that. Do not retry."
BUSY = "FormCel already has questions waiting for the person. Wait for them to be answered, then retry."
TOO_LONG = ("The arguments of this call are too long to show the person in full, so it was not asked. Split the work into "
            "smaller calls, then retry.")
NO_WINDOW = "No FormCel window is open. Start it with ./formcel and open the app, then retry."
PATH_REFUSED = ("FormCel's commands take no file or folder paths from agents, so a value that looks like one (a full path, ~, "
                "a .. part, a drive letter or a file: address) is refused. Leave it out: database commands use the workbook's "
                "own database, and a report is made in FormTxt without writing a file.")
PARAMS_REFUSED = ("{cid} does not take {keys} from an agent. It takes: {takes}. Database and report commands take no file or "
                  "folder paths from agents; describe_command shows what a command reads.")
DRIVE = re.compile(r"[A-Za-z]:([\\/]|$)")
ANSWERS = ("deny", "once", "always")
NO_ALWAYS = frozenset({"run_command"})
SECRET_WORDS = frozenset({"token", "secret", "password", "passwd", "credential", "auth", "bearer", "cookie", "apikey"})
SECRET_PAIRS = frozenset({"api", "access", "secret", "private", "signing"})
NAME_WORDS = re.compile(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])")
OPENER_PREFIX = re.compile(r"^(file|data|pipe|concat|subfile)[:,]", re.IGNORECASE)
HIDDEN_CATEGORIES = frozenset({"Cc", "Cf", "Zl", "Zp", "Co", "Cs", "Cn"})
WITHDRAWN = "consent-withdrawn"
_sessions: dict[str, str] = {}
_declined: dict[str, float] = {}
ALWAYS_TOOLS: set[str] = set()
_waiting = {"count": 0}
HINTS = ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint")


def _tool(name: str, title: str, description: str, props: dict, required: list[str] | None = None, *,
          readOnlyHint: bool, destructiveHint: bool, idempotentHint: bool, openWorldHint: bool) -> dict:
    hints = {"readOnlyHint": readOnlyHint, "destructiveHint": destructiveHint, "idempotentHint": idempotentHint, "openWorldHint": openWorldHint}
    if any(not isinstance(v, bool) for v in hints.values()):
        raise TypeError(f"{name}: every hint must be True or False")
    if readOnlyHint and destructiveHint:
        raise ValueError(f"{name}: a read-only tool cannot be destructive")
    if not title or title == name:
        raise ValueError(f"{name}: needs a human title")
    if any(key not in props for key in required or []):
        raise ValueError(f"{name}: a required argument is not in its properties")
    schema = {"type": "object", "properties": props, "additionalProperties": False}
    if required:
        schema["required"] = list(required)
    return {"name": name, "title": title, "description": description, "inputSchema": schema, "annotations": {"title": title, **hints}}


TOOLS = [
    _tool("list_commands", "List the window's commands",
          "List the commands the FormCel window can run (id, title, description), optionally only those matching every word of "
          "text. Use describe_command for one command's keys and whether it changes the workbook.",
          {"text": {"type": "string", "maxLength": 200}},
          readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
    _tool("describe_command", "Describe one command",
          "Describe one command: its title, what it does and the params it reads, whether it changes the workbook, and its keys. "
          "Find ids with list_commands.",
          {"id": {"type": "string", "minLength": 1, "maxLength": 200}}, ["id"],
          readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False),
    _tool("run_command", "Run a command in the window",
          "Run a command in the open FormCel window and return its answer. The person is asked in the window before each run, "
          "with every argument shown. Commands can change the workbook, run its scripts, macros and Python handlers, and fetch "
          "web data. Params that name files or folders are refused.",
          {"id": {"type": "string", "minLength": 1, "maxLength": 200}, "params": {"type": "object"}}, ["id"],
          readOnlyHint=False, destructiveHint=True, idempotentHint=False, openWorldHint=True),
]
_BY_NAME = {t["name"]: t for t in TOOLS}
_JSON_TYPES = {"string": (str,), "object": (dict,), "array": (list,), "boolean": (bool,), "number": (int, float), "integer": (int,)}


def text_result(value: Any, error: bool = False) -> dict:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    out = {"content": [{"type": "text", "text": text}], "isError": error}
    if not isinstance(value, str):
        out["structuredContent"] = value if isinstance(value, dict) else {"result": value}
    return out


def rpc_error(request_id: Any, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def server_port(request: Request) -> int:
    server = request.scope.get("server")
    return server[1] if server and server[1] else config.PORT


def _type_ok(value: Any, kind: str) -> bool:
    if isinstance(value, bool) and kind in ("integer", "number"):
        return False
    return isinstance(value, _JSON_TYPES.get(kind, (object,)))


def _bad_args(name: str, args: Any) -> str | None:
    tool = _BY_NAME[name]
    props, required = tool["inputSchema"]["properties"], tool["inputSchema"].get("required", [])
    takes = ", ".join(f"{k} ({v['type']}{', required' if k in required else ''})" for k, v in props.items())
    if not isinstance(args, dict):
        return f"{name} takes an object of arguments: {takes}."
    unknown = sorted(k for k in args if k not in props)
    if unknown:
        return f"{name} does not take {', '.join(unknown)}. It takes: {takes}."
    missing = [k for k in required if k not in args]
    if missing:
        return f"{name} needs {', '.join(missing)}. It takes: {takes}."
    for key, value in args.items():
        rule = props[key]
        if not _type_ok(value, rule["type"]):
            return f"{name}: {key} must be a {rule['type']}. It takes: {takes}."
        if isinstance(value, str) and (len(value) < rule.get("minLength", 0) or len(value) > rule.get("maxLength", len(value))):
            return f"{name}: {key} must be {rule.get('minLength', 0)} to {rule.get('maxLength')} characters. It takes: {takes}."
    return None


def _looks_like_path(text: str) -> bool:
    raw = text.strip()
    if not raw:
        return False
    if raw[0] in "/\\~" or DRIVE.match(raw) or OPENER_PREFIX.match(raw):
        return True
    return ".." in re.split(r"[\\/]", raw)


def _path_values(value: Any) -> bool:
    if isinstance(value, str):
        return _looks_like_path(value)
    if isinstance(value, dict):
        return any(_looks_like_path(str(k)) or _path_values(v) for k, v in value.items())
    if isinstance(value, list):
        return any(_path_values(v) for v in value)
    return False


def _param_refusal(cid: str, params: dict) -> str | None:
    takes = commands.agent_params(cid)
    unknown = sorted(k for k in params if k not in takes)
    if unknown:
        return PARAMS_REFUSED.format(cid=cid, keys=", ".join(unknown), takes=", ".join(takes) or "no params")
    if _path_values(params):
        return PATH_REFUSED
    return None


def _shown(text: str) -> str:
    return "".join(f"\\u{{{ord(ch):04X}}}" if unicodedata.category(ch) in HIDDEN_CATEGORIES else ch for ch in text)


def _ask_name(raw: Any) -> str:
    name = unicodedata.normalize("NFKC", str(raw or "")).strip() or "unnamed"
    shown = _shown(name)
    return f"Outside agent: {shown[:NAME_MAX]}{'...' if len(shown) > NAME_MAX else ''}"


def is_secret_name(name: Any) -> bool:
    words = [w.lower() for part in re.split(r"[_\-\s]+", str(name)) for w in NAME_WORDS.findall(part)]
    if any(w in SECRET_WORDS for w in words):
        return True
    return any(a in SECRET_PAIRS and b == "key" for a, b in zip(words, words[1:]))


def _fingerprint(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    return f"(hidden, sha256 {hashlib.sha256(raw).hexdigest()[:8]})"


def _masked(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _fingerprint(v) if is_secret_name(k) else v for k, v in value.items()}
    return value


def _describe_args(cid: str, params: dict) -> str:
    shown = json.dumps(_masked(params), ensure_ascii=False, sort_keys=True)
    return _shown(f"id={cid}, params={shown}")


def question(rid: str, client: str, cid: str, params: dict | None = None) -> dict:
    found = commands.find(cid) or {}
    title = _shown(str(found.get("title") or cid))
    what = f"run the command {title} (tool run_command: {_describe_args(cid, params or {})})"
    answers = [a for a in ANSWERS if a != "always" or "run_command" not in NO_ALWAYS]
    return {"client": client, "request": rid, "agent": client, "tool": "run_command", "command": cid,
            "what": what, "answers": answers, "alwaysCovers": "tool",
            "expiresIn": CONSENT_SECONDS, "expiresAt": round(time.time() + CONSENT_SECONDS, 3)}


async def wait_for_answer(rid: str, ask: dict, gone: Any) -> tuple[dict, str]:
    asked = time.monotonic()
    away = 0.0
    while True:
        left = CONSENT_SECONDS - (time.monotonic() - asked)
        if left <= 0:
            return {}, "expired"
        if gone is not None and await gone():
            return {}, "hungup"
        if not bridge.connected():
            away = away or time.monotonic()
            if time.monotonic() - away >= RELOAD_SECONDS:
                return {}, "closed"
            await asyncio.sleep(0.2)
            continue
        away = 0.0
        task = asyncio.ensure_future(bridge.call("__consent__", ask, left, rid))
        while not task.done():
            await asyncio.wait({task}, timeout=0.5)
            if not task.done() and gone is not None and await gone():
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)
                return {}, "hungup"
        out = task.result()
        if out.get("ok"):
            return out, "answered"


async def consent(client: str, cid: str = "", gone: Any = None, params: dict | None = None, tool: str = "run_command") -> str | None:
    if tool not in NO_ALWAYS and (agents.allowed() or tool in ALWAYS_TOOLS):
        return None
    if time.monotonic() < _declined.get(tool, 0.0):
        hint = "" if tool in NO_ALWAYS else f" or to turn on {SWITCH}"
        return f"The person chose not to allow {tool} just now. Ask them to allow it in the FormCel window{hint}, then retry."
    if not bridge.connected():
        return NO_WINDOW
    ask_id = bridge.request_id()
    ask = question(ask_id, client, cid, params)
    if len(ask["what"]) + len(client) > ASK_ARGS_MAX:
        return TOO_LONG
    if _waiting["count"] >= MAX_WAITING:
        return BUSY
    _waiting["count"] += 1
    try:
        out, reason = await wait_for_answer(ask_id, ask, gone)
    finally:
        _waiting["count"] -= 1
    answer = out["result"] if out.get("ok") and isinstance(out.get("result"), dict) else {}
    await bridge.tell({"t": WITHDRAWN, "id": ask_id, "reason": reason})
    if answer.get("allowed") is True:
        if answer.get("once") is not True and tool not in NO_ALWAYS:
            ALWAYS_TOOLS.add(tool)
        return None
    if out.get("ok"):
        _declined[tool] = time.monotonic() + DECLINE_SECONDS
    if reason == "expired":
        return "Nobody answered the question in the FormCel window within 90 seconds. Ask the person, then retry."
    return f"The person did not allow this {tool} in FormCel. Do not retry unless they ask you to."


async def call_tool(name: str, args: dict, client: str, inapp: bool, gone: Any = None) -> dict:
    bad = _bad_args(name, args)
    if bad:
        return text_result(bad, True)
    if name == "list_commands":
        rows = commands.search(str(args.get("text") or ""))
        return text_result({"commands": [{k: c.get(k) for k in ("id", "title", "description")} for c in rows], "hint": "" if commands._catalogue else commands.EMPTY})
    cid = str(args.get("id") or "")
    if name == "describe_command":
        found = commands.find(cid)
        return text_result(found) if found else text_result(f"No command has the id {cid}; call list_commands for the ids.", True)
    refusal = commands.window_only(cid)
    if refusal:
        return text_result(refusal, True)
    if agents.blocked():
        return text_result(BLOCKED, True)
    params = args.get("params") if isinstance(args.get("params"), dict) else {}
    refused = _param_refusal(cid, params)
    if refused:
        return text_result(refused, True)
    if not inapp:
        why = await consent(client, cid, gone, params)
        if why:
            return text_result(why, True)
    out = await commands.execute(cid, params)
    return text_result(out.get("result") if out["ok"] else out["error"], not out["ok"])


async def dispatch(message: Any, request: Request) -> tuple[dict | None, dict]:
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
        return rpc_error(None, -32600, "invalid request"), {}
    method, request_id, params = message.get("method"), message.get("id"), message.get("params") or {}
    if not isinstance(method, str) or not isinstance(params, dict):
        return rpc_error(request_id, -32600, "invalid request"), {}
    if "id" not in message:
        return None, {}
    inapp = request.scope.get("formcel_caller") == "tab" or agents.is_inapp(request.headers.get(agents.INAPP_HEADER))
    sid = request.headers.get("mcp-session-id") or ""
    if method == "initialize":
        asked = params.get("protocolVersion")
        info = params.get("clientInfo") if isinstance(params.get("clientInfo"), dict) else {}
        name = agents.INAPP_CLIENT if inapp else _ask_name(info.get("name"))
        sid = secrets.token_urlsafe(16)
        _sessions[sid] = name
        while len(_sessions) > 500:
            _sessions.pop(next(iter(_sessions)))
        result = {"protocolVersion": asked if asked in SUPPORTED else SUPPORTED[0], "capabilities": {"tools": {"listChanged": False}},
                  "serverInfo": {"name": "formcel", "version": VERSION}, "instructions": INSTRUCTIONS}
        return {"jsonrpc": "2.0", "id": request_id, "result": result}, {"Mcp-Session-Id": sid}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": request_id, "result": {}}, {}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}}, {}
    if method == "tools/call":
        name, arguments = params.get("name"), params.get("arguments")
        if name not in _BY_NAME:
            return rpc_error(request_id, -32602, f"unknown tool {name}"), {}
        client = agents.INAPP_CLIENT if inapp else _sessions.get(sid) or _ask_name(None)
        try:
            outcome = await call_tool(str(name), {} if arguments is None else arguments, client, inapp, request.is_disconnected)
        except Exception as exc:
            outcome = text_result(f"the tool failed: {exc}", True)
        return {"jsonrpc": "2.0", "id": request_id, "result": outcome}, {}
    return rpc_error(request_id, -32601, f"method not found: {method}"), {}


@router.get("/mcp")
def mcp_stream() -> Response:
    return Response(status_code=405, headers={"Allow": "POST, DELETE"})


@router.delete("/mcp")
def mcp_end(request: Request) -> Response:
    _sessions.pop(request.headers.get("mcp-session-id") or "", None)
    return Response(status_code=204)


@router.post("/mcp")
async def mcp(request: Request) -> Response:
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        return JSONResponse(rpc_error(None, -32600, "send the request as application/json"), status_code=415)
    try:
        body = json.loads((await request.body()) or b"null")
    except ValueError:
        return JSONResponse(rpc_error(None, -32700, "parse error"), status_code=400)
    if isinstance(body, list):
        replies = [reply for reply, _ in [await dispatch(item, request) for item in body] if reply is not None]
        return JSONResponse(replies) if replies else Response(status_code=202)
    reply, headers = await dispatch(body, request)
    return JSONResponse(reply, headers=headers) if reply is not None else Response(status_code=202)


class Allowed(BaseModel):
    allowed: bool | None = None
    choice: Literal["ask", "allowed", "blocked"] | None = None


def stored_choice() -> dict:
    now = agents.state()
    return {"allowed": agents.allowed(), "choice": agents.choice(), "seal": now["seal"], "sealBroken": now["sealBroken"]}


@router.get("/api/agents/allowed")
def get_allowed() -> dict:
    return stored_choice()


@router.put("/api/agents/allowed")
def put_allowed(body: Allowed) -> dict:
    _declined.clear()
    if body.choice is not None:
        agents.set_choice(body.choice)
    elif body.allowed is not None:
        agents.set_allowed(body.allowed)
    return stored_choice()


@router.get("/api/agents/status")
def agent_status(request: Request, fresh: bool = False) -> dict:
    require_local(request)
    return agent_programs.report(fresh=fresh)


class InstallBody(BaseModel):
    kind: Literal["claude", "codex", "cursor", "antigravity", "grok", "opencode", "ollama"]
    cols: int = Field(100, ge=10, le=500)
    rows: int = Field(30, ge=4, le=200)


@router.post("/api/agents/install")
def agent_install(body: InstallBody, request: Request) -> dict:
    require_local(request)
    try:
        return agent_programs.install_tab(body.kind, body.cols, body.rows)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"The install could not start: {exc}")


@router.get("/api/mcp/status")
def status(request: Request) -> dict:
    port = server_port(request)
    return {"window": bridge.connected(), "allowed": agents.allowed(), "endpoint": f"http://127.0.0.1:{port}/mcp",
            "tools": [t["name"] for t in TOOLS], "commands": len(commands._catalogue),
            "claude_code": "./formcel agents install claude"}
