import base64
import os
import sys
from pathlib import Path

SERVICE = "formcel"
KEY_VAR = "FORMCEL_SECRETS_KEY"
KEY_FILE = "secrets.key"
SEALED = "enc:v1:"
UNREADABLE = "A saved key could not be decrypted: the key that sealed it is gone or was changed. Enter the key again."
NO_KEY = "FormCel for Android has no secrets key from the Android Keystore, so it cannot keep keys."


class Unreadable(ValueError):
    pass


def key_folder() -> Path:
    home = Path.home()
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "ai.nodemode.formcel"
    if os.name == "nt":
        return Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming") / "FormCel"
    return Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "formcel"


def _key() -> bytes:
    from .. import config

    given = os.environ.get(KEY_VAR, "")
    if len(given) == 64:
        return bytes.fromhex(given)
    if config.ANDROID:
        raise Unreadable(NO_KEY)
    path = key_folder() / KEY_FILE
    try:
        held = path.read_bytes()
        if len(held) == 32:
            return held
    except OSError:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    made = os.urandom(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(made)
    return made


def seal(value: str) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    nonce = os.urandom(12)
    return SEALED + base64.b64encode(nonce + AESGCM(_key()).encrypt(nonce, value.encode("utf-8"), SERVICE.encode())).decode()


def unseal(stored: str | None) -> str | None:
    if not stored or not stored.startswith(SEALED):
        return stored
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    try:
        raw = base64.b64decode(stored[len(SEALED):])
        return AESGCM(_key()).decrypt(raw[:12], raw[12:], SERVICE.encode()).decode("utf-8")
    except Unreadable:
        raise
    except (InvalidTag, ValueError):
        raise Unreadable(UNREADABLE) from None


def _from_file(file_read, file_write) -> str | None:
    stored = file_read()
    if stored and not stored.startswith(SEALED) and file_write is not None:
        file_write(seal(stored))
    return unseal(stored)


def _store():
    try:
        import keyring
        from keyring.backends import fail, null

        kr = keyring.get_keyring()
    except Exception:
        return None
    if isinstance(kr, (fail.Keyring, null.Keyring)) or getattr(kr, "priority", 1) <= 0:
        return None
    return kr


def where() -> dict:
    kr = _store()
    return {"store": "system" if kr else "file", "backend": type(kr).__name__ if kr else "encrypted file readable only by you"}


def get(name: str, file_read, file_clear, file_write=None) -> str | None:
    kr = _store()
    if not kr:
        return _from_file(file_read, file_write)
    try:
        value = kr.get_password(SERVICE, name)
    except Exception:
        value = None
    if value:
        return value
    legacy = _from_file(file_read, file_write)
    if legacy:
        try:
            kr.set_password(SERVICE, name, legacy)
            if kr.get_password(SERVICE, name) == legacy:
                file_clear()
        except Exception:
            pass
    return legacy


def put(name: str, value: str, file_write, file_clear) -> str:
    kr = _store()
    if kr:
        try:
            kr.set_password(SERVICE, name, value)
            if kr.get_password(SERVICE, name) == value:
                file_clear()
                return "system"
        except Exception:
            pass
    file_write(seal(value))
    return "file"


def delete(name: str, file_clear) -> None:
    kr = _store()
    if kr:
        try:
            kr.delete_password(SERVICE, name)
        except Exception:
            pass
    file_clear()
