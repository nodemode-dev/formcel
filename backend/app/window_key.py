import asyncio
import base64
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import stat
import sys
import time
from collections.abc import Callable
from pathlib import Path
from urllib.parse import parse_qsl

from fastapi import HTTPException, Request, WebSocket

HEADER = "x-formcel-window-key"
STDOUT_ENV = "FORMCEL_WINDOW_KEY_STDOUT"
CLAIM_ENV = "FORMCEL_WINDOW_CLAIM_CODE"
CLAIM_PRINT_ENV = "FORMCEL_WINDOW_CLAIM_PRINT"
LINE = "formcel-window-key: "
CLAIM_LINE = "formcel window: open "
REFUSED = "Only the FormCel window can do this"
AGENT_REFUSED = ("FormCel's MCP server needs its agent key. Connect through FormCel's stdio bridge (./formcel mcp), "
                 "or run ./formcel agents install to set up Claude Code, Codex, Cursor and Antigravity.")
CLAIM_CLOSED = ("This engine hands its window key only to the window it opened. Open FormCel (the app, or the address "
                "./formcel printed in its terminal).")
READS = ("GET", "HEAD")
OPEN = ("/api/window/key", "/api/health", "/api/version", "/api/docs", "/api/openapi.json")
AGENT_PATHS = ("/mcp",)
AGENT_READS = ("/api/commands",)
GUARDED = "/api/"
REST = "/api/v1/"
TICKET_PARAM = "wt"
TICKET_LIFE = 120
TICKET_READS = (
    re.compile(r"/api/workbooks/[A-Za-z0-9_-]+/export\.[a-z]+"),
    re.compile(r"/api/workbooks/[A-Za-z0-9_-]+/events"),
)
SESSION_FILE = "window-session.json"


def _digest(value: str) -> bytes:
    return hashlib.sha256(value.encode("utf-8")).digest()


KEY = secrets.token_urlsafe(32)
_CLAIM_GIVEN = os.environ.pop(CLAIM_ENV, "").strip()
CLAIM_CODE = _CLAIM_GIVEN or secrets.token_urlsafe(18)
STATE = {"claimed": False, "secondClaim": False}
_DIGESTS: dict[str, bytes] = {"key": _digest(KEY)}
_SESSION: dict[str, Path | None] = {"path": None}
_SIGNING = secrets.token_bytes(32)


def stdout_mode() -> bool:
    return os.environ.get(STDOUT_ENV) == "1"


def _same(given, digest: bytes) -> bool:
    return isinstance(given, str) and bool(given) and hmac.compare_digest(_digest(given), digest)


def valid(value) -> bool:
    return _same(value, _DIGESTS["key"])


def require(request: Request) -> None:
    if not valid(request.headers.get(HEADER)):
        raise HTTPException(403, REFUSED)


def _record_mac(key_hex: str) -> str:
    return hmac.new(CLAIM_CODE.encode("utf-8"), f"window-session\n{key_hex}".encode("utf-8"), hashlib.sha256).hexdigest()


def _save() -> None:
    target = _SESSION["path"]
    if target is None or not STATE["claimed"] or not _CLAIM_GIVEN:
        return
    key_hex = _DIGESTS["key"].hex()
    record = {"key": key_hex, "mac": _record_mac(key_hex)}
    temp = target.with_name(f".{SESSION_FILE}.{secrets.token_hex(6)}")
    try:
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(record, handle)
        os.replace(temp, target)
    except OSError:
        temp.unlink(missing_ok=True)


def _private_file(target: Path) -> bool:
    try:
        info = os.lstat(target)
    except OSError:
        return False
    owner = getattr(os, "getuid", None)
    return stat.S_ISREG(info.st_mode) and (owner is None or info.st_uid == owner()) and (os.name == "nt" or stat.S_IMODE(info.st_mode) == 0o600)


def restore(data: Path) -> bool:
    if not _CLAIM_GIVEN or stdout_mode():
        return False
    target = Path(data) / SESSION_FILE
    _SESSION["path"] = target
    if not _private_file(target):
        return False
    try:
        record = json.loads(target.read_text(encoding="utf-8"))
        key_hex, mac = str(record["key"]), str(record["mac"])
        if not hmac.compare_digest(mac.encode("ascii", "replace"), _record_mac(key_hex).encode("ascii")):
            target.unlink(missing_ok=True)
            return False
        _DIGESTS["key"] = bytes.fromhex(key_hex)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False
    STATE["claimed"] = True
    return True


def claim_printable() -> bool:
    if stdout_mode():
        return False
    if os.environ.get(CLAIM_PRINT_ENV) == "1":
        return True
    try:
        return sys.stderr.isatty()
    except (AttributeError, ValueError):
        return False


def claim_line(base: str) -> str:
    return f"{CLAIM_LINE}{base}/#claim={CLAIM_CODE}"


def announce(base: str) -> bool:
    if not claim_printable():
        return False
    print(claim_line(base), file=sys.stderr, flush=True)
    return True


def code_matches(code) -> bool:
    return isinstance(code, str) and bool(code) and hmac.compare_digest(_digest(code), _digest(CLAIM_CODE))


def claim(code=None) -> str | None:
    if not code_matches(code):
        return None
    if STATE["claimed"]:
        STATE["secondClaim"] = True
        return None
    STATE["claimed"] = True
    _save()
    return KEY


def canonical_query(query: str) -> str:
    pairs = sorted([k, v] for k, v in parse_qsl(query, keep_blank_values=True) if k != TICKET_PARAM)
    return json.dumps(pairs, ensure_ascii=False, separators=(",", ":"))


def _mac(path: str, expires: int, query: str = "") -> str:
    message = f"{path}\n{expires}\n{canonical_query(query)}".encode("utf-8")
    raw = hmac.new(_SIGNING, message, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def ticketed(path: str) -> bool:
    return any(rule.fullmatch(path) for rule in TICKET_READS)


def sign(path: str, life: int = TICKET_LIFE, query: str = "") -> str | None:
    if not ticketed(path):
        return None
    expires = int(time.time()) + max(1, min(int(life), TICKET_LIFE))
    return f"{expires}.{_mac(path, expires, query)}"


def ticket_valid(path: str, value, query: str = "") -> bool:
    if not isinstance(value, str) or not value.isascii() or not ticketed(path):
        return False
    stamp, _, mac = value.partition(".")
    if not stamp.isdigit() or not mac or not time.time() <= int(stamp) <= time.time() + TICKET_LIFE:
        return False
    return hmac.compare_digest(mac.encode("ascii"), _mac(path, int(stamp), query).encode("ascii"))


class HideTickets(logging.Filter):
    PATTERN = re.compile(r"([?&]wt=)[^&\s]*")

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.args, tuple):
            record.args = tuple(self.PATTERN.sub(r"\1-", a) if isinstance(a, str) else a for a in record.args)
        return True


logging.getLogger("uvicorn.access").addFilter(HideTickets())


def rest_token_set() -> bool:
    from .services import aiclient

    return aiclient.api_token_state()[0]


def is_open(path: str) -> bool:
    return path in OPEN


def is_agent_path(path: str) -> bool:
    return any(path == p or path.startswith(p + "/") for p in AGENT_PATHS)


def is_guarded(path: str) -> bool:
    return path == GUARDED.rstrip("/") or path.startswith(GUARDED) or is_agent_path(path)


async def admit(ws: WebSocket, field: str = "key") -> bool:
    try:
        first = json.loads(await asyncio.wait_for(ws.receive_text(), 10))
    except Exception:
        first = None
    if isinstance(first, dict) and valid(first.get(field)):
        return True
    try:
        await ws.close(code=4403)
    except RuntimeError:
        pass
    return False


def _headers(scope) -> dict[str, str]:
    return {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope.get("headers", [])}


def bearer(headers: dict[str, str]) -> str | None:
    scheme, _, value = headers.get("authorization", "").partition(" ")
    return value.strip() if scheme.lower() == "bearer" and value.strip() else None


def _query_ticket(scope) -> str | None:
    raw = scope.get("query_string", b"").decode("latin-1")
    found = [v for k, v in parse_qsl(raw, keep_blank_values=True) if k == TICKET_PARAM]
    return found[0] if len(found) == 1 else None


class WindowKeyGuard:
    def __init__(self, app, tab_token: Callable[[dict[str, str]], bool] | None = None) -> None:
        self.app = app
        self.tab_token = tab_token

    def caller(self, scope) -> str | None:
        headers = _headers(scope)
        path = str(scope.get("path", ""))
        method = scope.get("method")
        if valid(headers.get(HEADER)):
            return "window"
        if is_agent_path(path):
            from . import agent_key

            if agent_key.valid(bearer(headers)):
                return "agent"
            if self.tab_token is not None and self.tab_token(headers):
                return "tab"
            return None
        if path.startswith(REST) and rest_token_set():
            return "rest"
        if method not in READS:
            return None
        if any(path == p or path.startswith(p + "/") for p in AGENT_READS):
            from . import agent_key

            if agent_key.valid(bearer(headers)):
                return "agent"
        if ticket_valid(path, _query_ticket(scope), scope.get("query_string", b"").decode("latin-1")):
            return "window"
        return None

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = str(scope.get("path", ""))
        method = scope.get("method")
        if method == "OPTIONS" or is_open(path) or (method in READS and not is_guarded(path)):
            await self.app(scope, receive, send)
            return
        who = self.caller(scope)
        if who is not None:
            await self.app({**scope, "formcel_caller": who}, receive, send)
            return
        detail = AGENT_REFUSED if is_agent_path(path) else REFUSED
        body = json.dumps({"detail": detail}).encode("utf-8")
        await send({"type": "http.response.start", "status": 403, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
        await send({"type": "http.response.body", "body": body})
