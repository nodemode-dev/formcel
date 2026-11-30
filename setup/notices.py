import argparse
import hashlib
import importlib.metadata as md
import json
import os
import platform
import re
import sys
import sysconfig
from typing import Dict, List, Optional, Sequence, Set, Tuple

sys.dont_write_bytecode = True

import notices_crates  # noqa: E402
import notices_texts  # noqa: E402
from notices_texts import Section  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "THIRD-PARTY-NOTICES.txt")
LICENCE_TEXTS = os.path.join(REPO, "setup", "licence_texts")
REQUIREMENTS = ("backend/requirements.txt", "backend/requirements_macos.txt")
FREEZER = "backend/requirements_desktop.txt"
NOT_SHIPPED = frozenset({"psycopg", "psycopg-binary", "psycopg-c", "psycopg-pool", "chardet", "maturin"})
WINDOW_DEV = frozenset({"typescript5"})
WORKSPACES = (("src-tauri", ("formcel-desktop",)), ("engine", ("formcel-py", "formcel-wasm")))
TARGETS = (
    {"sys_platform": "darwin", "platform_system": "Darwin", "os_name": "posix", "python_version": "3.12"},
    {"sys_platform": "linux", "platform_system": "Linux", "os_name": "posix", "python_version": "3.12"},
    {"sys_platform": "win32", "platform_system": "Windows", "os_name": "nt", "python_version": "3.12"},
)
LICENCE_NAME = re.compile(r"^(licen[cs]e|copying|notice|authors|copyright)", re.IGNORECASE)
LICENCE_DIR = re.compile(r"(^|/)licen[cs]es?/", re.IGNORECASE)
CODE_SUFFIXES = (".py", ".pyc", ".pyi", ".so", ".dylib", ".pyd", ".dll")
CRATE_NOTES = {
    "no-files": "The published crate carries no licence file; its SPDX licence and repository are given above.",
    "missing": ("Its source was not available in the local cargo registry where this file was generated, so its "
                "licence files are not included; the SPDX licence and repository above are from crates.io."),
}
Roots = Dict[str, Tuple[Optional[str], Tuple[str, ...]]]


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def requirement_roots(files: Sequence[str] = REQUIREMENTS) -> Roots:
    roots: Roots = {}
    for rel in files:
        with open(os.path.join(REPO, rel), encoding="utf-8") as handle:
            for line in handle:
                match = re.match(r"\s*([A-Za-z0-9._-]+)\s*(\[([^\]]*)\])?\s*(==\s*([^\s;#]+))?", line.split("#", 1)[0])
                if match and norm(match.group(1)) not in NOT_SHIPPED:
                    extras = tuple(e.strip() for e in (match.group(3) or "").split(",") if e.strip())
                    roots[norm(match.group(1))] = (match.group(5), extras)
    return roots


def _wanted(requirement: str, extras: Tuple[str, ...]) -> Optional[str]:
    spec, _, marker = requirement.partition(";")
    if marker.strip():
        try:
            from packaging.markers import Marker

            parsed = Marker(marker.strip())
            envs = [{**target, "extra": extra} for target in TARGETS for extra in (extras or ("",))]
            if not any(parsed.evaluate(env) for env in envs):
                return None
        except ImportError:
            if "extra" in marker:
                return None
        except ValueError:
            return None
    match = re.match(r"\s*([A-Za-z0-9._-]+)", spec)
    name = norm(match.group(1)) if match else None
    return None if name in NOT_SHIPPED else name


def _distribution(name: str, also: Sequence[str]) -> Optional[md.Distribution]:
    try:
        return md.distribution(name)
    except md.PackageNotFoundError:
        found = [d for d in md.distributions(path=list(also)) if norm(d.metadata["Name"] or "") == name] if also else []
        return found[0] if found else None


def python_closure(roots: Roots, also: Sequence[str] = (), missing: Optional[Set[str]] = None) -> Dict[str, md.Distribution]:
    found: Dict[str, md.Distribution] = {}
    queue: List[Tuple[str, Tuple[str, ...]]] = [(name, extras) for name, (_pin, extras) in roots.items()]
    while queue:
        name, extras = queue.pop()
        if name in found:
            continue
        dist = _distribution(name, also)
        if dist is None:
            if missing is not None and name not in roots:
                missing.add(name)
            continue
        found[name] = dist
        deps = (_wanted(req, extras) for req in dist.requires or [])
        queue.extend((dep, ()) for dep in deps if dep and dep not in found)
    return found


def _python_files(dist: md.Distribution) -> List[Tuple[str, str]]:
    picked, seen = [], set()
    for path in sorted(dist.files or [], key=str):
        text = str(path).replace("\\", "/")
        base = text.rsplit("/", 1)[-1]
        if text.endswith(CODE_SUFFIXES) or not (LICENCE_NAME.match(base) or LICENCE_DIR.search(text)):
            continue
        try:
            body = dist.locate_file(path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        digest = hashlib.sha256(body.encode()).hexdigest()
        if digest not in seen:
            seen.add(digest)
            picked.append((text, body))
    return picked


def _python_licence(dist: md.Distribution) -> str:
    meta = dist.metadata
    for value in (meta.get("License-Expression"), meta.get("License")):
        if value and len(value) < 120 and "\n" not in value.strip():
            return value.strip()
    classifiers = [c.rsplit("::", 1)[-1].strip() for c in meta.get_all("Classifier") or [] if c.startswith("License ::")]
    return ", ".join(classifiers) or "see the licence text"


def _python_source(dist: md.Distribution) -> str:
    meta = dist.metadata
    urls = [u.split(",", 1)[-1].strip() for u in meta.get_all("Project-URL") or []]
    return meta.get("Home-page") or (urls[0] if urls else f"https://pypi.org/project/{meta['Name']}/")


def python_section(kind: str, name: str, dist: md.Distribution, note: str = "") -> Section:
    files = _python_files(dist)
    note = note or ("" if files else "The distribution carries no licence file; its licence is given above.")
    return Section(kind, name, dist.version, _python_licence(dist), _python_source(dist), files, note)


def runtime_sections(also: Sequence[str]) -> List[Section]:
    path = os.path.join(sysconfig.get_paths()["stdlib"], "LICENSE.txt")
    files = [("LICENSE.txt", open(path, encoding="utf-8").read())] if os.path.isfile(path) else []
    note = "" if files else "The interpreter's LICENSE.txt was not available where this file was generated."
    sections = [Section("runtime", "python", platform.python_version(), "PSF-2.0", "https://www.python.org/", files, note)]
    freezer = _distribution("pyinstaller", also)
    if freezer is not None:
        sections.append(python_section("runtime", "pyinstaller", freezer, (
            "The engine is frozen with PyInstaller, so its bootloader is inside the packaged engine. The bootloader is "
            "GPL-2.0-or-later with the PyInstaller exception, which allows distributing it with any program.")))
    return sections


def npm_shipped(lock_path: str) -> List[Tuple[str, dict]]:
    with open(lock_path, encoding="utf-8") as handle:
        packages = json.load(handle)["packages"]
    out = []
    for path, meta in packages.items():
        name = path.split("node_modules/")[-1]
        dev = meta.get("dev") or meta.get("devOptional")
        if path.startswith("node_modules/") and (not dev or name in WINDOW_DEV):
            out.append((name, meta))
    return sorted(out, key=lambda item: item[0])


def npm_sections() -> List[Section]:
    sections = []
    for name, meta in npm_shipped(os.path.join(REPO, "frontend", "package-lock.json")):
        folder = os.path.join(REPO, "frontend", "node_modules", name)
        files = []
        if os.path.isdir(folder):
            for base in sorted(os.listdir(folder)):
                if LICENCE_NAME.match(base) and os.path.isfile(os.path.join(folder, base)):
                    files.append((base, open(os.path.join(folder, base), encoding="utf-8", errors="replace").read()))
        note = "" if files else "Its licence file was not available where this file was generated (run npm ci first)."
        sections.append(Section("npm", name, meta["version"], meta.get("license", "unknown here"),
                                meta.get("resolved", f"https://www.npmjs.com/package/{name}"), files, note))
    return sections


def shipped_crates() -> List[notices_crates.Crate]:
    found: Set[notices_crates.Crate] = set()
    for folder, roots in WORKSPACES:
        found |= set(notices_crates.locked_crates(os.path.join(REPO, folder), roots))
    return sorted(found)


def crate_sections(offline: bool, crate_src: Sequence[str]) -> List[Section]:
    metadata: Dict[notices_crates.Crate, dict] = {}
    for folder, _roots in WORKSPACES:
        metadata.update(notices_crates.cargo_metadata(os.path.join(REPO, folder), offline))
    before = {(s.name, s.version): s for s in _previous() if s.kind == "crate" and s.files}
    sections = []
    for crate in shipped_crates():
        info = notices_crates.describe(crate, metadata, crate_src)
        if info["state"] == "missing" and crate in before:
            print(f"kept from the previous file (not in the cargo registry here): {crate[0]} {crate[1]}", file=sys.stderr)
            sections.append(before[crate])
            continue
        kept = notices_crates.vendored(crate, LICENCE_TEXTS) if info["state"] == "no-files" else None
        files, note = kept or (info["files"], CRATE_NOTES.get(info["state"], ""))
        sections.append(Section("crate", crate[0], crate[1], info["licence"], info["source"], files, note))
    return sections


def _previous() -> List[Section]:
    if not os.path.isfile(OUT):
        return []
    with open(OUT, encoding="utf-8") as handle:
        return notices_texts.parse(handle.read())


def generate(offline: bool, also: Sequence[str], crate_src: Sequence[str]) -> List[Section]:
    missing: Set[str] = set()
    closure = python_closure(requirement_roots(), also, missing)
    for name in sorted(missing):
        print(f"required on some platform but not installed here: {name}", file=sys.stderr)
    current = [python_section("python", name, dist) for name, dist in sorted(closure.items())]
    kept = [s for s in _previous() if s.kind == "python" and s.name not in closure]
    for section in kept:
        print(f"kept from the previous file (not installed here): {section.name} {section.version}", file=sys.stderr)
    runtime = runtime_sections(also)
    kept_runtime = [s for s in _previous() if s.kind == "runtime" and s.name not in {r.name for r in runtime}]
    return [*runtime, *kept_runtime, *current, *kept, *npm_sections(), *crate_sections(offline, crate_src),
            *notices_texts.data_sections(REPO)]


def check() -> List[str]:
    if not os.path.isfile(OUT):
        return [f"{os.path.relpath(OUT, REPO)} is missing"]
    listed = {(s.kind, s.name, s.version) for s in _previous()}
    python = {name: version for kind, name, version in listed if kind == "python"}
    runtime = {name: version for kind, name, version in listed if kind == "runtime"}
    problems: List[str] = []
    roots = requirement_roots()
    for name, (pin, _extras) in roots.items():
        if pin and python.get(name) != pin:
            problems.append(f"python {name} {pin} is pinned but the notices list {python.get(name)}")
    for name, dist in python_closure(roots).items():
        if name not in python:
            problems.append(f"python {name} {dist.version} ships but has no notice")
    freezer = requirement_roots((FREEZER,)).get("pyinstaller", (None, ()))[0]
    if freezer and runtime.get("pyinstaller") != freezer:
        problems.append(f"runtime pyinstaller {freezer} freezes the engine but the notices list {runtime.get('pyinstaller')}")
    if "python" not in runtime:
        problems.append("the Python runtime has no notice")
    lock = os.path.join(REPO, "frontend", "package-lock.json")
    problems += _compare("npm", {(n, m["version"]) for n, m in npm_shipped(lock)}, listed)
    problems += _compare("crate", set(shipped_crates()), listed)
    problems += _compare("data", {(s.name, s.version) for s in notices_texts.data_sections(REPO)}, listed)
    return problems


def _compare(kind: str, expected: Set[Tuple[str, str]], listed: Set[Tuple[str, str, str]]) -> List[str]:
    have = {(name, version) for k, name, version in listed if k == kind}
    return ([f"{kind} {n} {v} ships but has no notice" for n, v in sorted(expected - have)]
            + [f"{kind} {n} {v} has a notice but no longer ships" for n, v in sorted(have - expected)])


def main() -> int:
    parser = argparse.ArgumentParser(description="Write or check THIRD-PARTY-NOTICES.txt")
    parser.add_argument("--check", action="store_true", help="fail when the file does not cover what ships")
    parser.add_argument("--offline", action="store_true", help="pass --offline to cargo metadata")
    parser.add_argument("--also", action="append", default=[], help="a folder of extra installed distributions, "
                        "for packages another platform installs (pip install --target DIR --platform ...)")
    parser.add_argument("--crate-src", action="append", default=[], help="a folder of unpacked crates (name-version/) "
                        "to read when the cargo registry cache lacks one")
    args = parser.parse_args()
    if args.check:
        problems = check()
        print("\n".join(problems) or "third-party notices cover everything that ships")
        return 1 if problems else 0
    text = notices_texts.render(generate(args.offline, args.also, args.crate_src))
    with open(OUT, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"wrote {os.path.relpath(OUT, REPO)} ({len(text) // 1024} KiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
