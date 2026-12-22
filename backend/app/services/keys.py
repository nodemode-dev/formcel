"""FormCel's keys and tokens through the family's shared store (app/form_secrets.py, CONTRACTS.md C5).

start() runs once when the engine starts, before any key is read: it configures the store and seals
every key an older FormCel kept in plain text in settings.json, removing the plain copy only after
the sealed one reads back. A key that cannot be moved stays where it was and is reported on read,
never treated as absent.
"""

from .. import config, form_secrets, key_index

APP_ID = "formcel"
API = "api"
OLD_AI = "ai"
PROVIDER_GROUP = "provider_keys"
UNREADABLE_OLD = "This key was saved by a FormCel 0.51 test build in a form this version does not read. It was kept as it is; enter the key again to replace it."
SecretsError = form_secrets.SecretsError
_failed: dict[str, tuple[str, str | None, str]] = {}


def _legacy_places() -> list[tuple[str, str | None, str]]:
    from . import aiclient

    held = aiclient.load_settings().get(PROVIDER_GROUP)
    places = [(API, None, "api_token"), (OLD_AI, OLD_AI, "key")]
    return places + [(field, PROVIDER_GROUP, field) for field in (held if isinstance(held, dict) else {}) if isinstance(field, str)]


def migrate() -> None:
    from . import aiclient

    _failed.clear()
    for name, group, field in _legacy_places():
        read, _, clear = aiclient._file_secret(group, field)
        old = read()
        if not isinstance(old, str) or not old:
            continue
        if old.startswith("enc:v1:"):
            _failed[name] = (UNREADABLE_OLD, group, field)
            continue
        try:
            form_secrets.migrate_plain(name, old)
            key_index.get(name)
        except SecretsError as e:
            _failed[name] = (str(e), group, field)
            continue
        clear()


def start(android_key=None) -> None:
    form_secrets.configure(APP_ID, config.DATA_DIR, android_key=android_key)
    migrate()


def get(name: str) -> str:
    value = key_index.get(name)
    if value is None and name in _failed:
        raise SecretsError(_failed[name][0])
    return value or ""


def summary(name: str) -> tuple[bool, str, str]:
    """(saved, last four, what is wrong) for a settings screen. Never opens the system password store."""
    held, last4 = key_index.summary(name)
    return held, last4, "" if held or name not in _failed else _failed[name][0]


def put(name: str, value: str) -> None:
    """Store a value, or delete it when empty. An old copy that could not be moved is removed
    only here, when the user replaces or clears that same key."""
    if value:
        key_index.put(name, value)
    else:
        key_index.delete(name)
    old = _failed.pop(name, None)
    if old:
        from . import aiclient

        aiclient._file_secret(old[1], old[2])[2]()


def where() -> dict:
    if key_index.store() == "system":
        return {"store": "system", "backend": "system password store"}
    return form_secrets.where()
