import re
import uuid

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from .. import config

router = APIRouter(prefix="/api/android")
UNSAFE = re.compile(r"[^A-Za-z0-9 ._()-]")
OUT_MAX = 512 * 1024 * 1024


def _only_android() -> None:
    if not config.ANDROID:
        raise HTTPException(404, "Not Found")


def _plain(name: str) -> str:
    clean = UNSAFE.sub("_", name).strip(". ")[:120]
    if not clean:
        raise HTTPException(422, "That file name cannot be used.")
    return clean


@router.get("/inbox/{name}")
def inbox(name: str) -> Response:
    _only_android()
    path = config.DATA_DIR / "Inbox" / _plain(name)
    try:
        data = path.read_bytes()
    except OSError:
        raise HTTPException(404, "That file is no longer in FormCel's inbox.")
    path.unlink(missing_ok=True)
    return Response(data, media_type="application/octet-stream")


@router.post("/outbox")
async def outbox(request: Request, name: str) -> dict:
    _only_android()
    data = await request.body()
    if len(data) > OUT_MAX:
        raise HTTPException(413, "That file is too large to save from here.")
    folder = config.DATA_DIR / "Exports" / "Android" / uuid.uuid4().hex[:12]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / _plain(name)
    path.write_bytes(data)
    return {"path": str(path), "name": path.name}
