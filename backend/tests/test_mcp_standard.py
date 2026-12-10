import importlib
import json
import os
import re
import stat
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient

from app import config, window_key
from app.routers import commands, mcp
from app.services import agents, aiclient

from conftest import REPO

WS = "ws://127.0.0.1:8199"
COMMAND = {"id": "demo-bold", "title": "Bold", "description": "Make the selection bold", "changes": True, "keys": None,
           "params": ["text", "password", "sql", "params", "path", "options"], "paths": ["path"]}
HELLO = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "probe-agent"}}}


def rpc(name, arguments, call_id=2):
    return {"jsonrpc": "2.0", "id": call_id, "method": "tools/call", "params": {"name": name, "arguments": arguments}}


@pytest.fixture()
def bare(app):
    with TestClient(app, base_url="http://127.0.0.1:8199") as c:
        yield c


@pytest.fixture()
def agent_headers(bare):
    from app import agent_key

    token = agent_key.read(config.DATA_DIR)
    assert token
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(autouse=True)
def fresh_consent(monkeypatch):
    for name in ("_declined", "ALWAYS_TOOLS"):
        held = getattr(mcp, name, None)
        if isinstance(held, (dict, set)):
            held.clear()
    yield
    for name in ("_declined", "ALWAYS_TOOLS"):
        held = getattr(mcp, name, None)
        if isinstance(held, (dict, set)):
            held.clear()


def get_routes(app):
    for path, ops in app.openapi()["paths"].items():
        for method in ops:
            if method.upper() == "GET":
                yield path


def test_mcp_needs_the_agent_key(bare):
    r = bare.post("/mcp", json=HELLO)
    assert r.status_code == 403 and "agent key" in r.json()["detail"]


def test_the_agent_key_opens_mcp_and_the_catalogue_reads_only(bare, agent_headers):
    assert bare.post("/mcp", json=HELLO, headers=agent_headers).status_code == 200
    assert bare.get("/api/commands", headers=agent_headers).status_code == 200
    for method, path in (("GET", "/api/settings/app"), ("GET", "/api/agents/allowed"), ("PUT", "/api/agents/allowed"),
                         ("POST", "/api/window/ticket"), ("POST", "/api/commands/demo-bold"), ("PUT", "/api/commands"),
                         ("GET", "/api/workbooks"), ("GET", "/api/v1/workbooks")):
        assert bare.request(method, path, headers=agent_headers, json={}).status_code == 403, (method, path)


def test_api_gets_need_the_window(app, bare):
    aiclient.set_api_token("")
    loose = []
    for path in get_routes(app):
        if path in window_key.OPEN or not path.startswith("/api"):
            continue
        r = bare.get(re.sub(r"\{[^}]+\}", "zz1", path))
        if r.status_code != 403:
            loose.append(f"{path} {r.status_code}")
    assert loose == []
    for path in ("/api/health", "/api/version"):
        assert bare.get(path).status_code == 200


def test_the_rest_api_without_a_token_answers_only_the_window(bare, client):
    aiclient.set_api_token("")
    assert bare.get("/api/v1/workbooks").status_code == 403
    assert client.get("/api/v1/workbooks").status_code == 200


def test_the_agent_key_file_is_private_and_only_its_digest_is_kept(bare):
    from app import agent_key

    path = agent_key.path_in(config.DATA_DIR)
    token = path.read_text(encoding="utf-8").strip()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert agent_key.valid(token) and not agent_key.valid(token + "x") and not agent_key.valid(window_key.KEY)
    assert token not in json.dumps({k: (v.hex() if isinstance(v, bytes) else str(v)) for k, v in agent_key._STATE.items()})


def test_withdraw_leaves_another_engines_key(tmp_path):
    from app import agent_key

    held = dict(agent_key._STATE)
    try:
        agent_key.issue(tmp_path)
        agent_key.path_in(tmp_path).write_text("someone-else\n", encoding="utf-8")
        agent_key.withdraw()
        assert agent_key.path_in(tmp_path).read_text(encoding="utf-8") == "someone-else\n"
    finally:
        agent_key._STATE.update(held)


@pytest.fixture()
def claimable(monkeypatch):
    monkeypatch.setattr(window_key, "CLAIM_CODE", "launcher-code-for-tests-0001", raising=False)
    monkeypatch.setitem(window_key.STATE, "claimed", False)
    monkeypatch.setitem(window_key.STATE, "secondClaim", False)
    monkeypatch.setenv("FORMCEL_WINDOW_CLAIM_PRINT", "1")
    monkeypatch.delenv(window_key.STDOUT_ENV, raising=False)
    return "launcher-code-for-tests-0001"


def test_no_first_come_claim(bare, claimable):
    assert bare.post("/api/window/key").status_code in (403, 404)
    assert bare.post("/api/window/key", json={"code": "wrong-code-wrong-code"}).status_code == 403
    assert window_key.STATE["claimed"] is False


def test_the_claim_takes_the_launchers_code_once(bare, claimable):
    first = bare.post("/api/window/key", json={"code": claimable})
    assert first.status_code == 200 and window_key.valid(first.json()["key"])
    assert bare.post("/api/window/key", json={"code": claimable}).status_code == 409
    assert bare.post("/api/window/key", json={"code": "wrong-code-wrong-code"}).status_code == 403


def test_no_terminal_means_no_claim(bare, claimable, monkeypatch):
    monkeypatch.delenv("FORMCEL_WINDOW_CLAIM_PRINT")
    monkeypatch.setattr(sys, "stderr", open(os.devnull, "w"))
    assert bare.post("/api/window/key", json={"code": claimable}).status_code == 404


def test_stdout_mode_has_no_claim_route(bare, claimable, monkeypatch):
    monkeypatch.setenv(window_key.STDOUT_ENV, "1")
    assert bare.post("/api/window/key", json={"code": claimable}).status_code == 404


def test_announce_prints_only_when_it_may(claimable, monkeypatch, capsys):
    assert window_key.announce("http://localhost:5199")
    assert f"#claim={claimable}" in capsys.readouterr().err
    monkeypatch.delenv("FORMCEL_WINDOW_CLAIM_PRINT")
    monkeypatch.setattr(sys, "stderr", open(os.devnull, "w"))
    assert not window_key.announce("http://localhost:5199")


def test_the_claim_code_leaves_the_environment():
    assert window_key.CLAIM_ENV not in os.environ


def test_a_reload_keeps_the_window_and_the_claim_closed(tmp_path, claimable, monkeypatch):
    monkeypatch.setattr(window_key, "_CLAIM_GIVEN", claimable)
    monkeypatch.setitem(window_key._SESSION, "path", tmp_path / window_key.SESSION_FILE)
    held = dict(window_key._DIGESTS)
    try:
        key = window_key.claim(claimable)
        record = (tmp_path / window_key.SESSION_FILE).read_text(encoding="utf-8")
        assert key and key not in record and stat.S_IMODE((tmp_path / window_key.SESSION_FILE).stat().st_mode) == 0o600
        window_key._DIGESTS["key"] = b"\0" * 32
        window_key.STATE["claimed"] = False
        assert window_key.restore(tmp_path) and window_key.STATE["claimed"] and window_key.valid(key)
    finally:
        window_key._DIGESTS.update(held)


def test_a_planted_session_record_restores_nothing(tmp_path, claimable, monkeypatch):
    import hashlib

    monkeypatch.setattr(window_key, "_CLAIM_GIVEN", claimable)
    held = dict(window_key._DIGESTS)
    planted = hashlib.sha256(b"planted-key").hexdigest()
    target = tmp_path / window_key.SESSION_FILE
    try:
        for record in ({"code": hashlib.sha256(claimable.encode()).hexdigest(), "key": planted},
                       {"key": planted, "mac": "0" * 64}):
            target.write_text(json.dumps(record), encoding="utf-8")
            target.chmod(0o600)
            window_key.STATE["claimed"] = False
            assert not window_key.restore(tmp_path) and not window_key.valid("planted-key")
        window_key._SESSION["path"] = target
        key = window_key.claim(claimable)
        assert "code" not in json.loads(target.read_text(encoding="utf-8"))
        target.chmod(0o644)
        window_key.STATE["claimed"] = False
        assert not window_key.restore(tmp_path)
        target.chmod(0o600)
        monkeypatch.setattr(window_key, "_CLAIM_GIVEN", "")
        assert not window_key.restore(tmp_path) and key
    finally:
        window_key._DIGESTS.update(held)


def test_a_ticket_opens_one_download_for_a_short_time(bare, client):
    wid = client.post("/api/workbooks", json={"title": "Tickets"}).json()["id"]
    path = f"/api/workbooks/{wid}/export.csv"
    assert bare.get(path).status_code == 403
    assert bare.post("/api/window/ticket", json={"path": path}).status_code == 403
    given = client.post("/api/window/ticket", json={"path": path}).json()
    assert bare.get(path, params={given["param"]: given["ticket"]}).status_code == 200
    other = f"/api/workbooks/{wid}/export.tsv"
    assert bare.get(other, params={given["param"]: given["ticket"]}).status_code == 403
    stale = f"{int(time.time()) - 5}.{given['ticket'].split('.', 1)[1]}"
    assert bare.get(path, params={given["param"]: stale}).status_code == 403
    assert bare.get(path, params={given["param"]: given["ticket"], "sheet": "other"}).status_code == 403
    assert bare.get(path, params={given["param"]: "1.é"}).status_code == 403
    assert client.post("/api/window/ticket", json={"path": "/api/settings/app"}).status_code == 422


def test_a_ticket_covers_its_query(bare, client):
    wid = client.post("/api/workbooks", json={"title": "Query"}).json()["id"]
    path = f"/api/workbooks/{wid}/export.csv"
    given = client.post("/api/window/ticket", json={"path": path, "query": "b=2&a=1"}).json()
    assert bare.get(path, params={"a": "1", "b": "2", given["param"]: given["ticket"]}).status_code == 200
    assert bare.get(path, params={"a": "1", "b": "3", given["param"]: given["ticket"]}).status_code == 403


def test_every_tool_has_a_title_and_four_boolean_hints():
    for tool in mcp.TOOLS:
        hints = tool["annotations"]
        assert tool["title"] and tool["title"] != tool["name"] and hints["title"] == tool["title"]
        assert all(isinstance(hints[h], bool) for h in ("readOnlyHint", "destructiveHint", "idempotentHint", "openWorldHint"))
        assert not (hints["readOnlyHint"] and hints["destructiveHint"])
        assert tool["inputSchema"]["additionalProperties"] is False
    run = next(t for t in mcp.TOOLS if t["name"] == "run_command")["annotations"]
    assert run["destructiveHint"] and run["openWorldHint"] and not run["readOnlyHint"]


def test_the_tool_helper_refuses_bad_declarations():
    with pytest.raises(ValueError):
        mcp._tool("x", "X tool", "d", {}, readOnlyHint=True, destructiveHint=True, idempotentHint=True, openWorldHint=False)
    with pytest.raises(TypeError):
        mcp._tool("x", "X tool", "d", {}, readOnlyHint=1, destructiveHint=False, idempotentHint=True, openWorldHint=False)
    with pytest.raises(ValueError):
        mcp._tool("x", "x", "d", {}, readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
    with pytest.raises(ValueError):
        mcp._tool("x", "X tool", "d", {}, ["id"], readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)
    with pytest.raises(TypeError):
        mcp._tool("x", "X tool", "d", {}, readOnlyHint=True, destructiveHint=False, idempotentHint=True)


def test_unknown_and_wrong_typed_arguments_name_what_the_tool_takes(client):
    out = client.post("/mcp", json=rpc("describe_command", {"id": "a", "extra": 1})).json()["result"]
    assert out["isError"] and "extra" in out["content"][0]["text"] and "id (string, required)" in out["content"][0]["text"]
    out = client.post("/mcp", json=rpc("list_commands", {"text": 5})).json()["result"]
    assert out["isError"] and "text must be a string" in out["content"][0]["text"]


def test_results_carry_structured_content(client, monkeypatch):
    monkeypatch.setattr(commands, "_catalogue", [COMMAND])
    out = client.post("/mcp", json=rpc("describe_command", {"id": "demo-bold"})).json()["result"]
    assert not out["isError"] and out["structuredContent"]["id"] == "demo-bold"


@pytest.fixture()
def window(client, monkeypatch):
    monkeypatch.setattr(commands, "_catalogue", [COMMAND])
    client.put("/api/agents/allowed", json={"allowed": False})
    with client.websocket_connect(WS + "/api/live") as ws:
        ws.send_text(json.dumps({"type": "key", "key": window_key.KEY}))
        yield ws
    client.put("/api/agents/allowed", json={"allowed": False})


def session(client, name="probe-agent"):
    hello = {**HELLO, "params": {**HELLO["params"], "clientInfo": {"name": name}}}
    return {"mcp-session-id": client.post("/mcp", json=hello).headers["mcp-session-id"]}


def ask(client, ws, headers, params, answer):
    box = {}
    worker = threading.Thread(target=lambda: box.update(out=client.post("/mcp", json=rpc("run_command", {"id": "demo-bold", "params": params}), headers=headers).json()["result"]))
    worker.start()
    question = ws.receive_json()
    ws.send_json({"t": "result", "id": question["id"], "ok": True, "result": answer})
    ws.receive_json()
    if answer.get("allowed"):
        run = ws.receive_json()
        ws.send_json({"t": "result", "id": run["id"], "ok": True, "result": {"ran": True}})
    worker.join(20)
    return question["params"], box["out"]


def test_run_command_never_offers_always_and_always_does_not_stick(client, window):
    headers = session(client)
    asked, out = ask(client, window, headers, {}, {"allowed": True})
    assert asked["answers"] == ["deny", "once"] and not out["isError"]
    assert agents.allowed() is False
    again, out = ask(client, window, headers, {}, {"allowed": True, "once": True})
    assert again["answers"] == ["deny", "once"] and not out["isError"]


def test_the_question_shows_every_argument_in_full_with_control_characters_escaped(client, window):
    text = "x" * 3000 + "‮ end"
    asked, _ = ask(client, window, session(client), {"text": text, "password": "hunter2"}, {"allowed": False})
    assert "x" * 3000 in asked["what"] and "\\u{202E}" in asked["what"] and "\\u{2028}" in asked["what"]
    assert "‮" not in asked["what"] and "hunter2" not in asked["what"] and "demo-bold" in asked["what"]
    assert asked["expiresIn"] == 90


def test_the_agent_is_labelled_as_an_outside_agent(client, window):
    asked, _ = ask(client, window, session(client, agents.INAPP_CLIENT + "​"), {}, {"allowed": False})
    assert asked["agent"].startswith("Outside agent: ") and "\\u{200B}" in asked["agent"]


def test_arguments_too_long_to_show_are_refused(client, window):
    out = client.post("/mcp", json=rpc("run_command", {"id": "demo-bold", "params": {"text": "y" * 30_000}}), headers=session(client)).json()["result"]
    assert out["isError"] and "too long" in out["content"][0]["text"]


def test_path_params_are_refused_before_any_question(client, window, monkeypatch):
    monkeypatch.setattr(agents, "allowed", lambda: True)
    headers = session(client)
    for params in ({"path": "/etc/hosts", "sql": "select 1"}, {"db": "orders.db"}, {"workbook": "x"}):
        out = client.post("/mcp", json=rpc("run_command", {"id": "demo-bold", "params": params}), headers=headers).json()["result"]
        assert out["isError"] and "does not take" in out["content"][0]["text"] and "text, password, sql, params, options" in out["content"][0]["text"]
    for params in ({"options": {"anything": "/etc/hosts"}}, {"text": "~/secrets"}, {"sql": "a/../../b"}, {"params": {"v": "C:\\x"}},
                   {"text": "file:///etc/hosts"}, {"options": ["ok", "\\\\server\\share"]}, {"options": {"/abs": 1}}):
        out = client.post("/mcp", json=rpc("run_command", {"id": "demo-bold", "params": params}), headers=headers).json()["result"]
        assert out["isError"] and "looks like" in out["content"][0]["text"], params


def test_a_command_that_declares_no_params_takes_none(client, window, monkeypatch):
    monkeypatch.setattr(commands, "_catalogue", [{**COMMAND, "params": None, "paths": None}])
    monkeypatch.setattr(agents, "allowed", lambda: True)
    out = client.post("/mcp", json=rpc("run_command", {"id": "demo-bold", "params": {"name": "x"}}), headers=session(client)).json()["result"]
    assert out["isError"] and "no params" in out["content"][0]["text"]


def test_secret_names_follow_the_family_rule_and_show_a_fingerprint():
    for name in ("password", "db_password", "accessKey", "api-key", "AuthHeader", "signing_key", "bearerToken"):
        assert mcp.is_secret_name(name), name
    for name in ("key", "keyboard", "author", "text", "monkey"):
        assert not mcp.is_secret_name(name), name
    shown = mcp._describe_args("demo-bold", {"accessKey": {"nested": "hunter2"}, "options": {"token": "kept visible"}})
    assert "hunter2" not in shown and "sha256" in shown and "kept visible" in shown


def test_opener_prefixes_are_refused_as_paths():
    for value in ("pipe:cat", "data:text/plain,x", "concat:a|b", "subfile,,start,0,end,0,,:x", "FILE:x"):
        assert mcp._looks_like_path(value), value
    for value in ("Hello, world", "Note: read this", "https://example.com"):
        assert not mcp._looks_like_path(value), value


def test_the_saved_switch_does_not_skip_the_question_for_run_command(client, window):
    client.put("/api/agents/allowed", json={"allowed": True})
    asked, out = ask(client, window, session(client), {}, {"allowed": False})
    assert asked["tool"] == "run_command" and asked["answers"] == ["deny", "once"] and out["isError"]


def test_the_saved_switch_still_covers_an_ordinary_tool(monkeypatch):
    import asyncio

    monkeypatch.setattr(agents, "allowed", lambda: True)
    monkeypatch.setattr(mcp.bridge, "connected", lambda: False)
    assert asyncio.run(mcp.consent("Outside agent: probe", "demo-bold", None, {}, "ordinary_tool")) is None
    assert asyncio.run(mcp.consent("Outside agent: probe", "demo-bold", None, {}, "run_command")) == mcp.NO_WINDOW


def test_questions_wait_at_most_ninety_seconds_and_four_at_a_time():
    assert mcp.CONSENT_SECONDS == 90 and mcp.MAX_WAITING == 4


def test_no_window_is_refused_with_a_sentence(client, monkeypatch):
    monkeypatch.setattr(commands, "_catalogue", [COMMAND])
    client.put("/api/agents/allowed", json={"allowed": False})
    out = client.post("/mcp", json=rpc("run_command", {"id": "demo-bold"}), headers=session(client)).json()["result"]
    assert out["isError"] and "No FormCel window is open" in out["content"][0]["text"]


def test_the_stdio_bridge_and_the_cli_send_the_agent_key(tmp_path, monkeypatch):
    monkeypatch.setenv("FORMCEL_DATA_DIR", str(tmp_path))
    (tmp_path / "mcp-agent.key").write_text("agent-token-for-tests\n", encoding="utf-8")
    sys.path.insert(0, str(REPO / "setup"))
    try:
        bridge = importlib.import_module("mcp_stdio")
        assert bridge.agent_headers() == {"Authorization": "Bearer agent-token-for-tests"}
    finally:
        sys.path.remove(str(REPO / "setup"))
    for name in (".mcp.json", ".cursor/mcp.json", ".codex/config.toml", ".claude-plugin/plugin.json"):
        assert "agent-token" not in (REPO / name).read_text(encoding="utf-8")


def test_a_report_carries_formtxts_agent_key(client, tmp_path, monkeypatch):
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["content-length"]))
            seen.append(self.headers.get("authorization"))
            body = json.dumps({"id": "r1", "title": "R", "records": 0, "file": ""}).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("FORMTXT_ENGINE_PORT", str(server.server_address[1]))
    monkeypatch.setenv("FORMTXT_DATA_DIR", str(tmp_path))
    (tmp_path / "mcp-agent.key").write_text("formtxt-agent-token\n", encoding="utf-8")
    try:
        wid = client.post("/api/workbooks", json={"title": "Report"}).json()["id"]
        assert client.put(f"/api/workbooks/{wid}/automation", json={"settings": {"dbPath": str(tmp_path / "x.db")}}).status_code == 200
        assert client.post(f"/api/workbooks/{wid}/report", json={"template": "doc1", "sql": "select 1"}).status_code == 200
        assert seen == ["Bearer formtxt-agent-token"]
    finally:
        server.shutdown()
        server.server_close()


def test_formtxts_agent_key_goes_only_to_formtxts_port(client, tmp_path, monkeypatch):
    elsewhere = []

    def listener(reply):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.rfile.read(int(self.headers.get("content-length") or 0))
                reply(self)

            do_GET = do_POST

            def log_message(self, *a):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server

    def record(handler):
        elsewhere.append(handler.headers.get("authorization"))
        handler.send_response(200)
        handler.end_headers()

    other = listener(record)
    target = f"http://127.0.0.1:{other.server_address[1]}/"

    def bounce(handler):
        handler.send_response(307)
        handler.send_header("location", target)
        handler.end_headers()

    formtxt = listener(bounce)
    monkeypatch.setenv("FORMTXT_ENGINE_PORT", str(formtxt.server_address[1]))
    monkeypatch.setenv("FORMTXT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("http_proxy", target)
    monkeypatch.setenv("HTTP_PROXY", target)
    monkeypatch.setenv("no_proxy", "")
    (tmp_path / "mcp-agent.key").write_text("formtxt-agent-token\n", encoding="utf-8")
    try:
        wid = client.post("/api/workbooks", json={"title": "Report"}).json()["id"]
        assert client.put(f"/api/workbooks/{wid}/automation", json={"settings": {"dbPath": str(tmp_path / "x.db")}}).status_code == 200
        assert client.post(f"/api/workbooks/{wid}/report", json={"template": "doc1", "sql": "select 1"}).status_code != 200
        assert elsewhere == []
    finally:
        for server in (formtxt, other):
            server.shutdown()
            server.server_close()
