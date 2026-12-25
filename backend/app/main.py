import mimetypes
import os
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from . import config
from .local_guard import LocalGuard
from . import agent_key, window_key
from .window_key import WindowKeyGuard
import asyncio

from .routers import android, automation, claude_code, collab, commands, fonts, live, mcp, notices, printpreview, quotes, review, share, spell, terminal, tplthumb, workbooks
from .services import agents as agent_tabs, claude_code as claude_service, keys, scheduler, terminal as terminal_service
from .services.store import store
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
    if not config.ANDROID:
        keys.start()
    agent_key.issue(config.DATA_DIR)
    window_key.restore(config.DATA_DIR)
    window_key.announce(os.environ.get("FORMCEL_WINDOW_URL") or f"http://127.0.0.1:{config.PORT}")
    task = asyncio.create_task(scheduler.loop())
    terminal_service.bind(asyncio.get_running_loop())
    yield
    task.cancel()
    claude_service.stop(quiet=True)
    terminal_service.close_all()
    agent_key.withdraw()


STRUCTURE = {
    "POST": r"(?:shift|sheets|sheets/[^/]+/(?:move|copy))",
    "PUT": r"(?:merges|tables|names|names/tool|filter|rules|validations|pivots|model|whatif|look|locale)",
    "DELETE": r"sheets/[^/]+",
    "PATCH": r"",
}
V1 = {
    "POST": r"(?:sheets|sheets/[^/]+/copy)",
    "PUT": r"sheets/[^/]+/(?:position|formats)",
    "DELETE": r"sheets/[^/]+",
    "PATCH": r"sheets/[^/]+",
}


class TellOtherWindows:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        v1 = scope["type"] == "http" and scope["path"].startswith("/api/v1/")
        tail = (V1 if v1 else STRUCTURE).get(scope.get("method", "")) if scope["type"] == "http" else None
        hit = None if tail is None else re.fullmatch(("/api/v1" if v1 else "/api") + r"/workbooks/([^/]+)" + (f"/{tail}" if tail else ""), scope["path"])
        if not hit:
            return await self.app(scope, receive, send)

        async def tell(message):
            if message["type"] == "http.response.start" and message["status"] < 300:
                origin = dict(scope["headers"]).get(b"x-formcel-client")
                store().hub.publish(hit[1], {"type": "reload"}, origin.decode("latin-1") if origin else None)
            await send(message)

        await self.app(scope, receive, tell)


app = FastAPI(title="FormCel engine", version=VERSION, lifespan=lifespan, docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)
app.add_middleware(TellOtherWindows)
app.add_middleware(WindowKeyGuard, tab_token=lambda headers: agent_tabs.is_inapp(headers.get(agent_tabs.INAPP_HEADER)))
app.add_middleware(LocalGuard, origins=config.window_origins())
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
app.include_router(android.router)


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
async def claim_window_key(request: Request) -> dict:
    if window_key.stdout_mode():
        raise HTTPException(404, "Not Found")
    if not window_key.STATE["claimed"] and not window_key.claim_printable():
        raise HTTPException(404, window_key.CLAIM_CLOSED)
    try:
        body = await request.json()
    except ValueError:
        body = {}
    code = body.get("code") if isinstance(body, dict) else None
    key = window_key.claim(code)
    if key is None:
        if window_key.STATE["claimed"] and window_key.code_matches(code):
            raise HTTPException(409, "Another window already holds this engine's window key; use that window, or restart FormCel")
        raise HTTPException(403, window_key.CLAIM_CLOSED)
    return {"key": key}


@app.post("/api/window/ticket")
async def window_ticket(request: Request) -> dict:
    window_key.require(request)
    try:
        body = await request.json()
    except ValueError:
        body = {}
    path = body.get("path") if isinstance(body, dict) else None
    query = body.get("query") if isinstance(body, dict) and isinstance(body.get("query"), str) else ""
    signed = window_key.sign(path, query=query) if isinstance(path, str) else None
    if signed is None:
        raise HTTPException(422, "Tickets are for the window's downloads, previews and event streams only.")
    return {"param": window_key.TICKET_PARAM, "ticket": signed, "expiresIn": window_key.TICKET_LIFE}


@app.post("/api/window/check")
def check_window_key() -> dict:
    return {"ok": True}


@app.get("/api/window/state")
def window_state() -> dict:
    return {"secondClaim": window_key.STATE["secondClaim"], "packaged": window_key.stdout_mode()}


if config.WINDOW_DIR is not None and config.WINDOW_DIR.is_dir():
    from fastapi.staticfiles import StaticFiles

    app.mount("/", StaticFiles(directory=config.WINDOW_DIR, html=True), name="window")
