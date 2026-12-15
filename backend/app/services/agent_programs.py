import json
import os
import re
import subprocess
import threading
import time
import uuid
from pathlib import Path

from .. import config
from . import agent_lookup, agents, claude_code, providers, terminal

agent_lookup.register("opencode", "OpenCode", ("opencode",), setting="opencodeBin", install="curl -fsSL https://opencode.ai/install | bash",
                      install_windows="npm install -g opencode-ai", home=(".opencode/bin",), windows=("home:.opencode/bin",))
agent_lookup.register("ollama", "Ollama", ("ollama",), setting="ollamaBin", install="curl -fsSL https://ollama.com/install.sh | sh",
                      install_windows="irm https://ollama.com/install.ps1 | iex", windows=("local:Programs/Ollama",),
                      mac_files=("Ollama.app/Contents/Resources/ollama",))
agent_lookup.PROGRAMS["grok"]["title"] = "Grok Build"

PROGRAMS = {
    "codex": {"bin": "codex", "title": "Codex", "install": "npm install -g @openai/codex", "keys": ("OPENAI_API_KEY", "CODEX_API_KEY"), "ask": ("login", "status")},
    "cursor": {"bin": "cursor-agent", "title": "Cursor", "install": "curl https://cursor.com/install -fsS | bash", "keys": ("CURSOR_API_KEY",), "ask": ("status",)},
    "antigravity": {"bin": "agy", "title": "Antigravity", "install": agent_lookup.install("antigravity"), "keys": (), "ask": ()},
    "grok": {"bin": "grok", "title": "Grok Build", "install": agent_lookup.install("grok"), "keys": (), "ask": ()},
    "opencode": {"bin": "opencode", "title": "OpenCode", "install": agent_lookup.install("opencode"), "keys": (), "ask": ()},
    "ollama": {"bin": "ollama", "title": "Ollama", "install": agent_lookup.install("ollama"), "keys": (), "ask": ()},
}
TABS = ("codex", "cursor", "antigravity", "grok", "opencode", "ollama")
OWN_FOLDER = ("antigravity", "grok")
OPENCODE_VAR = "OPENCODE_CONFIG"
OLLAMA_WAIT = 15.0
MCP_URL_VAR = "FORMCEL_MCP_URL"
TAB_SERVER = "formcel_tab"
_ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
_cache: dict = {"at": 0.0, "value": None}


def find(kind: str) -> str | None:
    return claude_code.located(kind).path


def status(fresh: bool = False) -> dict:
    out = {}
    for kind, p in PROGRAMS.items():
        found = claude_code.located(kind, fresh)
        out[kind] = agent_lookup.answer(found, p["install"], claude_code.OTHERWISE) | {"signedIn": None, "install": "" if found.state == "runs" else p["install"], "title": p["title"]}
    return _ollama_note(out)


def ollama_address() -> str:
    p = providers.find(providers.load(), "ollama") or {}
    return p.get("base_url") or "http://127.0.0.1:11434/v1"


def _ollama_note(out: dict) -> dict:
    row = out.get("ollama")
    if row and not row.get("installed") and providers.answers(ollama_address()):
        row["note"] = f"An Ollama server answers at {ollama_address()}. Choose Ollama under the assistant's Provider settings to use its models."
    return out


def _say(path: str, args: tuple) -> tuple[int, str]:
    try:
        out = agent_lookup.run([path, *args], claude_code.child_env(path), 10)
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return out.returncode, _ANSI.sub("", out.stdout)


def _signed_in(kind: str, path: str) -> bool | None:
    p = PROGRAMS[kind]
    if not p["ask"]:
        return None
    if any(os.environ.get(k) for k in p["keys"]):
        return True
    said = _say(path, p["ask"])[1].lower()
    if "not logged in" in said or "not signed in" in said:
        return False
    return True if "logged in" in said or "signed in" in said else None


def report(fresh: bool = False) -> dict:
    if not fresh and _cache["value"] is not None and time.time() - _cache["at"] < 60:
        return _cache["value"]
    out = {"claude": {**claude_code.info(fresh=fresh), "title": "Claude Code"}}
    for kind, p in PROGRAMS.items():
        found = claude_code.located(kind, fresh)
        out[kind] = agent_lookup.answer(found, p["install"], claude_code.OTHERWISE) | {
            "signedIn": _signed_in(kind, found.path) if found.state == "runs" else None, "install": p["install"], "title": p["title"]}
    out = _ollama_note(out)
    _cache["value"], _cache["at"] = out, time.time()
    return out


def tab_command(kind: str, path: str, port: int, plain: bool = False) -> list[str]:
    if kind != "codex":
        return [path]
    if plain:
        return [path, "-c", f"mcp_servers.{TAB_SERVER}.url=http://127.0.0.1:{port}/mcp",
                "-c", f"mcp_servers.{TAB_SERVER}.env_http_headers.{agents.INAPP_HEADER}={agents.INAPP_VAR}"]
    return [path, "-c", f'mcp_servers.{TAB_SERVER}.url="http://127.0.0.1:{port}/mcp"',
            "-c", f'mcp_servers.{TAB_SERVER}.env_http_headers={{"{agents.INAPP_HEADER}"="{agents.INAPP_VAR}"}}']


def tab_argv(kind: str, path: str, port: int) -> list[str]:
    try:
        return agent_lookup.start_argv(tab_command(kind, path, port))
    except agent_lookup.CommandLineRefused:
        if kind != "codex" or not agent_lookup.windows():
            raise
    return agent_lookup.start_argv(tab_command(kind, path, port, plain=True))


def cursor_config(folder: str, port: int) -> None:
    path = Path(folder) / ".cursor" / "mcp.json"
    try:
        held = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        servers = held.get("mcpServers", {}) if isinstance(held, dict) else None
        if not isinstance(servers, dict):
            return
        held["mcpServers"] = servers | {TAB_SERVER: {"url": f"http://127.0.0.1:{port}/mcp", "headers": {agents.INAPP_HEADER: "${env:" + agents.INAPP_VAR + "}"}}}
        path.parent.mkdir(exist_ok=True)
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
            json.dump(held, f, indent=2)
        os.chmod(path, 0o600)
    except (OSError, ValueError):
        return


def open_terminal(kind: str, port: int, cols: int, rows: int, document_folder: str | None = None) -> dict:
    if kind not in TABS:
        raise ValueError(f"No agent program called {kind}")
    found = claude_code.usable(kind)
    if found.state != "runs":
        raise LookupError(claude_code.said(found))
    path = found.path
    folder = claude_code.workdir(document_folder) if document_folder else str(config.DATA_DIR)
    if kind == "ollama":
        return open_ollama(path, folder, cols, rows)
    argv = tab_argv(kind, path, port)
    token = agents.mint(uuid.uuid4().hex)
    env = claude_code.terminal_env(path, token, {MCP_URL_VAR: f"http://127.0.0.1:{port}/mcp"})
    own = tab_folder(kind) if kind in OWN_FOLDER else None
    folder = str(own) if own else folder
    if kind == "cursor":
        cursor_config(folder, port)
    made = opencode_config(port) if kind == "opencode" else None
    if made:
        env[OPENCODE_VAR] = str(made)
    try:
        if own:
            write_tab_entry(own, port, token)
        session = terminal.open_session(folder, cols, rows, PROGRAMS[kind]["title"], argv, env, kind)
    except Exception:
        if own:
            remove_tab_entry(own, token)
        drop_file(made)
        agents.revoke(token)
        raise
    if own:
        session.on_close.append(lambda: remove_tab_entry(own, token))
    if made:
        session.on_close.append(lambda: drop_file(made))
    return session.describe()


def opencode_config(port: int) -> Path:
    folder = tab_folder("opencode")
    made = folder / f"opencode-{uuid.uuid4().hex[:12]}.json"
    entry = {"type": "remote", "url": f"http://127.0.0.1:{port}/mcp", "enabled": True, "headers": {agents.INAPP_HEADER: "{env:" + agents.INAPP_VAR + "}"}}
    _replace(made, {"$schema": "https://opencode.ai/config.json", "mcp": {TAB_SERVER: entry}})
    return made


def drop_file(made: Path | None) -> None:
    if made is not None:
        made.unlink(missing_ok=True)


def ollama_model(path: str) -> str | None:
    chosen = (providers.find(providers.load(), "ollama") or {}).get("model")
    if chosen:
        return chosen
    try:
        out = agent_lookup.run([path, "list"], claude_code.child_env(path), OLLAMA_WAIT)
    except (OSError, subprocess.SubprocessError):
        return None
    rows = [line.split()[0] for line in (out.stdout or "").splitlines()[1:] if line.strip()]
    return rows[0] if rows else None


def open_ollama(path: str, folder: str, cols: int, rows: int) -> dict:
    model = ollama_model(path)
    env = agent_lookup.child_env(path, base=terminal.base_env())
    argv = agent_lookup.start_argv([path, "run", model] if model else [path, "list"], env)
    return terminal.open_session(folder, cols, rows, PROGRAMS["ollama"]["title"], argv, env, "ollama").describe()


TITLES = {"claude": "Claude Code", **{kind: p["title"] for kind, p in PROGRAMS.items()}}


def _forget_when_done(session: terminal.Session) -> None:
    def wait() -> None:
        while session.alive:
            time.sleep(1.0)
        agent_lookup.forget()
        _cache["value"] = None
        claude_code._cache["value"] = None
    threading.Thread(target=wait, name=f"install-{session.id}", daemon=True).start()


def install_tab(kind: str, cols: int, rows: int) -> dict:
    title = f"Install {TITLES[kind]}"
    argv = agent_lookup.install_argv(kind, terminal.base_env())
    if not argv:
        raise LookupError(f"FormCel has no install command for {TITLES[kind]} on this computer.")
    running = next((s for s in terminal.SESSIONS.values() if s.kind == "shell" and s.alive and s.title == title), None)
    if running is not None:
        return running.describe() | {"install": agent_lookup.install(kind)}
    shown = f"\x1b[1m$ {agent_lookup.install(kind)}\x1b[0m\r\n"
    session = terminal.open_session(str(Path.home()), cols, rows, title, argv, terminal.base_env(), "shell", shown)
    _forget_when_done(session)
    return session.describe() | {"install": agent_lookup.install(kind)}


def tab_folder(kind: str) -> Path:
    folder = config.DATA_DIR / "agent-tabs" / kind
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _mcp_file(folder: Path) -> Path:
    return folder / ".mcp.json" if folder.name == "grok" else folder / ".agents" / "mcp_config.json"


def _entry(folder: Path, port: int, token: str) -> dict:
    url = f"http://127.0.0.1:{port}/mcp"
    if folder.name == "grok":
        return {"type": "http", "url": url, "headers": {agents.INAPP_HEADER: token}}
    return {"serverUrl": url, "headers": {agents.INAPP_HEADER: token}}


def _servers(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8") or "{}") if path.exists() else {}
    except ValueError:
        raise OSError(f"{path} is not valid JSON, so FormCel left it alone and did not open the tab") from None
    if not isinstance(data, dict) or not isinstance(data.get("mcpServers", {}), dict):
        raise OSError(f"{path} is not an MCP servers file FormCel can read, so it was left alone")
    return data


def _replace(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + f".part-{os.getpid()}")
    with os.fdopen(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2) + "\n")
    os.replace(part, path)


def write_tab_entry(folder: Path, port: int, token: str) -> None:
    path = _mcp_file(folder)
    data = _servers(path)
    data.setdefault("mcpServers", {})[TAB_SERVER] = _entry(folder, port, token)
    _replace(path, data)


def remove_tab_entry(folder: Path, token: str) -> None:
    path = _mcp_file(folder)
    try:
        data = _servers(path)
        entry = data.get("mcpServers", {}).get(TAB_SERVER)
        if not isinstance(entry, dict) or (entry.get("headers") or {}).get(agents.INAPP_HEADER) != token:
            return
        del data["mcpServers"][TAB_SERVER]
        _replace(path, data)
    except (OSError, ValueError):
        return
