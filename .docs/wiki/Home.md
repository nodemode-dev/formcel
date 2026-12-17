# FormCel

FormCel is the Form family's spreadsheet app: an open workbook editor with formulas, charts, PivotTables, tables, what-if tools, scripts and macros, in one window with no account. Every calculation rule lives in one Rust engine (`engine/crates/formcel-core`), compiled to WebAssembly for the window and to a Python module for the engine process. A FastAPI engine on 127.0.0.1 saves workbooks to a folder on your computer, reads and writes Excel, OpenDocument and CSV files, runs scripts and serves MCP to outside agents. The window is vanilla TypeScript and Vite, wrapped in a Tauri 2 desktop shell and, since v0.51.0, an Android shell.

**Current version:** v0.52.1 · **Stack:** Rust (engine, WebAssembly and Python builds, Tauri 2 shell), Python and FastAPI (engine process), TypeScript and Vite (window), Kotlin with Chaquopy (Android shell) · **Platforms:** macOS, Windows, Linux, web (browser from source), Android (in testing)

## Status at a glance

| Area | State |
| --- | --- |
| Calculation engine, formulas (438 functions), the `.fcel` workbook store | Stable, released |
| Opening and saving `.xlsx`, `.xlsm`, `.ods`, `.csv` | Stable; comments, pictures, charts and PivotTables do not survive every format, and FormCel says what it left out when it opens a file |
| Desktop apps for macOS, Windows and Linux | Released through formcompiler. Several recent releases say in the CHANGELOG that they were not run on Windows or macOS before release |
| File associations, settings kept across starts (v0.52.0) | Released; not checked here on every system |
| Own titlebar on Linux and Windows (v0.51.0) | Released; the CHANGELOG says it was checked on no Linux or Windows desktop and the menu bar on no Mac |
| Agents over MCP, the command line, the terminal dock | Stable, released |
| Python cells and handlers | Linux and macOS only; not on Windows and not on Android |
| Android (Android 14 or later, arm64) | **In testing.** The APK builds again since v0.52.1 in formcompiler's experimental Android job. It has not been run on a physical device by the maintainers; see [[Android]] |
| Automated tests | Backend pytest suite and a Playwright window smoke test in CI ([[Development-Workflow]]) |

## Where to go

| Page | What it covers |
| --- | --- |
| [[User-Manual]] | The user manual: every menu, ribbon tab and panel, for the person using FormCel |
| [[Getting-Started]] | Install, run from source, build the desktop app, download the app and the Android APK |
| [[Architecture]] | How the engine, the engine process, the window and the shells fit together |
| [[Calculation-Engine]] | The Rust workspace in `engine/` |
| [[Engine-Process]] | The FastAPI engine in `backend/`: routers, services, the guard and the keys |
| [[Window]] | The TypeScript window in `frontend/`: grid, ribbon, menus, commands |
| [[File-Formats]] | `.fcel`, `.xlsx`, `.ods`, `.xls`, CSV, PDF and how the store keeps workbooks |
| [[Scripts-and-Macros]] | Python cells and handlers, VBA, Apps Script, Office Scripts, JavaScript functions |
| [[Agents-and-MCP]] | MCP tools and transports, the terminal dock, the command line, connecting each client |
| [[Desktop]] | The Tauri shell in `src-tauri/` |
| [[Android]] | The Android shell, how the APK is built, what works and what does not |
| [[Development-Workflow]] | Conventions, the CI checks, branches and pull requests |
| [[Releasing]] | formcompiler, the version sites, the CHANGELOG, the merge flow |
| [[Troubleshooting]] | Known failure modes and their fixes |

The branch model is in `.docs/BRANCHING.md`.

## Editing this wiki

The source of truth is `.docs/wiki/` in this repository. Edit pages there on a `docs/*` branch and merge them through a pull request like any other change. The `wiki` workflow (`.github/workflows/wiki.yml`) publishes the folder to the GitHub wiki on every push to main that touches `.docs/wiki/`, and can be run by hand. Direct edits in the GitHub wiki UI are overwritten at the next publish, so keep changes in the repository. The GitHub wiki must have one page created by hand once before the first publish; until then the workflow stops and says so.

Changing a subsystem's contract means updating its page in the same pull request.

Formatting rules for every page: no emoji anywhere, no em dash (use an interpunct `·`, a comma, a colon or parentheses), versions written `v1.2.3` with dots, times in US Eastern.
