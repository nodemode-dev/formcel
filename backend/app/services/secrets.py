import base64
import os

SERVICE = "formcel"
KEY_VAR = "FORMCEL_SECRETS_KEY"
KEY_FILE = "secrets.key"
SEALED = "enc:v1:"


def _key() -> bytes:
    given = os.environ.get(KEY_VAR, "")
    if len(given) == 64:
        return bytes.fromhex(given)
    from .. import config

    path = config.DATA_DIR / KEY_FILE
    try:
        held = path.read_bytes()
        if len(held) == 32:
            return held
    except OSError:
        pass
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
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

    raw = base64.b64decode(stored[len(SEALED):])
    try:
        return AESGCM(_key()).decrypt(raw[:12], raw[12:], SERVICE.encode()).decode("utf-8")
    except (InvalidTag, ValueError):
        return None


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


def get(name: str, file_read, file_clear) -> str | None:
    kr = _store()
    if not kr:
        return unseal(file_read())
    try:
        value = kr.get_password(SERVICE, name)
    except Exception:
        value = None
    if value:
        return value
    legacy = unseal(file_read())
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
