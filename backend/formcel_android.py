import logging
import os
import socket
import threading
import time
from pathlib import Path

START_LIMIT = 90.0
_HELD: dict = {}


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _environment(home: str, dist: str, notices: str, port: int) -> Path:
    data = Path(home) / "FormCel"
    os.environ["HOME"] = home
    os.environ["FORMCEL_DATA_DIR"] = str(data)
    os.environ["FORMCEL_PORT"] = str(port)
    os.environ["FORMCEL_HOST"] = "127.0.0.1"
    os.environ["FORMCEL_PLATFORM"] = "android"
    os.environ["FORMCEL_WINDOW_KEY_STDOUT"] = "1"
    if dist and os.path.isfile(os.path.join(dist, "index.html")):
        os.environ["FORMCEL_WINDOW_DIR"] = dist
    if notices and os.path.isfile(notices):
        os.environ["FORMCEL_NOTICES"] = notices
    return data


def start(home: str, secret_key=None) -> str:
    """secret_key: the data key FormSecretKey.load unwrapped with the Android Keystore. It stays in
    this process; it is never put in os.environ or handed to another program."""
    if _HELD.get("address"):
        return _HELD["address"]
    if secret_key is None:
        raise RuntimeError("the app gave the engine no data key from the Android Keystore, so saved keys cannot be opened")
    here = Path(__file__).resolve().parent
    port = _free_port()
    data = _environment(home, str(here / "formcel_dist"), str(here / "THIRD-PARTY-NOTICES.txt"), port)

    import uvicorn

    from app import config, runtime
    from app.services import keys

    try:
        runtime.start_logging(config.DATA_DIR)
    except OSError:
        pass
    config.ensure_data_dir()
    keys.start(android_key=bytes(secret_key))
    log = logging.getLogger("formcel")
    from app import window_key
    from app.main import app

    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, loop="asyncio", http="h11", ws="wsproto",
                                           lifespan="on", log_level="info", access_log=False))
    failure: list[BaseException] = []

    def serve() -> None:
        try:
            server.run()
        except BaseException as err:
            failure.append(err)
            log.exception("the engine stopped on an error")

    thread = threading.Thread(target=serve, name="formcel-engine", daemon=True)
    thread.start()
    deadline = time.monotonic() + START_LIMIT
    while not server.started:
        if failure or not thread.is_alive():
            raise RuntimeError(f"the engine stopped before it served: {failure[0] if failure else 'no reason given'}")
        if time.monotonic() > deadline:
            raise RuntimeError(f"the engine did not start within {int(START_LIMIT)} seconds")
        time.sleep(0.05)
    log.info("android engine serving on 127.0.0.1:%s with data in %s", port, data)
    _HELD.update(server=server, thread=thread, address=f"http://127.0.0.1:{port}\n{window_key.KEY}")
    return _HELD["address"]


def stop() -> None:
    server = _HELD.get("server")
    if server is not None:
        server.should_exit = True


def wait() -> None:
    thread = _HELD.get("thread")
    if thread is not None:
        thread.join()
    _HELD.pop("address", None)
