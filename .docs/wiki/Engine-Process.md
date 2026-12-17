# Engine Process

The engine process is the FastAPI app in `backend/`. It owns everything the window cannot do alone: the workbook store on disk, reading and writing Excel, OpenDocument, CSV and PDF files, the REST API, MCP, terminal sessions, scripts, queries, web data, sharing on the local network and the keys. It imports the Rust engine as the Python module `formcel_engine` ([[Calculation-Engine]]). It binds to 127.0.0.1 only.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/main.py` | The FastAPI app: routers, the guard middleware, the static window in a packaged build |
| `backend/app/config.py` | Ports (`FORMCEL_PORT`, `FORMCEL_LAN_PORT`, `FORMCEL_WEB_PORT`), the data folder (`FORMCEL_DATA_DIR`), its subfolders, the Android switch |
| `backend/app/local_guard.py` | Refuses cross-site requests |
| `backend/app/window_key.py` | The window key every `/api/` route needs, with a short open list |
| `backend/app/agent_key.py` | The per-run agent key for `/mcp`, written to `mcp-agent.key` in the data folder |
| `backend/app/form_secrets.py` | The family's shared secrets store: system password store, or AES-GCM in the data folder |
| `backend/app/routers/workbooks.py` | Workbooks: list, open, save, import, export |
| `backend/app/routers/live.py`, `backend/app/services/bridge.py` | `/api/live`, the channel the engine uses to ask the window to run a command or show a question |
| `backend/app/routers/commands.py` | `PUT /api/commands`, the window's command catalogue mirror |
| `backend/app/routers/mcp.py` | `/mcp`, the MCP server ([[Agents-and-MCP]]) |
| `backend/app/routers/automation.py`, `backend/app/routers/restapi.py` | The REST API under `/api/v1`, with OpenAPI docs at `/api/docs` |
| `backend/app/routers/terminal.py`, `backend/app/services/terminal.py` | Terminal sessions for the dock |
| `backend/app/routers/claude_code.py`, `backend/app/services/claude_code.py` | In-app Claude Code tabs and Chat |
| `backend/app/services/agent_programs.py`, `backend/app/services/agent_lookup.py` | Finding and installing Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama |
| `backend/app/services/providers.py`, `backend/app/services/aiclient.py` | Model providers for the Assistant and `=AI()` |
| `backend/app/services/store.py` | The `.fcel` workbook store, templates, trash, version history |
| `backend/app/services/xlsx/`, `backend/app/services/ods/`, `backend/app/services/xls.py`, `backend/app/services/csvio.py`, `backend/app/services/pdf.py` | File formats ([[File-Formats]]) |
| `backend/app/services/pquery.py`, `backend/app/services/webdata.py`, `backend/app/services/scheduler.py` | Saved queries, web functions, scheduled refresh |
| `backend/app/services/pysand.py`, `backend/app/services/pyrun_child.py`, `backend/app/services/gasrun.py`, `backend/app/services/vbarun.py`, `backend/app/services/jsfn.py` | Script runners ([[Scripts-and-Macros]]) |
| `backend/app/services/sharing.py`, `backend/app/routers/share.py`, `backend/app/routers/collab.py` | Share links, publish, presence and chat on the local network |
| `backend/app/services/ocr.py` | OCR of tables from pictures and PDFs (Tesseract) |
| `backend/engine_main.py` | Entry of the frozen engine the desktop app runs |
| `backend/formcel_android.py` | Entry of the engine inside the Android app |
| `backend/oc_install`, `backend/boot_backend` | Venv install and development boot (`backend/oc_install.bat` and `backend/boot_backend.bat` on Windows) |
| `backend/requirements.txt` and the `requirements_*.txt` files | Dependencies per target: development, desktop, macOS, Android, tests |
| `backend/tests/` | The pytest suite CI runs |
| `backend/HASHOUT_LOG.md` | The reasons behind the engine process code |

## How it works

At start the engine makes the data folder (`Workbooks`, `Templates`, `Media`, `Exports`, `Trash`) and takes a lock on it, so a second FormCel on the same folder stops and says so (v0.46.0). It keeps a log, formcel-engine.log in the Logs folder of the data folder. In a packaged build it serves the built window itself; in development the Vite server on 5199 serves it.

Every request passes the guard first. Requests from another site are refused. `/api/` routes need the window key, which the desktop and Android shells inject into their own page and the browser window gets from the claim code `./formcel` prints. The REST API under `/api/v1` is closed to other programs until a REST API token is set in Preferences, Assistant and Services; from then on a call that sends the token as `Authorization: Bearer` is let through (`caller` in `window_key.py`, `guard` in `backend/app/routers/automation.py`). The README still says reads are answered without a token; the code refuses them. `/mcp` needs the agent key or, for the dock's own tabs, the in-app token (`x-formcel-inapp`).

## The contract

1. Only the FormCel window changes things through the engine. A new route that changes data requires the window key, and it is not added to the open list.
2. Commands take no file or folder paths from agents; `/mcp` refuses values that look like paths.
3. Workbook files are written whole: write to a temporary file, then replace (`store.py` writes `.fcel.tmp` first).
4. A new secret goes through `form_secrets.py`, never into a workbook, a config file or an environment variable.
5. Anything that reads files or the web on a workbook's behalf asks first and remembers the answer per workbook; web functions reach public addresses only.
6. Every new Python dependency is pinned in the right `requirements_*.txt`, and `python setup/notices.py --check` must pass in CI.

## Gotchas

- The desktop shell starts the engine with `FORMCEL_PORT=0`, so the port changes each start. Anything that assumes 8199 works only in development.
- `backend/tests/conftest.py` lists the version sites `test_f4_versions.py` checks; it does not cover the lockfiles, the README badges or the HASHOUT log lines.
- On Android the engine runs with `FORMCEL_PLATFORM=android` (`config.ANDROID`). Terminals, Python cells, macros, OCR, PostgreSQL and scheduled refresh while FormCel is closed need programs Android does not give an app, and say so where they are used.

## Related

[[Architecture]] · [[File-Formats]] · [[Agents-and-MCP]] · [[Scripts-and-Macros]]
