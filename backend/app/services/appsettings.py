from .. import config
from . import aiclient, keys

DEFAULTS = {"snapshot_gap": 300, "version_limit": 200, "external_content": True, "dock_tour_seen": False}
SWITCHES = ("external_content", "dock_tour_seen")
LIMITS = {"snapshot_gap": (30, 86400), "version_limit": (5, 1000)}


def values() -> dict:
    saved = aiclient.load_settings().get("app") or {}
    out = dict(DEFAULTS)
    for k, (lo, hi) in LIMITS.items():
        v = saved.get(k)
        if isinstance(v, int) and not isinstance(v, bool):
            out[k] = max(lo, min(hi, v))
    for k in SWITCHES:
        if isinstance(saved.get(k), bool):
            out[k] = saved[k]
    return out


def snapshot_gap() -> int:
    return values()["snapshot_gap"]


def version_limit() -> int:
    return values()["version_limit"]


def external_allowed() -> bool:
    return values()["external_content"]


def public() -> dict:
    return {**values(), "data_dir": str(config.DATA_DIR), "secrets": keys.where(), "limits": {k: list(v) for k, v in LIMITS.items()}}


def update(patch: dict) -> dict:
    with aiclient.SETTINGS:
        s = aiclient.load_settings()
        app = dict(s.get("app") or {})
        for k, (lo, hi) in LIMITS.items():
            if k in patch and patch[k] is not None:
                app[k] = max(lo, min(hi, int(patch[k])))
        for k in SWITCHES:
            if patch.get(k) is not None:
                app[k] = bool(patch[k])
        s["app"] = app
        aiclient.save_settings(s)
    return public()
