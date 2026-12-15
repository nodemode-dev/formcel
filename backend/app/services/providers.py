from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass

from .. import version
from . import aiclient, secrets

PLAIN_ID = re.compile(r"^[A-Za-z0-9-]{1,48}$")
LOOPBACK = re.compile(r"^http://(127\.0\.0\.1|localhost|\[::1\])(:|/|$)")
KEY_GROUP = "provider_keys"
OPENCODE_OPENAI = "https://opencode.ai/inference/openai/v1"
OPENCODE_MESSAGES = "https://opencode.ai/inference/anthropic/v1/messages"
OPENCODE_MODELS = "https://opencode.ai/inference/v1/models"
OPENCODE_ZEN_OLD = "https://opencode.ai/zen/v1"


@dataclass(frozen=True)
class Preset:
    id: str
    name: str
    base_url: str
    local: bool


PRESETS = (
    Preset("opencode-zen", "OpenCode", OPENCODE_OPENAI, False),
    Preset("opencode-go", "OpenCode Go", "https://opencode.ai/zen/go/v1", False),
    Preset("anthropic", "Anthropic", "https://api.anthropic.com/v1", False),
    Preset("openai", "OpenAI", "https://api.openai.com/v1", False),
    Preset("xai", "xAI", "https://api.x.ai/v1", False),
    Preset("google", "Google", "https://generativelanguage.googleapis.com/v1beta/openai", False),
    Preset("openrouter", "OpenRouter", "https://openrouter.ai/api/v1", False),
    Preset("ollama", "Ollama", "http://127.0.0.1:11434/v1", True),
    Preset("lmstudio", "LM Studio", "http://127.0.0.1:1234/v1", True),
)


class ProviderError(ValueError):
    pass


def preset(pid: str) -> Preset | None:
    return next((p for p in PRESETS if p.id == pid), None)


def key_ref(pid: str) -> str:
    return f"provider:{pid}"


def _entry(p: Preset) -> dict:
    return {"id": p.id, "kind": "preset", "name": p.name, "base_url": p.base_url, "model": "", "key_ref": key_ref(p.id)}


def _local(p: dict) -> bool:
    known = preset(str(p.get("id")))
    return p.get("kind") == "custom" or bool(known and known.local)


def _allowed(base: str, local: bool) -> bool:
    return base.startswith("https://") or (local and base.startswith("http://"))


def normalised(raw: object) -> dict:
    data = raw if isinstance(raw, dict) else {}
    seen: list[str] = []
    out: list[dict] = []
    for p in data.get("list") or []:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "")
        known = preset(pid)
        if not PLAIN_ID.match(pid) or pid in seen or (p.get("kind") != "custom" and not known):
            continue
        seen.append(pid)
        row = {"id": pid, "kind": "custom", "name": str(p.get("name") or "").strip()[:80], "base_url": str(p.get("base_url") or "").strip().rstrip("/"),
               "model": str(p.get("model") or "").strip()[:200], "key_ref": key_ref(pid)}
        if known:
            row["kind"], row["name"] = "preset", known.name
            keep_old = pid == "opencode-zen" and row["base_url"] == OPENCODE_ZEN_OLD
            if not keep_old and (not known.local or not row["base_url"]):
                row["base_url"] = known.base_url
        elif p.get("api") == "anthropic":
            row["api"] = "anthropic"
        out.append(row)
    out.extend(_entry(p) for p in PRESETS if p.id not in seen)
    active = str(data.get("active") or "")
    return {"active": active if any(p["id"] == active for p in out) else PRESETS[0].id, "list": out}


def _key_file(pid: str):
    return aiclient._file_secret(KEY_GROUP, key_ref(pid))


def key(pid: str) -> str:
    read, write, clear = _key_file(pid)
    return secrets.get(key_ref(pid), read, clear, write) or ""


def set_key(pid: str, value: str) -> None:
    read, write, clear = _key_file(pid)
    value = value.strip()
    if not value:
        secrets.delete(key_ref(pid), clear)
        return
    if any(c.isspace() for c in value) or len(value) > 4096:
        raise ProviderError("That does not look like a key.")
    try:
        secrets.put(key_ref(pid), value, write, clear)
    except secrets.Unreadable as e:
        raise ProviderError(str(e)) from None


def _migrated(s: dict) -> dict | None:
    old = s.get("ai")
    if not isinstance(old, dict) or not old.get("url"):
        return None
    url = str(old.get("url") or "").strip().rstrip("/")
    for suffix in ("/chat/completions", "/messages"):
        if url.endswith(suffix):
            url = url[: -len(suffix)]
    kind = "anthropic" if old.get("kind") == "anthropic" else "openai"
    row = {"id": "custom-1", "kind": "custom", "name": "My provider", "base_url": url, "model": str(old.get("model") or ""), "key_ref": key_ref("custom-1")}
    if kind == "anthropic":
        row["api"] = "anthropic"
    return {"active": "custom-1", "list": [row]}


def load() -> dict:
    s = aiclient.load_settings()
    if "providers" in s or "ai" not in s:
        return normalised(s.get("providers"))
    with aiclient.SETTINGS:
        s = aiclient.load_settings()
        if "providers" in s:
            return normalised(s.get("providers"))
        moved = _migrated(s)
        old_read, _, old_clear = aiclient._file_secret("ai", "key")
        try:
            old_key = secrets.get("ai", old_read, old_clear) or ""
        except secrets.Unreadable:
            old_key = ""
        data = normalised(moved)
        s["providers"] = data
        s.pop("ai", None)
        aiclient.save_settings(s)
    if moved and old_key:
        set_key("custom-1", old_key)
    secrets.delete("ai", lambda: None)
    return data


def check(data: dict) -> None:
    for p in data["list"]:
        if p["base_url"] and not _allowed(p["base_url"], _local(p)):
            raise ProviderError(f"{p['name']}'s address must start with https:// (or http:// for a provider on your own network)")
        if p["kind"] == "custom" and not p["name"]:
            raise ProviderError("A provider of your own needs a name.")


def save(raw: object, keys: dict | None = None) -> dict:
    data = normalised(raw)
    check(data)
    with aiclient.SETTINGS:
        s = aiclient.load_settings()
        old = {p["id"] for p in normalised(s.get("providers"))["list"] if p["kind"] == "custom"}
        s["providers"] = data
        s.pop("ai", None)
        aiclient.save_settings(s)
    for gone in old - {p["id"] for p in data["list"]}:
        set_key(gone, "")
    for pid, value in (keys or {}).items():
        if value is not None and any(p["id"] == pid for p in data["list"]):
            set_key(pid, str(value))
    return data


def find(data: dict, pid: str | None = None) -> dict | None:
    want = pid or data.get("active")
    return next((p for p in data["list"] if p["id"] == want), None)


def public() -> dict:
    data = load()
    rows = []
    for p in data["list"]:
        try:
            k, said = key(p["id"]), ""
        except secrets.Unreadable as e:
            k, said = "", str(e)
        rows.append({**p, "key_set": bool(k), "last4": k[-4:] if len(k) >= 8 else None, "local": _local(p), "key_error": said})
    active = find(data) or {}
    return {"active": data["active"], "list": rows, "configured": bool(active.get("base_url") and active.get("model")), "store": secrets.where(),
            "presets": [p.id for p in PRESETS]}


def wire(p: dict, model: str) -> str:
    if p["id"] == "anthropic" or p.get("api") == "anthropic":
        return "messages"
    if p["id"] != "opencode-zen":
        return "chat-completions"
    if model.startswith("gpt-"):
        return "responses"
    listed = _models.get(p["base_url"])
    if listed is None:
        try:
            listed = models(p)
        except ProviderError:
            listed = []
    return "messages" if any(m["id"] == model and m["messages"] for m in listed) else "chat-completions"


def url(p: dict, path: str) -> str:
    base = p.get("base_url") or ""
    if base == OPENCODE_OPENAI:
        if path == "/models":
            return OPENCODE_MODELS
        if path == "/messages":
            return OPENCODE_MESSAGES
    if path == "/messages" and p.get("kind") == "custom" and not base.endswith("/v1"):
        return base + "/v1/messages"
    return base + path


def headers(p: dict, path: str) -> dict:
    base = p.get("base_url") or ""
    if not base or not _allowed(base, _local(p)):
        raise ProviderError(f"{p['name']} has no usable address. Set it in the assistant's provider settings.")
    try:
        k = key(p["id"])
    except secrets.Unreadable as e:
        raise ProviderError(f"{p['name']}: {e}") from None
    if k and not base.startswith("https://") and not LOOPBACK.match(base):
        raise ProviderError(f"FormCel sends {p['name']}'s key only over https or to this computer; change the address to https://.")
    out = {"Accept": "application/json", "User-Agent": f"FormCel/{version.VERSION}"}
    if path == "/messages":
        out["anthropic-version"] = "2023-06-01"
    if k:
        if path == "/messages" and (p["id"] == "anthropic" or p.get("api") == "anthropic"):
            out["x-api-key"] = k
        else:
            out["Authorization"] = f"Bearer {k}"
    return out


_models: dict[str, list[dict]] = {}


def _says_anthropic(entry: dict) -> bool:
    api = entry.get("api")
    if entry.get("recommended_api") == "messages" or (isinstance(api, dict) and "messages" in api):
        return True
    return any("anthropic" in str(entry.get(k) or "").lower() for k in ("provider", "format", "api_format"))


def models(p: dict, timeout: float = 20) -> list[dict]:
    req = urllib.request.Request(url(p, "/models"), headers=headers(p, "/models"), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = json.loads(r.read(8 * 1024 * 1024))
    except urllib.error.HTTPError as e:
        raise ProviderError(f"{p['name']} answered {e.code} to the model list")
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise ProviderError(f"{p['name']} could not be reached: {getattr(e, 'reason', e)}")
    rows = body.get("data") or body.get("models") or [] if isinstance(body, dict) else []
    out = {}
    for m in rows if isinstance(rows, list) else []:
        if not isinstance(m, dict):
            continue
        mid = str(m.get("id") or m.get("name") or "").removeprefix("models/")
        if mid:
            out[mid] = {"id": mid, "messages": p["id"] == "anthropic" or _says_anthropic(m)}
    listed = sorted(out.values(), key=lambda m: m["id"])
    _models[p["base_url"]] = listed
    return listed


def answers(base_url: str) -> bool:
    try:
        models({"id": "ollama", "kind": "preset", "name": "Ollama", "base_url": base_url.rstrip("/")}, 2)
        return True
    except ProviderError:
        return False


def active() -> dict | None:
    p = find(load())
    if not p or not p.get("base_url") or not p.get("model"):
        return None
    return p


def chosen(pid: str) -> dict:
    p = find(load(), pid)
    if not p:
        raise ProviderError(f"No provider has the id {pid}.")
    return p


