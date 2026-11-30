import glob
import json
import os
import subprocess
import tomllib
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

LICENCE_PREFIXES = ("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT", "UNLICENSE", "AUTHORS")
Crate = Tuple[str, str]


def locked_crates(workspace: str, roots: Sequence[str]) -> List[Crate]:
    with open(os.path.join(workspace, "Cargo.lock"), "rb") as handle:
        packages = tomllib.load(handle)["package"]
    versions: Dict[str, List[str]] = {}
    for package in packages:
        versions.setdefault(package["name"], []).append(package["version"])
    by_key = {(p["name"], p["version"]): p for p in packages}
    queue = [(p["name"], p["version"]) for p in packages if p["name"] in roots]
    seen = set(queue)
    while queue:
        key = queue.pop()
        for spec in by_key[key].get("dependencies", []):
            dep = _dependency(spec, versions)
            if dep not in seen:
                seen.add(dep)
                queue.append(dep)
    return sorted(crate for crate in seen if "source" in by_key[crate])


def _dependency(spec: str, versions: Dict[str, List[str]]) -> Crate:
    parts = spec.split(" ")
    if len(parts) >= 2:
        return parts[0], parts[1]
    return parts[0], versions[parts[0]][0]


def cargo_metadata(workspace: str, offline: bool) -> Dict[Crate, dict]:
    cargo = os.environ.get("CARGO", "cargo")
    command = [cargo, "metadata", "--format-version", "1", "--locked"] + (["--offline"] if offline else [])
    try:
        done = subprocess.run(command, cwd=workspace, capture_output=True, text=True, check=True, timeout=900)
        return {(p["name"], p["version"]): p for p in json.loads(done.stdout)["packages"]}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError):
        return {}


def _source_roots(extra: Iterable[str]) -> List[str]:
    home = os.environ.get("CARGO_HOME", os.path.join(os.path.expanduser("~"), ".cargo"))
    return [*glob.glob(os.path.join(home, "registry", "src", "*")), *extra]


def _registry_manifest(crate: Crate, extra: Iterable[str]) -> Optional[str]:
    for root in _source_roots(extra):
        path = os.path.join(root, f"{crate[0]}-{crate[1]}", "Cargo.toml")
        if os.path.isfile(path):
            return path
    return None


def _from_manifest(path: str) -> dict:
    with open(path, "rb") as handle:
        package = tomllib.load(handle).get("package", {})
    return {"license": package.get("license"), "license_file": package.get("license-file"),
            "repository": package.get("repository"), "manifest_path": path}


def describe(crate: Crate, metadata: Dict[Crate, dict], extra: Iterable[str] = ()) -> dict:
    meta = metadata.get(crate)
    if meta is None:
        manifest = _registry_manifest(crate, extra)
        meta = _from_manifest(manifest) if manifest else {}
    folder = os.path.dirname(meta["manifest_path"]) if meta.get("manifest_path") else None
    files = _licence_files(folder, meta.get("license_file")) if folder and os.path.isdir(folder) else []
    return {
        "licence": meta.get("license") or ("see licence file" if meta.get("license_file") else "unknown here"),
        "source": meta.get("repository") or f"https://crates.io/crates/{crate[0]}/{crate[1]}",
        "files": files,
        "state": "files" if files else ("no-files" if folder and os.path.isdir(folder) else "missing"),
    }


def _licence_files(folder: str, named: Optional[str]) -> List[Tuple[str, str]]:
    names = sorted(name for name in os.listdir(folder) if name.upper().startswith(LICENCE_PREFIXES)
                   and os.path.isfile(os.path.join(folder, name)))
    if named and named not in names and os.path.isfile(os.path.join(folder, named)):
        names.append(named)
    files = []
    for name in names:
        with open(os.path.join(folder, name), "r", encoding="utf-8", errors="replace") as handle:
            files.append((name, handle.read()))
    return files


def vendored(crate: Crate, root: str) -> Optional[Tuple[List[Tuple[str, str]], str]]:
    """Licence texts kept in the repo for a crate whose published package carries none.

    Each folder is root/crate/<name>-<version>/ with the upstream files (or a text
    reconstructed from the SPDX list) and a SOURCE.txt saying where they came from.
    """
    folder = os.path.join(root, "crate", f"{crate[0]}-{crate[1]}")
    source = os.path.join(folder, "SOURCE.txt")
    if not os.path.isfile(source):
        return None
    files = [entry for entry in _licence_files(folder, None) if entry[0] != "SOURCE.txt"]
    if not files:
        return None
    with open(source, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    return files, _vendored_note(lines, os.path.relpath(source, os.path.dirname(os.path.dirname(root))))


def _vendored_note(lines: List[str], source: str) -> str:
    links = "; ".join(line.strip() for line in lines if line.startswith("  ") and ": http" in line)
    if lines and lines[0].startswith("reconstructed"):
        declared = next((line.split(": ", 1)[1] for line in lines if line.startswith("Declared licence: ")), "its SPDX id")
        return (f"The published crate carries no licence file and none exists upstream; the text below is "
                f"reconstructed from the SPDX standard {declared} text ({links}), see {source}.")
    return f"The published crate carries no licence file; the texts below are the upstream files {links}, see {source}."
