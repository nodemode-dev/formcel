import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SETUP = REPO / "setup"


def notices_module():
    sys.path.insert(0, str(SETUP))
    try:
        spec = importlib.util.spec_from_file_location("formcel_notices", SETUP / "notices.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(str(SETUP))


def test_the_notices_cover_everything_that_ships():
    assert notices_module().check() == []


def test_the_check_names_a_crate_npm_package_and_python_package_without_a_notice(tmp_path, monkeypatch):
    notices = notices_module()
    kept = [s for s in notices._previous() if (s.kind, s.name) not in {("crate", "tauri"), ("npm", "@xterm/xterm"), ("python", "fastapi")}]
    out = tmp_path / "THIRD-PARTY-NOTICES.txt"
    out.write_text(notices.notices_texts.render(kept), encoding="utf-8")
    monkeypatch.setattr(notices, "OUT", str(out))
    problems = notices.check()
    assert any(p.startswith("crate tauri ") and p.endswith("ships but has no notice") for p in problems)
    assert "npm @xterm/xterm 6.0.0 ships but has no notice" in problems
    assert "python fastapi 0.141.1 is pinned but the notices list None" in problems


def test_the_check_names_a_notice_for_something_that_no_longer_ships(tmp_path, monkeypatch):
    notices = notices_module()
    stale = notices.Section("npm", "left-pad", "1.3.0", "WTFPL", "https://example.invalid", [], "")
    out = tmp_path / "THIRD-PARTY-NOTICES.txt"
    out.write_text(notices.notices_texts.render([*notices._previous(), stale]), encoding="utf-8")
    monkeypatch.setattr(notices, "OUT", str(out))
    assert notices.check() == ["npm left-pad 1.3.0 has a notice but no longer ships"]


def test_a_missing_notices_file_is_named(tmp_path, monkeypatch):
    notices = notices_module()
    monkeypatch.setattr(notices, "OUT", str(tmp_path / "none.txt"))
    problems = notices.check()
    assert len(problems) == 1 and problems[0].endswith("none.txt is missing")


def test_the_file_reads_back_with_every_section_and_its_texts():
    notices = notices_module()
    text = (REPO / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8")
    sections = notices.notices_texts.parse(text)
    heads = [line for line in text.split("\n") if notices.notices_texts.HEADER_LINE.match(line)]
    assert [f"{s.kind}: {s.name} {s.version}" for s in sections] == heads
    again = notices.notices_texts.parse(notices.notices_texts.render(sections))
    assert [(s.name, [(n, b.rstrip()) for n, b in s.files]) for s in again] == [(s.name, [(n, b.rstrip()) for n, b in s.files]) for s in sections]


def test_what_is_left_out_of_the_frozen_engine_has_no_python_notice_and_the_window_typescript_has_one():
    notices = notices_module()
    listed = {(s.kind, s.name) for s in notices._previous()}
    assert not {("python", name) for name in ("psycopg", "psycopg-binary", "chardet", "maturin")} & listed
    assert ("npm", "typescript5") in listed and ("runtime", "pyinstaller") in listed and ("runtime", "python") in listed
    lock = json.loads((REPO / "frontend" / "package-lock.json").read_text(encoding="utf-8"))["packages"]
    assert not any(("npm", path.split("node_modules/")[-1]) in listed for path, meta in lock.items()
                   if path.startswith("node_modules/") and meta.get("dev") and not path.endswith("typescript5"))


def test_every_text_section_carries_its_licence_text_or_says_why_not():
    for section in notices_module()._previous():
        assert section.files or section.note, f"{section.kind} {section.name} has neither licence text nor a note"


def test_the_engine_serves_the_notices_as_text(client):
    res = client.get("/api/notices")
    assert res.status_code == 200 and res.headers["content-type"].startswith("text/plain")
    for line in ("runtime: python ", "python: fastapi 0.141.1", "npm: @xterm/xterm 6.0.0", "crate: tauri ", "crate: regex ", "data: hunspell-en_US "):
        assert line in res.text


def test_a_build_without_the_notices_says_so(client, tmp_path, monkeypatch):
    from app import config

    monkeypatch.setattr(config, "notices_path", lambda: tmp_path / "none.txt")
    assert client.get("/api/notices").status_code == 404


def test_the_installers_and_the_frozen_engine_carry_the_notices():
    conf = json.loads((REPO / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    assert conf["bundle"]["resources"]["../THIRD-PARTY-NOTICES.txt"] == "THIRD-PARTY-NOTICES.txt"
    assert '--add-data "$root/THIRD-PARTY-NOTICES.txt${sep}."' in (SETUP / "freeze_backend").read_text(encoding="utf-8")
    assert '--add-data "%ROOT%\\THIRD-PARTY-NOTICES.txt;."' in (SETUP / "freeze_backend.bat").read_text(encoding="utf-8")


def test_every_crate_without_a_licence_file_carries_a_vendored_text_and_its_source():
    notices = notices_module()
    for section in notices._previous():
        if section.kind != "crate" or "carries no licence file" not in section.note:
            continue
        folder = REPO / "setup" / "licence_texts" / "crate" / f"{section.name}-{section.version}"
        assert section.files, f"crate {section.name} {section.version} has no licence text"
        assert (folder / "SOURCE.txt").is_file(), f"crate {section.name} {section.version} has no SOURCE.txt"
        assert f"setup/licence_texts/crate/{section.name}-{section.version}/SOURCE.txt" in section.note
        assert "https://" in section.note


def test_a_vendored_text_names_upstream_files_or_the_spdx_text(tmp_path):
    notices = notices_module()
    upstream = tmp_path / "crate" / "demo-1.0.0"
    upstream.mkdir(parents=True)
    (upstream / "LICENSE").write_text("MIT text\n", encoding="utf-8")
    (upstream / "SOURCE.txt").write_text("Upstream licence files\nFiles:\n  LICENSE: https://example.invalid/blob/abc/LICENSE\n",
                                         encoding="utf-8")
    files, note = notices.notices_crates.vendored(("demo", "1.0.0"), str(tmp_path))
    assert files == [("LICENSE", "MIT text\n")]
    assert "upstream files LICENSE: https://example.invalid/blob/abc/LICENSE" in note
    (upstream / "SOURCE.txt").write_text("reconstructed from SPDX MIT\nDeclared licence: MIT\nStandard text: x\n"
                                         "  LICENSE: https://example.invalid/MIT.txt\n", encoding="utf-8")
    assert "reconstructed from the SPDX standard MIT text" in notices.notices_crates.vendored(("demo", "1.0.0"), str(tmp_path))[1]
    assert notices.notices_crates.vendored(("other", "1.0.0"), str(tmp_path)) is None
