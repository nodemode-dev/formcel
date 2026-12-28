# Architecture

FormCel has one calculation engine and three places it runs. The Rust crate `engine/crates/formcel-core` holds every calculation rule. The window runs it as WebAssembly in a Web Worker, so the grid stays responsive while it recalculates. The engine process (FastAPI, `backend/`) runs the same crate as a Python module for file import and export, the REST API, queries and scripts. A rule written anywhere other than `formcel-core` is a bug (`CLAUDE.md`).

## The parts

| Part | Source | Responsibility |
| --- | --- | --- |
| Calculation engine | `engine/crates/formcel-core/` | Cells, formulas, the dependency graph, number formats, PivotTables, what-if, Solver, the Data Model ([[Calculation-Engine]]) |
| Window build | `engine/crates/formcel-wasm/`, `engine/build_wasm` | WebAssembly wrapper the window loads in `frontend/src/engine/worker.ts` |
| Python build | `engine/crates/formcel-py/` | The `formcel_engine` module the engine process imports |
| Engine process | `backend/app/` | Workbook store, file formats, REST API, MCP, terminal, scripts, sharing ([[Engine-Process]]) |
| Window | `frontend/src/` | Grid, ribbon, menu bar, dialogs, panels, the command catalogue ([[Window]]) |
| Terminal dock | `frontend/src/dock/` | The family's shared dock module, copied whole (2.4.2 was made in FormPDF and FormVis still has to take it); FormCel's side is `frontend/src/dock-adapter.ts` and `frontend/src/ui/dock-mount.ts` |
| Desktop shell | `src-tauri/` | Tauri 2 window, starts the frozen engine, titlebar, file associations ([[Desktop]]) |
| Android shell | `android/` | WebView, Chaquopy engine in process, save through ACTION_CREATE_DOCUMENT ([[Android]]) |
| Agent kit | `.claude/skills/`, `agents/manifest.json`, `setup/agents.py`, `setup/mcp_stdio.py`, `setup/catalogue.py` | Skills, MCP configs, the CLI ([[Agents-and-MCP]]) |
| Setup and build | `setup/`, `build_app`, `formcel_oc_install` | Install, freeze, build, notices |
| Demos | `demo/`, `demos/whatif/`, `demos/lab/` | Offline browser pages that replay the engine's recorded answers |

## Top-level folders

| Folder | What it holds |
| --- | --- |
| `agents/` | `manifest.json`, written by `./formcel agents sync`, never by hand |
| `android/` | Gradle project for the Android app, with its own `HASHOUT_LOG.md` |
| `assets/` | App icon and brand art |
| `backend/` | The engine process, its requirements files and tests |
| `demo/`, `demos/` | The offline demos |
| `docs/` | `docs/functions.json` (the function catalogue behind autocomplete) and README images |
| `engine/` | The Rust workspace |
| `frontend/` | The window, its Vite configs and the Playwright window tests |
| `scripts/` | Demo recording and demo workbook builders |
| `setup/` | Install, freeze, Android and notices scripts, and the agent kit scripts |
| `src-tauri/` | The desktop shell |

## How an edit flows

1. You type in a cell. The window sends the edit to the WebAssembly engine in its worker through `frontend/src/engine/index.ts` (the only door to the worker).
2. The engine recalculates the dependents through its kept dependency graph and returns the changed cells; the grid patches only those cells.
3. After the autosave delay (Preferences, Save, 0.4 seconds by default) the window sends the change to the engine process, which writes the workbook to `Workbooks/<id>.fcel` in the data folder through `backend/app/services/store.py`.
4. Exports (`.xlsx`, `.ods`, CSV, PDF, web page) are written by the engine process from the stored workbook at `/api/workbooks/<id>/export.<ext>` and handed to the window as a download (`download` in `frontend/src/app.ts`). In a browser and in the desktop app the web view puts the file in your downloads; the desktop shell has no download handler or save panel of its own. On Android, `frontend/src/ui/android.ts` hands the file to the shell, which asks where to save it through ACTION_CREATE_DOCUMENT.

## How a command flows

Every action in the window is a command in one catalogue (`frontend/src/ui/commands.ts`). The window mirrors the catalogue to the engine with `PUT /api/commands`. The ribbon, the menu bar, the shortcut keys and the Quick Access Toolbar run commands directly. An outside agent calls `run_command` on `/mcp`; the engine asks the window over `/api/live` (`backend/app/services/bridge.py`, `frontend/src/automation/bridge.ts`), the window shows the person the question, and on Allow once runs the command in the open workbook. `./formcel cli run` goes through the same `/mcp` path.

## Trust boundaries

- The engine listens on 127.0.0.1 only. `backend/app/local_guard.py` refuses cross-site requests.
- Every `/api/` route needs the window key, except a short open list (`backend/app/window_key.py`). The desktop and Android shells hand the key to their own page; the browser window gets it with the launcher's claim code.
- Outside agents reach `/mcp` only with the per-run agent key (`backend/app/agent_key.py`).
- Provider keys and the REST token live in the system password store, or encrypted in the data folder where there is none (`backend/app/form_secrets.py`).

## Related

[[Calculation-Engine]] · [[Engine-Process]] · [[Window]] · [[Desktop]] · [[Android]]
