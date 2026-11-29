from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

from .. import config

router = APIRouter(prefix="/api")
NOTICES_CAP = 16 * 1024 * 1024


@router.get("/notices", response_class=PlainTextResponse)
def notices() -> str:
    try:
        with open(config.notices_path(), "r", encoding="utf-8") as handle:
            text = handle.read(NOTICES_CAP + 1)
    except OSError:
        raise HTTPException(404, detail="The third-party notices are not in this build") from None
    if len(text) > NOTICES_CAP:
        raise HTTPException(500, detail="The third-party notices file is larger than expected")
    return text
