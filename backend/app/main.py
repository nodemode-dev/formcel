import mimetypes
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from . import config
from .local_guard import LocalGuard
from . import window_key
from .window_key import WindowKeyGuard
import asyncio

from .routers import automation, claude_code, collab, commands, fonts, live, mcp, notices, printpreview, quotes, review, share, spell, terminal, tplthumb, workbooks
from .services import claude_code as claude_service, scheduler, terminal as terminal_service
from .version import VERSION

mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("text/css", ".css")

try:
    import formcel_engine
except ImportError:
    formcel_engine = None


@asynccontextmanager
async def lifespan(_: FastAPI):
    config.ensure_data_dir()
    task = asyncio.create_task(scheduler.loop())
    terminal_service.bind(asyncio.get_running_loop())
    yield
    task.cancel()
    claude_service.stop(quiet=True)
    terminal_service.close_all()


app = FastAPI(title="FormCel engine", version=VERSION, lifespan=lifespan, docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)
app.add_middleware(LocalGuard, origins=config.window_origins())
app.add_middleware(WindowKeyGuard)
app.include_router(tplthumb.router)
app.include_router(workbooks.router)
app.include_router(printpreview.router)
app.include_router(commands.router)
app.include_router(live.router)
app.include_router(mcp.router)
app.include_router(terminal.router)
app.include_router(claude_code.router)
app.include_router(claude_code.window_router)
app.include_router(collab.router)
app.include_router(review.router)
app.include_router(share.router)
app.include_router(spell.router)
app.include_router(fonts.router)
app.include_router(automation.router)
app.include_router(automation.v1)
app.include_router(quotes.router)
app.include_router(notices.router)


@app.exception_handler(OverflowError)
async def out_of_range(_: Request, e: OverflowError) -> JSONResponse:
    return JSONResponse({"detail": f"A sheet, row or column number is out of range: {e}"}, status_code=422)


def engine_info() -> dict:
    if formcel_engine is None:
        return {"loaded": False, "version": None}
    probe = formcel_engine.Workbook()
    probe.set("XFD1048576", "1,234.5")
    return {
        "loaded": True,
        "version": formcel_engine.version(),
        "grid": [formcel_engine.MAX_ROWS, formcel_engine.MAX_COLS],
        "probe": probe.get("XFD1048576"),
    }


@app.get("/api/health")
def health() -> dict:
    eng = engine_info()
    return {"ok": eng["loaded"], "app": "formcel", "version": VERSION, "engine": eng, "data_dir": str(config.DATA_DIR)}


@app.get("/api/version")
def version() -> dict:
    return {"app": "formcel", "version": VERSION}


@app.post("/api/window/key")
def claim_window_key() -> dict:
    if window_key.stdout_mode():
        raise HTTPException(404, "Not Found")
    key = window_key.claim()
    if key is None:
        raise HTTPException(409, "Another window already holds this engine's window key; use that window, or restart FormCel")
    return {"key": key}


@app.post("/api/window/check")
def check_window_key() -> dict:
    return {"ok": True}


@app.get("/api/window/state")
def window_state() -> dict:
    return {"secondClaim": window_key.STATE["secondClaim"], "packaged": window_key.stdout_mode()}


if config.WINDOW_DIR is not None and config.WINDOW_DIR.is_dir():
    from fastapi.staticfiles import StaticFiles

    app.mount("/", StaticFiles(directory=config.WINDOW_DIR, html=True), name="window")
