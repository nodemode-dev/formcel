import asyncio
import json
import logging
import os
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

from .. import config
from . import agent_lookup, agents, terminal

log = logging.getLogger("formcel.claude_code")
KEEP_ENV = agent_lookup.KEEP_ENV
OVERRIDES = {"claude": ("FORMCEL_CLAUDE_BIN",), "codex": ("FORMCEL_CODEX_BIN",), "cursor": ("FORMCEL_CURSOR_BIN",), "antigravity": ("FORMCEL_ANTIGRAVITY_BIN",), "grok": ("FORMCEL_GROK_BIN",), "opencode": ("FORMCEL_OPENCODE_BIN",), "ollama": ("FORMCEL_OLLAMA_BIN",)}
SHELL_WAIT = 10.0
CHECK_WAIT = 15.0
OTHERWISE = ""
MODES = {"ask": "manual", "auto-edits": "acceptEdits", "plan": "plan"}
INSTALL = "irm https://claude.ai/install.ps1 | iex" if sys.platform == "win32" else "curl -fsSL https://claude.ai/install.sh | bash"
MISSING = f"Claude Code is not installed. Install it with: {INSTALL}"
NOTE = ("You are answering in FormCel, a spreadsheet app, inside a panel next to the grid. Your working directory is the "
        "FormCel repository. To work on the open workbook use the formcel MCP server's tools; to change FormCel's own code, edit the files.")
PERMISSION_WAIT = 600
LOG_KEEP = 3000
BESIDE = ".formcel-tab"
PASTE = ("\x1b[200~", "\x1b[201~")
FILES: dict[str, list[Path]] = {}
_cache: dict = {"at": 0.0, "value": None}


def _private_file(path: Path, text: str) -> Path:
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8") as f:
        f.write(text)
    return path


def own_file(owner: str, suffix: str, text: str) -> str:
    folder = config.DATA_DIR / "agent-files"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = _private_file(folder / f"{uuid.uuid4().hex[:16]}{suffix}", text)
    FILES.setdefault(owner, []).append(path)
    return str(path)


def forget_files(owner: str) -> None:
    for gone in FILES.pop(owner, []):
        try:
            gone.unlink()
            if gone.parent.name == BESIDE:
                gone.parent.rmdir()
        except OSError:
            pass


def beside(folder: str, owner: str, *paths: str) -> list[str]:
    home = Path(folder) / BESIDE
    home.mkdir(mode=0o700, exist_ok=True)
    out = []
    for path in paths:
        copy = _private_file(home / f"{uuid.uuid4().hex[:16]}{Path(path).suffix}", Path(path).read_text(encoding="utf-8"))
        FILES.setdefault(owner, []).append(copy)
        out.append(os.path.join(BESIDE, copy.name))
    return out


def launch(words, note_text: str, mcp_file: str | None, owner: str, folder: str, prompt: str | None = None) -> tuple[list[str], str | None]:
    try:
        return agent_lookup.start_argv(words(mcp_file, None, prompt)), None
    except agent_lookup.CommandLineRefused:
        if not agent_lookup.windows():
            raise
    note = own_file(owner, ".txt", note_text)
    try:
        return agent_lookup.start_argv(words(mcp_file, note, prompt)), None
    except agent_lookup.CommandLineRefused:
        pass
    copies = beside(folder, owner, *[p for p in (mcp_file, note) if p])
    mcp_file, note = (copies[0], copies[1]) if mcp_file else (None, copies[0])
    try:
        return agent_lookup.start_argv(words(mcp_file, note, prompt)), None
    except agent_lookup.CommandLineRefused:
        if not prompt:
            raise
    return agent_lookup.start_argv(words(mcp_file, note, None)), prompt


def type_when_ready(session: terminal.Session, text: str, limit: float = 45.0) -> None:
    def wait() -> None:
        started, seen, still = time.time(), "", 0.0
        while session.alive and time.time() - started < limit:
            time.sleep(0.3)
            now = session.scrollback()[-2000:]
            still = still + 0.3 if now and now == seen else 0.0
            seen = now
            if still >= 1.5:
                terminal.write(session.id, PASTE[0] + text + PASTE[1] + "\r")
                return
    threading.Thread(target=wait, name=f"first-message-{session.id}", daemon=True).start()


def child_env(path: str | None = None) -> dict:
    return agent_lookup.child_env(path, front=app_folders(), extra={"CLAUDE_PROJECT_DIR": terminal.work_dir()}, shell_timeout=SHELL_WAIT)


def app_folders() -> list:
    return [] if getattr(sys, "frozen", False) else [config.REPO_DIR]


def setting(kind: str) -> str | None:
    return None


def located(kind: str, fresh: bool = False) -> agent_lookup.Found:
    found = agent_lookup.find(kind, setting=setting(kind), override_vars=OVERRIDES.get(kind, ()), shell_timeout=SHELL_WAIT, fresh=fresh)
    return agent_lookup.check(found, child_env(found.path), CHECK_WAIT, fresh)


def usable(kind: str) -> agent_lookup.Found:
    found = located(kind)
    return found if found.state == "runs" else located(kind, fresh=True)


def said(found: agent_lookup.Found) -> str:
    return agent_lookup.sentence(found, agent_lookup.install(found.program), OTHERWISE)


def cli() -> str | None:
    return located("claude").path


def _signed_in(path: str) -> bool | None:
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return True
    try:
        out = agent_lookup.run([path, "auth", "status"], child_env(path), CHECK_WAIT)
    except (OSError, subprocess.SubprocessError):
        return None
    try:
        data = json.loads(out.stdout)
    except ValueError:
        return None
    return bool(data.get("loggedIn")) if isinstance(data, dict) and "loggedIn" in data else None


def info(fresh: bool = False) -> dict:
    if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < 60:
        return _cache["value"]
    found = located("claude", fresh)
    signed = _signed_in(found.path) if found.state == "runs" else None
    _cache["value"], _cache["at"] = agent_lookup.answer(found, INSTALL, OTHERWISE) | {"signedIn": signed, "install": INSTALL}, time.time()
    return _cache["value"]


class Agent:
    def __init__(self) -> None:
        self.proc: subprocess.Popen | None = None
        self.gen = 0
        self.mode = "ask"
        self.session: str | None = None
        self.state = "idle"
        self.log: list[dict] = []
        self.subscribers: set[asyncio.Queue] = set()
        self.lock = threading.Lock()
        self.waiting: dict[str, dict] = {}
        self.names: dict[str, str] = {}
        self.streamed: set[str] = set()
        self.message_id = ""
        self.stderr_tail: list[str] = []

    def describe(self) -> dict:
        return {"running": self.proc is not None and self.proc.poll() is None, "state": self.state, "mode": self.mode, "session": self.session}


AGENT = Agent()


def _deliver(msg: dict) -> None:
    for q in list(AGENT.subscribers):
        if q.qsize() < 4000:
            q.put_nowait(msg)


def publish(msg: dict, keep: bool = True) -> None:
    if keep:
        with AGENT.lock:
            AGENT.log.append(msg)
            del AGENT.log[:-LOG_KEEP]
    terminal.call_in_loop(_deliver, msg)


def set_state(state: str) -> None:
    AGENT.state = state
    publish({"type": "state", **AGENT.describe()}, keep=False)


def backlog() -> list[dict]:
    with AGENT.lock:
        return list(AGENT.log)


def _write(obj: dict) -> bool:
    proc = AGENT.proc
    if proc is None or proc.poll() is not None or proc.stdin is None or proc.stdin.closed:
        return False
    try:
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()
        return True
    except (BrokenPipeError, ValueError, OSError):
        return False


def _respond(request_id: str, body: dict) -> None:
    _write({"type": "control_response", "response": {"subtype": "success", "request_id": request_id, "response": body}})


def summary(name: str, inp: dict) -> str:
    if name == "Bash":
        return str(inp.get("command") or "")[:400]
    path = inp.get("file_path") or inp.get("notebook_path") or inp.get("path")
    if path:
        return str(path)[:400]
    if not inp:
        return ""
    return json.dumps(inp, ensure_ascii=False)[:240]


def _decide(request_id: str, req: dict, gen: int) -> None:
    name, inp = str(req.get("tool_name") or ""), req.get("input") or {}
    if AGENT.mode == "plan" or name == "ExitPlanMode":
        return _respond(request_id, {"behavior": "deny", "message": "Plan mode is on in FormCel: describe the plan and the person will switch modes to carry it out."})
    if name == "AskUserQuestion":
        return _respond(request_id, {"behavior": "deny", "message": "Questions cannot be shown here: ask in your reply instead."})
    gate = {"event": threading.Event(), "allow": False}
    AGENT.waiting[request_id] = gate
    publish({"type": "permission", "id": request_id, "tool": name, "summary": summary(name, inp)})
    gate["event"].wait(PERMISSION_WAIT)
    AGENT.waiting.pop(request_id, None)
    publish({"type": "permission_done", "id": request_id, "allowed": bool(gate["allow"])})
    if AGENT.gen != gen:
        return
    if gate["allow"]:
        _respond(request_id, {"behavior": "allow", "updatedInput": inp})
    else:
        _respond(request_id, {"behavior": "deny", "message": f"The person declined this {name} call. Do not retry it the same way; say what you would have done instead."})


def answer(request_id: str, allow: bool) -> bool:
    gate = AGENT.waiting.get(request_id)
    if gate is None:
        return False
    gate["allow"] = allow
    gate["event"].set()
    return True


def _text_of(c) -> str:
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(str(x.get("text") or "") for x in c if isinstance(x, dict) and x.get("type") == "text")
    return ""


def _on_stream(e: dict) -> None:
    t = e.get("type")
    if t == "message_start":
        AGENT.message_id = str((e.get("message") or {}).get("id") or time.time())
    elif t == "content_block_start":
        block = e.get("content_block") or {}
        kind = block.get("type")
        if kind in ("text", "thinking"):
            AGENT.streamed.add(AGENT.message_id)
            publish({"type": "block", "id": f"{AGENT.message_id}:{e.get('index', 0)}", "kind": kind})
    elif t == "content_block_delta":
        d = e.get("delta") or {}
        piece = d.get("text") if d.get("type") == "text_delta" else d.get("thinking") if d.get("type") == "thinking_delta" else None
        if piece:
            publish({"type": "delta", "id": f"{AGENT.message_id}:{e.get('index', 0)}", "text": piece})


def _on_assistant(message: dict) -> None:
    mid = str(message.get("id") or "")
    for i, b in enumerate(message.get("content") or []):
        if not isinstance(b, dict):
            continue
        if b.get("type") == "tool_use":
            name, inp, tid = str(b.get("name") or ""), b.get("input") or {}, str(b.get("id") or "")
            AGENT.names[tid] = name
            publish({"type": "tool", "id": tid, "name": name, "summary": summary(name, inp)})
            if name == "Bash":
                terminal.agent_write(f"\x1b[1;36m$\x1b[0m {inp.get('command') or ''}\n")
        elif b.get("type") in ("text", "thinking") and mid not in AGENT.streamed:
            key = "text" if b["type"] == "text" else "thinking"
            publish({"type": "block", "id": f"{mid}:{i}", "kind": b["type"]})
            publish({"type": "delta", "id": f"{mid}:{i}", "text": str(b.get(key) or "")})


def _on_results(message: dict) -> None:
    content = message.get("content")
    if not isinstance(content, list):
        return
    for b in content:
        if not isinstance(b, dict) or b.get("type") != "tool_result":
            continue
        tid, text, bad = str(b.get("tool_use_id") or ""), _text_of(b.get("content"))[:20_000], bool(b.get("is_error"))
        publish({"type": "tool_result", "id": tid, "text": text[:2000], "error": bad})
        if AGENT.names.get(tid) == "Bash" and text.strip():
            color = "\x1b[31m" if bad else "\x1b[2m"
            terminal.agent_write(f"{color}{text.rstrip()}\x1b[0m\n")


def _read(proc: subprocess.Popen, gen: int) -> None:
    for line in proc.stdout:
        if AGENT.gen != gen:
            return
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        t, parent = ev.get("type"), ev.get("parent_tool_use_id")
        if t == "stream_event" and not parent:
            _on_stream(ev.get("event") or {})
        elif t == "assistant":
            _on_assistant(ev.get("message") or {})
        elif t == "user" and not parent:
            _on_results(ev.get("message") or {})
        elif t == "system" and ev.get("subtype") == "init":
            AGENT.session = ev.get("session_id") or AGENT.session
            set_state("busy" if AGENT.state == "busy" else "ready")
        elif t == "control_request":
            req = ev.get("request") or {}
            if req.get("subtype") == "can_use_tool":
                threading.Thread(target=_decide, args=(ev.get("request_id"), req, gen), daemon=True).start()
            else:
                _respond(ev.get("request_id"), {})
        elif t == "result":
            AGENT.session = ev.get("session_id") or AGENT.session
            bad = bool(ev.get("is_error")) or ev.get("subtype") not in (None, "success")
            text = str(ev.get("result") or "")
            if bad and ("login" in text.lower() or "api key" in text.lower()):
                text += " Open a terminal, run claude and sign in with /login, then send again."
            publish({"type": "result", "ok": not bad, "text": text if bad else "", "costUsd": ev.get("total_cost_usd")})
            set_state("ready")
    if AGENT.gen != gen:
        return
    tail = " ".join(AGENT.stderr_tail[-3:]).strip()
    AGENT.proc = None
    publish({"type": "notice", "text": f"Claude Code stopped{': ' + tail if tail else '.'}"})
    set_state("exited")


def _drain(proc: subprocess.Popen, gen: int) -> None:
    for line in proc.stderr:
        if AGENT.gen != gen:
            return
        AGENT.stderr_tail.append(line.rstrip())
        del AGENT.stderr_tail[:-20]


def mcp_config() -> str | None:
    path = config.REPO_DIR / ".mcp.json"
    return str(path) if not getattr(sys, "frozen", False) and path.is_file() else None


def start(mode: str = "ask", fresh: bool = False, port: int | None = None) -> dict:
    if mode not in MODES:
        raise ValueError("The mode is ask, auto-edits or plan.")
    found = info()
    if not found["installed"]:
        raise LookupError(found["said"])
    running = AGENT.proc is not None and AGENT.proc.poll() is None
    if running and AGENT.mode == mode and not fresh:
        return AGENT.describe()
    if running or AGENT.proc is not None:
        stop(quiet=True)
    if fresh:
        AGENT.session = None
        with AGENT.lock:
            AGENT.log.clear()
    AGENT.mode = mode

    def words(conf: str | None, note: str | None, _prompt: str | None) -> list[str]:
        args = [found["path"], "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages",
                "--permission-prompt-tool", "stdio", "--permission-mode", MODES[mode]]
        args += ["--append-system-prompt-file", note] if note else ["--append-system-prompt", NOTE]
        if conf:
            args += ["--mcp-config", conf] + (["--strict-mcp-config"] if port else [])
        if AGENT.session:
            args += ["--resume", AGENT.session]
        return args

    forget_files("chat")
    try:
        argv, _ = launch(words, NOTE, inapp_mcp_file("chat", port) if port else mcp_config(), "chat", terminal.work_dir())
    except OSError as exc:
        forget_files("chat")
        set_state("exited")
        raise RuntimeError(f"Claude Code could not start: {exc}")
    AGENT.gen += 1
    gen = AGENT.gen
    AGENT.stderr_tail.clear()
    AGENT.streamed.clear()
    AGENT.names.clear()
    set_state("starting")
    try:
        proc = subprocess.Popen(argv, cwd=terminal.work_dir(), env=child_env(found["path"]) | ({INAPP_VAR: agents.mint("chat")} if port else {}), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
    except OSError as exc:
        forget_files("chat")
        set_state("exited")
        raise RuntimeError(f"Claude Code could not start: {exc}")
    AGENT.proc = proc
    threading.Thread(target=_read, args=(proc, gen), name="claude-read", daemon=True).start()
    threading.Thread(target=_drain, args=(proc, gen), name="claude-err", daemon=True).start()
    _write({"type": "control_request", "request_id": "formcel-init", "request": {"subtype": "initialize", "hooks": None}})
    set_state("ready")
    return AGENT.describe()


def send(text: str) -> None:
    if AGENT.proc is None or AGENT.proc.poll() is not None:
        raise LookupError("Claude Code is not running: start it first.")
    publish({"type": "user", "text": text})
    if not _write({"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}, "parent_tool_use_id": None, "session_id": ""}):
        raise RuntimeError("Claude Code did not take the message.")
    set_state("busy")


def stop(quiet: bool = False) -> dict:
    proc = AGENT.proc
    AGENT.gen += 1
    AGENT.proc = None
    agents.drop("chat")
    forget_files("chat")
    for gate in list(AGENT.waiting.values()):
        gate["allow"] = False
        gate["event"].set()
    if proc is not None:
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
        except OSError:
            pass
    if not quiet:
        publish({"type": "notice", "text": "Stopped."})
    set_state("stopped")
    return AGENT.describe()


TERMINAL_NOTE = ("You are Claude Code running in the terminal dock inside FormCel, the spreadsheet app open on this computer. "
                 "Work on the open workbook with the formcel MCP server's tools: list_commands finds a command, describe_command explains it "
                 "and run_command runs it in the window, where the person sees every change happen. "
                 "Use the formcel-driving skill when it is available.")
INAPP_VAR = agents.INAPP_VAR
_open_lock = threading.Lock()


def program() -> str | None:
    found = located("claude")
    return found.path if found.state == "runs" else None


def inapp_mcp_config(port: int) -> str:
    return json.dumps({"mcpServers": {"formcel_tab": {"type": "http", "url": f"http://127.0.0.1:{port}/mcp", "headers": {agents.INAPP_HEADER: "${" + INAPP_VAR + "}"}}}})


def terminal_env(path: str | None = None, token: str | None = None, extra: dict | None = None) -> dict:
    return agent_lookup.child_env(path, base=terminal.base_env(), front=app_folders(), extra={INAPP_VAR: token or agents.mint(uuid.uuid4().hex)} | (extra or {}), shell_timeout=SHELL_WAIT)


def inapp_mcp_file(owner: str, port: int) -> str:
    return own_file(owner, ".json", inapp_mcp_config(port))


def terminal_words(path: str, mcp_file: str, note: str | None, prompt: str | None, resume: str | None) -> list[str]:
    cmd = [path, "--mcp-config", str(mcp_file), "--allowedTools", "mcp__formcel_tab"]
    cmd += ["--append-system-prompt-file", note] if note else ["--append-system-prompt", TERMINAL_NOTE]
    if resume:
        cmd += ["--strict-mcp-config", "--resume", resume]
    if prompt:
        cmd += ["--", prompt]
    return cmd


def terminal_argv(path: str, mcp_file: str, prompt: str | None, resume: str | None) -> list[str]:
    return agent_lookup.start_argv(terminal_words(path, mcp_file, None, prompt, resume))


def workdir(document_folder: str | None = None) -> str:
    return document_folder if document_folder and os.path.isdir(document_folder) else str(config.DATA_DIR)


def open_terminal(port: int, prompt: str | None = None, resume: str | None = None, cols: int = 100, rows: int = 30,
                  fresh: bool = False, document_folder: str | None = None) -> dict:
    with _open_lock:
        running = terminal.live_claude()
        if running is not None and not fresh and not resume:
            if prompt:
                terminal.write(running.id, PASTE[0] + prompt.replace("\r\n", "\n").replace("\r", "\n") + PASTE[1] + "\r")
            return running.describe()
        found = usable("claude")
        if found.state != "runs":
            raise LookupError(said(found))
        path = found.path
        title = "Claude Code (from Chat)" if resume else "Claude Code"
        folder = terminal.work_dir() if resume else workdir(document_folder)
        token = agents.mint(uuid.uuid4().hex)
        try:
            conf = inapp_mcp_file(token, port)
            cmd, later = launch(lambda m, n, p: terminal_words(path, m, n, p, resume), TERMINAL_NOTE, conf, token, folder, prompt)
            session = terminal.open_session(folder, cols, rows, title, cmd, terminal_env(path, token), "claude")
        except BaseException:
            forget_files(token)
            agents.revoke(token)
            raise
        session.on_close.append(lambda: forget_files(token))
        if later:
            type_when_ready(session, later)
        return session.describe()
