import json
import zipfile

from app.services import collab as cb
from app.services.store import store


def _book(client):
    return client.post("/api/workbooks", json={}).json()["id"]


def _share(wid, perm="edit", scope="sheet"):
    return store().publish_sheet(wid, 0, "share", perm, scope)["token"]


def _collab_on_disk(wid):
    with zipfile.ZipFile(store().path(wid)) as z:
        return json.loads(z.read("workbook.json")).get("collab") or {}


def test_a_copied_workbook_starts_without_share_links_or_activity(client):
    wid = _book(client)
    token = _share(wid)
    store().collab_edit(wid, lambda b: cb.chat_add(b.collab, "Owner", "hello"))
    copy = client.post(f"/api/workbooks/{wid}/copy", json={}).json()["id"]
    c = _collab_on_disk(copy)
    assert c.get("shares") == {} and c.get("chat") == [] and c.get("access") == [] and c.get("history") == []
    assert store().find_share(token)[0] == wid


def test_a_personal_template_and_its_workbooks_carry_no_share_links(client):
    wid = _book(client)
    _share(wid)
    tid = store().save_template(wid, "Mine", "")["id"]
    made = store().create_from_personal(None, tid)["id"]
    assert (store()._read(store().template_path(tid)).get("collab") or {}).get("shares") == {}
    assert _collab_on_disk(made).get("shares") == {}


def test_a_share_link_opens_only_the_workbook_that_made_it(client):
    wid = _book(client)
    token = _share(wid)
    other = _book(client)
    link = dict(store().book(wid).collab["shares"][token])
    store().collab_edit(other, lambda b: b.collab["shares"].__setitem__(token, link))
    store().revoke_share(wid, token)
    store().share_index[token] = other
    assert store().find_share(token) is None


def test_unknown_links_do_not_reread_every_workbook(client, monkeypatch):
    import shutil

    wid = _book(client)
    closed = store().dir / "zzclosedcopy1.fcel"
    shutil.copyfile(store().path(wid), closed)
    store().find_share("nothing-here")
    reads = []
    real = store()._read
    monkeypatch.setattr(store(), "_read", lambda p: reads.append(p) or real(p))
    for _ in range(3):
        assert store().find_share("still-nothing") is None
    closed.unlink()
    assert reads == []


def test_a_one_sheet_link_takes_values_but_not_formulas(client):
    wid = _book(client)
    token = _share(wid, "edit", "sheet")
    r = client.post(f"/s/{token}/api/edit", json={"sheet": 0, "cells": [[0, 0, "=Sheet2!A1"]]})
    assert r.status_code == 403
    r = client.post(f"/s/{token}/api/edit", json={"sheet": 0, "cells": [[0, 0, "42"]]})
    assert r.status_code == 200
    whole = _share(wid, "edit", "book")
    r = client.post(f"/s/{whole}/api/edit", json={"sheet": 0, "cells": [[0, 1, "=A1*2"]]})
    assert r.status_code == 200


def test_the_version_index_is_replaced_whole(tmp_path, monkeypatch):
    v = cb.Versions(tmp_path)
    v.folder("w1").mkdir(parents=True)
    v._save("w1", [{"id": "a"}])
    seen = []
    real = cb.os.replace
    monkeypatch.setattr(cb.os, "replace", lambda a, b: seen.append((str(a), str(b))) or real(a, b))
    v._save("w1", [{"id": "a"}, {"id": "b"}])
    assert seen and seen[0][1].endswith("index.json") and seen[0][0] != seen[0][1]
    assert [x["id"] for x in v.index("w1")] == ["a", "b"]


def test_restoring_an_older_version_keeps_a_revoked_link_revoked(client):
    wid = _book(client)
    token = _share(wid)
    made = store().versions.snapshot(wid, store().path(wid), force=True)
    store().revoke_share(wid, token)
    store().restore_version(wid, made["id"], "Owner")
    assert store().find_share(token) is None
    assert store().book(wid).collab["shares"][token]["revoked"] is True
