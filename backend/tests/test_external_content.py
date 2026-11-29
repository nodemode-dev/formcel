import time

from app.services import gastriggers, trust, webdata


def _book(client):
    return client.post("/api/workbooks", json={}).json()["id"]


def _resolve(client, wid, keys):
    return client.post("/api/host/resolve", json={"keys": keys, "workbook": wid, "fresh": True}).json()


def test_a_workbook_reads_files_only_after_the_person_allows_it(client, tmp_path):
    data = tmp_path / "numbers.csv"
    data.write_text("a,b\n1,2\n", encoding="utf-8")
    key = f"EXTERNALREF\x1ft:{data}\x1ft:A1:B2"
    wid = _book(client)
    out = _resolve(client, wid, [key])
    assert out["results"][key]["data"] == "e:#N/A" and out["ask"] == "external"
    assert client.get(f"/api/workbooks/{wid}/trust").json()["asked"] is True
    assert client.put(f"/api/workbooks/{wid}/trust", json={"external": True}).json()["external"] is True
    out = _resolve(client, wid, [key])
    assert out["results"][key]["data"].startswith("t:a") and out["ask"] == ""
    other = _book(client)
    client.put(f"/api/workbooks/{other}/trust", json={"external": False})
    out = _resolve(client, other, [key])
    assert out["results"][key]["data"] == "e:#N/A" and out["ask"] == ""


def test_web_functions_refuse_this_computer_and_private_networks(client):
    wid = _book(client)
    client.put(f"/api/workbooks/{wid}/trust", json={"external": True})
    for url in ("http://127.0.0.1:8199/api/health", "http://localhost/", "http://169.254.169.254/latest", "http://10.0.0.1/", "http://[::1]/"):
        key = f"WEBSERVICE\x1ft:{url}"
        out = _resolve(client, wid, [key])["results"][key]
        assert out["data"] == "e:#VALUE!" and "private network" in out["note"], url
    try:
        webdata.fetch("http://192.168.1.1/")
    except webdata.FetchError as e:
        assert "private network" in str(e)
    else:
        raise AssertionError("a private address was fetched")


def test_script_triggers_wait_for_trust(client, monkeypatch):
    wid = _book(client)
    ran = []
    monkeypatch.setattr(gastriggers, "matching", lambda auto, kind: [("onEdit", None)])
    monkeypatch.setattr(gastriggers, "execute", lambda *a, **k: ran.append(a))
    monkeypatch.setattr(gastriggers.gasrun, "available", lambda: True)
    gastriggers.spawn(wid, "edit", {})
    time.sleep(0.3)
    assert ran == []
    trust.put(wid, {"scripts": True})
    gastriggers.spawn(wid, "edit", {})
    time.sleep(0.3)
    assert len(ran) == 1


def test_open_scripts_wait_for_trust(client, monkeypatch):
    wid = _book(client)
    ran = []
    monkeypatch.setattr(gastriggers, "matching", lambda auto, kind: [("onOpen", None)])
    monkeypatch.setattr(gastriggers, "execute", lambda *a, **k: ran.append(a) or {"ok": True})
    out = client.post(f"/api/workbooks/{wid}/server-scripts/open").json()
    assert ran == [] and out["ran"] == []
    trust.put(wid, {"scripts": False})
    client.post(f"/api/workbooks/{wid}/server-scripts/open")
    assert ran == []
    trust.put(wid, {"scripts": True})
    out = client.post(f"/api/workbooks/{wid}/server-scripts/open").json()
    assert len(ran) == 1 and out["ran"][0]["fn"] == "onOpen"


def _db(tmp_path):
    import sqlite3

    path = tmp_path / "rows.sqlite"
    con = sqlite3.connect(path)
    con.execute("create table t (a text)")
    con.execute("insert into t values ('one')")
    con.commit()
    con.close()
    return str(path)


def test_queries_that_run_by_themselves_read_files_only_after_the_person_allows_it(client, tmp_path):
    wid = _book(client)
    q = {"id": "q1", "name": "Rows", "source": {"kind": "sqlite", "path": _db(tmp_path), "sql": "select a from t"}, "steps": [], "target": {"sheet": "Sheet1", "cell": "A1"}, "every": 1}
    out = client.post("/api/queries/run", json={"query": q, "library": {}, "workbook": wid, "automatic": True}).json()
    assert out["rows"] == [] and out["blocked"] and out["ask"] == "external"
    out = client.post("/api/queries/run", json={"query": q, "library": {}, "workbook": wid}).json()
    assert out["rows"][1] == ["one"]
    trust.put(wid, {"external": True})
    out = client.post("/api/queries/run", json={"query": q, "library": {}, "workbook": wid, "automatic": True}).json()
    assert out["rows"][1] == ["one"] and "blocked" not in out


def test_queries_on_this_workbook_run_by_themselves_without_asking(client):
    wid = _book(client)
    q = {"id": "q1", "name": "Own", "source": {"kind": "sheet", "workbook": wid, "range": "A1:A1"}, "steps": [], "target": {"sheet": "Sheet1", "cell": "C1"}}
    out = client.post("/api/queries/run", json={"query": q, "library": {}, "workbook": wid, "automatic": True}).json()
    assert "blocked" not in out


def test_reads_outside_follows_saved_queries_and_merges():
    from app.services import pquery

    own = {"source": {"kind": "sheet", "workbook": "w1"}}
    web = {"id": "web", "name": "Web", "source": {"kind": "csv", "url": "https://example.com/a.csv"}}
    assert not pquery.reads_outside(own, {}, "w1")
    assert pquery.reads_outside({"source": {"kind": "sheet", "workbook": "w2"}}, {}, "w1")
    assert not pquery.reads_outside({"source": {"kind": "csv", "text": "a\n1"}}, {}, "w1")
    assert pquery.reads_outside({"source": {"kind": "query", "query": "Web"}}, {"web": web}, "w1")
    assert pquery.reads_outside({**own, "steps": [{"op": "merge", "query": "web"}]}, {"web": web}, "w1")
    assert pquery.reads_outside({**own, "steps": [{"op": "append", "other": {"source": {"kind": "folder", "path": "x"}}}]}, {}, "w1")


def test_scheduled_queries_wait_for_trust(client, tmp_path):
    from app.services import scheduler
    from app.services.store import store

    wid = _book(client)
    q = {"id": "sq1", "name": "Rows", "source": {"kind": "sqlite", "path": _db(tmp_path), "sql": "select a from t"}, "steps": [], "target": {"sheet": "Sheet1", "cell": "A1"}, "every": 1}
    store().set_automation(wid, {**(store().book(wid).auto or {}), "queries": [q]})
    scheduler._last[(wid, "sq1")] = 0
    assert (wid, "sq1") not in scheduler.due()
    trust.put(wid, {"external": True})
    scheduler._last[(wid, "sq1")] = 0
    assert (wid, "sq1") in scheduler.due()


def test_reads_outside_sees_saved_queries_named_through_parameters(tmp_path):
    from app.services import pquery

    files = {"id": "files", "name": "Files", "source": {"kind": "sqlite", "path": _db(tmp_path), "sql": "select a from t"}}
    q = {"params": [{"name": "src", "value": "Files"}], "source": {"kind": "query", "query": "{{src}}"}, "steps": []}
    assert pquery.reads_outside(q, {"files": files}, "w1")
    merged = {"params": [{"name": "src", "value": "Files"}], "source": {"kind": "sheet", "workbook": "w1"}, "steps": [{"op": "merge", "query": "{{src}}"}]}
    assert pquery.reads_outside(merged, {"files": files}, "w1")


def test_reads_outside_counts_a_query_it_cannot_follow_as_outside():
    from app.services import pquery

    assert pquery.reads_outside({"source": {"kind": "query", "query": "Missing"}}, {}, "w1")
    assert pquery.reads_outside({"source": {"kind": "query", "query": ["x"]}}, {}, "w1")
    assert pquery.reads_outside({"source": {"kind": "sheet", "workbook": "w1"}, "steps": [{"op": "append", "query": {"a": 1}}]}, {}, "w1")


def test_one_malformed_scheduled_query_does_not_stop_the_others(client):
    from app.services import scheduler
    from app.services.store import store

    bad = _book(client)
    store().set_automation(bad, {**(store().book(bad).auto or {}), "queries": [{"id": "b1", "name": "Bad", "source": {"kind": "query", "query": ["x"]}, "steps": [], "every": 1}]})
    good = _book(client)
    q = {"id": "g1", "name": "Own", "source": {"kind": "sheet", "workbook": good, "range": "A1:A1"}, "steps": [], "target": {"sheet": "Sheet1", "cell": "C1"}, "every": 1}
    store().set_automation(good, {**(store().book(good).auto or {}), "queries": [q]})
    scheduler._last[(good, "g1")] = 0
    assert (good, "g1") in scheduler.due()
