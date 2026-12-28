import asyncio
import os
import queue
import shutil
import sys
import threading
import uuid
from collections import deque
from pathlib import Path

from .. import config
from . import agent_lookup

try:
    if os.name == "nt":
        from winpty import PtyProcess
    else:
        from ptyprocess import PtyProcessUnicode as PtyProcess
except ImportError:
    PtyProcess = None

SCROLLBACK = 256 * 1024
MIN_COLS, MIN_ROWS = 10, 4
MISSING_PTY = "The terminal needs ptyprocess (pywinpty on Windows): run ./formcel_oc_install, then restart FormCel."


class Session:
    def __init__(self, sid: str, title: str, cwd: str, proc, kind: str = "shell", argv: list[str] | None = None, env: dict | None = None) -> None:
        self.id = sid
        self.title = title
        self.cwd = cwd
        self.proc = proc
        self.chunks: deque[str] = deque()
        self.size = 0
        self.alive = proc is not None
        self.subscribers: set[asyncio.Queue] = set()
        self.lock = threading.Lock()
        self.gen = 0
        self.cols = 100
        self.rows = 30
        self.kind = kind
        self.argv = argv
        self.env = env
        self.on_close: list = []
        self.inbox: queue.SimpleQueue | None = None

    def describe(self) -> dict:
        return {"id": self.id, "title": self.title, "cwd": self.cwd, "alive": self.alive, "kind": self.kind}

    def keep(self, text: str) -> None:
        with self.lock:
            self.chunks.append(text)
            self.size += len(text)
            while self.size > SCROLLBACK and len(self.chunks) > 1:
                self.size -= len(self.chunks.popleft())

    def scrollback(self) -> str:
        with self.lock:
            return "".join(self.chunks)


SESSIONS: dict[str, Session] = {}
_loop: asyncio.AbstractEventLoop | None = None


def bind(loop: asyncio.AbstractEventLoop) -> None:
    global _loop
    _loop = loop


def call_in_loop(fn, *args) -> None:
    if _loop is not None and not _loop.is_closed():
        _loop.call_soon_threadsafe(fn, *args)


def login_shell() -> list[str]:
    if os.name == "nt":
        comspec = os.environ.get("COMSPEC", "")
        if comspec and os.path.isfile(comspec):
            return [comspec]
        powershell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
        return [powershell, "-NoLogo"] if powershell else ["cmd.exe"]
    shell = os.environ.get("SHELL") or shutil.which("bash") or "/bin/sh"
    return [shell, "-l"]


def engine_port() -> str:
    return os.environ.get("FORMCEL_PORT") or str(config.PORT)


def work_dir() -> str:
    return str(Path.home() if getattr(sys, "frozen", False) else config.REPO_DIR)


def base_env() -> dict:
    env = dict(os.environ)
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    env["FORMCEL_TERMINAL"] = "1"
    env["FORMCEL_ENGINE_URL"] = f"http://127.0.0.1:{engine_port()}"
    if not getattr(sys, "frozen", False):
        env["PATH"] = str(config.REPO_DIR) + os.pathsep + env.get("PATH", "")
    else:
        for key in ("LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH"):
            original = env.get(key + "_ORIG")
            if original is None:
                env.pop(key, None)
            else:
                env[key] = original
    return env


def _deliver(session: Session, text: str | None) -> None:
    for q in list(session.subscribers):
        if text is None or q.qsize() < 4000:
            q.put_nowait(text)


def _send(session: Session, text: str | None) -> None:
    if _loop is not None and not _loop.is_closed():
        _loop.call_soon_threadsafe(_deliver, session, text)


def _pump(session: Session, proc, gen: int) -> None:
    while True:
        try:
            text = proc.read(65536)
        except (EOFError, OSError):
            break
        if not text:
            continue
        if session.gen != gen:
            return
        session.keep(text)
        _send(session, text)
    if session.gen != gen:
        return
    session.alive = False
    _send(session, None)


def _spawn(cwd: str, cols: int, rows: int, argv: list[str] | None = None, env: dict | None = None):
    if config.ANDROID:
        raise OSError(config.not_on_android("The terminal"))
    if PtyProcess is None:
        raise OSError(MISSING_PTY)
    return PtyProcess.spawn(argv or login_shell(), cwd=cwd, env=env or base_env(), dimensions=(max(MIN_ROWS, rows), max(MIN_COLS, cols)))


def open_session(cwd: str | None = None, cols: int = 100, rows: int = 30, title: str | None = None,
                 argv: list[str] | None = None, env: dict | None = None, kind: str = "shell", banner: str = "") -> Session:
    where = cwd or work_dir()
    if not os.path.isdir(where):
        raise FileNotFoundError(f"There is no folder {where}.")
    sid = uuid.uuid4().hex[:12]
    shells = sum(1 for s in SESSIONS.values() if s.kind == "shell")
    if kind == "shell":
        env = agent_lookup.shell_env(env or base_env())
    session = Session(sid, title or f"Terminal {shells + 1}", where, None, kind, argv, env)
    if banner:
        session.keep(banner)
    session.proc = _spawn(where, cols, rows, argv, env)
    session.alive = True
    proc = session.proc
    session.cols, session.rows = max(MIN_COLS, cols), max(MIN_ROWS, rows)
    SESSIONS[sid] = session
    threading.Thread(target=_pump, args=(session, proc, 0), name=f"pty-{sid}", daemon=True).start()
    return session


def restart(sid: str) -> Session:
    session = get(sid)
    if session.kind not in ("shell", "claude", "codex", "cursor", "antigravity", "grok", "opencode", "ollama"):
        raise ValueError("The Claude terminal has no shell to restart.")
    old = session.proc
    session.gen += 1
    gen = session.gen
    _stop_feeding(session)
    try:
        old.terminate(force=True)
    except Exception:
        pass
    where = session.cwd if os.path.isdir(session.cwd) else work_dir()
    proc = _spawn(where, session.cols, session.rows, session.argv, session.env)
    with session.lock:
        session.chunks.clear()
        session.size = 0
    session.proc = proc
    session.alive = True
    _send(session, "\x1bc")
    threading.Thread(target=_pump, args=(session, proc, gen), name=f"pty-{sid}-{gen}", daemon=True).start()
    return session


def agent_session() -> Session:
    session = next((s for s in SESSIONS.values() if s.kind == "agent"), None)
    if session is None:
        sid = uuid.uuid4().hex[:12]
        session = Session(sid, "Claude", work_dir(), None)
        session.kind = "agent"
        SESSIONS[sid] = session
    return session


def agent_write(text: str) -> None:
    session = agent_session()
    text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    session.keep(text)
    _send(session, text)


def _feed(proc, inbox: queue.SimpleQueue) -> None:
    while (data := inbox.get()) is not None:
        try:
            proc.write(data)
        except Exception:
            pass


def _stop_feeding(session: Session) -> None:
    with session.lock:
        inbox, session.inbox = session.inbox, None
    if inbox is not None:
        inbox.put(None)


def write(sid: str, data: str) -> None:
    session = get(sid)
    if session.proc is None or not session.alive:
        return
    with session.lock:
        if session.inbox is None:
            session.inbox = queue.SimpleQueue()
            threading.Thread(target=_feed, args=(session.proc, session.inbox), name=f"pty-in-{sid}", daemon=True).start()
        session.inbox.put(data)


def resize(sid: str, cols: int, rows: int) -> None:
    session = get(sid)
    session.cols, session.rows = max(MIN_COLS, cols), max(MIN_ROWS, rows)
    if session.alive and session.proc is not None:
        session.proc.setwinsize(session.rows, session.cols)


def close(sid: str) -> None:
    session = SESSIONS.pop(sid, None)
    if session is None:
        return
    from . import agents

    agents.revoke((session.env or {}).get(agents.INAPP_VAR))
    for done in session.on_close:
        done()
    session.gen += 1
    _stop_feeding(session)
    if session.proc is not None:
        try:
            session.proc.terminate(force=True)
        except Exception:
            pass
    _send(session, None)


def get(sid: str) -> Session:
    session = SESSIONS.get(sid)
    if session is None:
        raise KeyError(sid)
    return session


def live_claude() -> Session | None:
    return next((s for s in SESSIONS.values() if s.kind == "claude" and s.alive), None)


def listing() -> list[dict]:
    return [s.describe() for s in SESSIONS.values()]


def close_all() -> None:
    for sid in list(SESSIONS):
        close(sid)
