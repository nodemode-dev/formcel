<p align="center">
  <img src="assets/app-icon/formcel-256.png" width="128" height="128" alt="FormCel icon: a dark tile with a glass sheet, a formula bar groove and a grid of orange cells">
</p>

<h1 align="center">FormCel</h1>

<p align="center">
  <b>Spreadsheets; an open workbook editor for the Form family.</b><br>
  Formulas, charts, PivotTables, tables and Excel and CSV files,<br>
  in one window with no account. Local-first, and yours.
</p>

<p align="center">
  <img alt="version 0.53.2" src="https://img.shields.io/badge/version-0.53.2-eef0f4?style=flat-square">
  <img alt="Rust and WebAssembly" src="https://img.shields.io/badge/engine-Rust%20%2B%20WebAssembly-b7410e?style=flat-square&logo=rust&logoColor=white">
  <img alt="TypeScript and Vite" src="https://img.shields.io/badge/TypeScript-Vite-3178c6?style=flat-square">
  <img alt="macOS, Windows, Linux" src="https://img.shields.io/badge/macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-native-2f7bf5?style=flat-square">
  <img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-3a3a3a?style=flat-square">
  <img alt="Status: Live - v0.53.2" src="https://img.shields.io/badge/status-Live%20--%20v0.53.2-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="https://formcel.formai.tools/"><b>Download FormCel on formai.tools</b></a> ·
  <a href="#run-it-from-source">Run it from source</a>
</p>

<br>

<p align="center">
  <img src="docs/images/formcel-hero.jpg" alt="FormCel's Templates view on the Sales and marketing tab: workbook cards with live charts for campaign ROI, a sales pipeline funnel, A/B test results, cohort retention, lead scoring and price elasticity" width="100%">
  <br>
  <sub>Templates: finished workbooks with real data, charts and formulas that update as you edit.</sub>
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#everything-in-the-box">In the box</a> ·
  <a href="#under-the-hood">Under the hood</a> ·
  <a href="#download">Download</a> ·
  <a href="#run-it-from-source">Run from source</a>
</p>

<br>

<table>
  <tr>
    <td width="25%" valign="top"><h3>Your files, kept</h3>Opens .xlsx, .xlsm, .xls, .ods, .csv and PDF tables, and saves .xlsx, .ods and .csv back out.</td>
    <td width="25%" valign="top"><h3>One calculation engine</h3>A Rust core with 438 functions, compiled to WebAssembly for the window and to a Python module for the engine process.</td>
    <td width="25%" valign="top"><h3>Charts and PivotTables</h3>Dozens of chart kinds, PivotTables, tables and what-if tools, saved into .xlsx as real objects.</td>
    <td width="25%" valign="top"><h3>Local-first</h3>No account and no upload. Workbooks save as you type to a folder on your computer, and nothing listens beyond it.</td>
  </tr>
</table>

<br>

## Features

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formcel-summary.png" alt="A Summary sheet with formula results and a pie chart of revenue by product line" width="100%">
      <br><sub>A summary sheet whose numbers and pie chart follow the data sheet.</sub>
      <h3>Formulas that stay live</h3>
      Lookups, arrays, LET and LAMBDA recalculate through a kept dependency graph. References survive inserts, deletes and renames.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formcel-insert.png" alt="The Insert tab of the ribbon: PivotTable, Table, Pictures, Shapes, Recommended Charts, Maps, Sparklines, Slicer, Comment and Symbol" width="100%">
      <br><sub>The Insert tab: tables, charts, sparklines, slicers, comments and more.</sub>
      <h3>A full ribbon</h3>
      Contextual tabs, a Quick Access Toolbar, key tips and a menu bar put every feature one click away.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formcel-templates.png" alt="The Templates gallery filtered to Data and charts, each card showing the template's own chart" width="100%">
      <br><sub>Templates: 76 finished workbooks, each card drawing its own chart.</sub>
      <h3>Start from a finished workbook</h3>
      Browse by category or search. Every template has real data, a formula dashboard and charts tied to it.
    </td>
    <td width="50%" valign="top">
      <h3>Formatting that travels</h3>
      Conditional formatting with data bars, colour scales and icon sets, cell styles, themes and number formats are written to .xlsx and read back.
    </td>
  </tr>
</table>

## Everything in the box

<table>
  <tr>
    <td width="33%" valign="top"><h4>438 functions</h4>Financial · statistical · database · engineering · lookup · array · text · date and time · regular expressions · QUERY · GROUPBY · LAMBDA helpers</td>
    <td width="33%" valign="top"><h4>Data and analysis</h4>Sort · filter · validation · tables · PivotTables · Data Model · what-if · Solver · Power Query · Python cells · scripts and macros</td>
    <td width="33%" valign="top"><h4>Formats</h4>Opens: .xlsx · .xlsm · .xls · .ods · .csv · .tsv · .txt · .html · .pdf · Saves: .xlsx · .xlsm · .ods · .csv · .tsv · PDF · Native: <code>.fcel</code></td>
  </tr>
</table>

## Forms, databases and Python handlers

- **SQLite as a data source:** a workbook reads a SQLite file with one SELECT, and saves to it with one INSERT, UPDATE or DELETE only after you allow that database for that workbook on this computer. A workbook you receive from someone else asks again.
- **Data forms:** browse, add, change and delete the records of a SQLite table one at a time (Developer, Controls, Data Form), with Text Field, Date Field and Data Grid controls on the sheet.
- **Python handlers:** write handlers on the Python tab and run them from a button or a form. A handler reads cells with `xl()`, the database with `db.query`, saves with `db.execute`, and puts values into cells with `put()`. Handlers use the same Python switch as Python cells.
- **Dashboard view:** show a sheet without the ribbon, formula bar, headings and gridlines while charts, slicers and controls stay live; Esc returns to the normal view, and the choice is kept per sheet.
- **Reports:** a button can hand a list report of the workbook's database to FormTxt, which writes a PDF.

## Under the hood

- **One engine:** every calculation rule lives in `engine/crates/formcel-core`; the WebAssembly and Python builds only translate calls.
- **Big sheets:** a chunked cell store for 1,048,576 rows by 16,384 columns, with the engine running in a Web Worker so the grid stays responsive.
- **REST API:** the engine process serves `/api/v1` on 127.0.0.1:8199, with OpenAPI docs at `/api/docs`; 28 chart kinds can be created through it. A script that changes a workbook through it sends the REST API token you create in Preferences, Assistant and Services: while no token is set only reads are answered, and once one is set every call sends it.
- **Local by design:** a guard on the engine refuses cross-site requests, and only the FormCel window can change things through the engine; outside agents go through `/mcp` and ask first.
- **Run only scripts you trust:** Python cells, Apps Script and JavaScript functions are restricted, not sealed off. Python cells and handlers run on Linux and macOS (not on Windows) in a separate process with a time limit, a file-size limit and, on Linux, a memory limit, without network on Linux (its own empty network namespace), with a check on what the code may import and which attributes it may name, modules that hand out their own functions but not other modules, and a hook that blocks file writes, reading and listing folders outside Python's own library, network sockets and starting programs (on macOS the hook is all that stands in the way of the network); Apps Script and JavaScript run in a separate Node process with its file, child-process and worker permissions off and no direct network. These limits stop mistakes and casual misuse, but they are not a security boundary: code written to get around them can. A workbook asks before its formulas read files on this computer or fetch web pages, web functions never reach this computer or private networks, and Apps Script triggers run only after you choose Enable Content for that workbook.
- **No icon libraries:** the window is vanilla TypeScript with inline `currentColor` SVG icons and token-driven dark and light themes: 26 of them, FORM-DARK and a green accent for a new install, and text on the accent that turns black or white so it stays readable. Interface size (Preferences, General, or View, Interface Size) scales the whole window from 50 to 200%.
- **Tested:** Python tests for the guard, formulas, the .xlsx round trip and script runners, and a window test under a slow network and processor.

## Built for agents

The window, the command line and the MCP server call the same command catalogue, so what you can click an agent can run. The terminal dock (Mod+J) opens shells, Claude Code tabs with FormCel's tools attached, a Chat tab, and Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama tabs when those programs are on this computer; the engine runs them and each program is your own install. A program that is missing gets an Install button in the dock (and Window, Install Agent Program), which runs its maker's installer in a dock tab with the command shown. The dock's Assistant tab shows which model provider FormCel's own assistant uses.

```sh
./formcel cli list sort             # the open window's commands, filtered by a word
./formcel cli run ribbon.collapse   # run one by id
./formcel run mcp                   # MCP server on stdio for Claude Code, Codex, Cursor, Antigravity, OpenCode and Grok Build; add --check to see that it answers
./formcel agents install            # register FormCel with Claude Code, Codex, Cursor, Antigravity and OpenCode for your account
```

### Model providers

The Assistant and `=AI()` use the model provider you choose under Options, Assistant and Services (or Provider settings in the Assistant pane): OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or any OpenAI-compatible or Anthropic-style provider of your own, with its model picked from the provider's own list. OpenCode's models are each sent to the endpoint they need. Keys stay in your system's password store, or encrypted in FormCel's data folder where there is none; never in a workbook. With no provider chosen the assistant works offline with fixed rules.

### Menus and the titlebar

On Linux and Windows FormCel draws its own titlebar: the menus, the workbook name, minimise, maximise and close, with resize edges on every side. On Linux, View, Use the Desktop's Titlebar switches to your desktop's titlebar with FormCel's menus in the row under it. On macOS the menus are in the menu bar at the top of the screen, never inside the window.

`.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json` are already wired in this repo. Each command an outside agent runs asks you in the window, with every argument shown (Deny or Allow once); `./formcel cli run` counts as one, so the window must be open. The stdio bridge and the CLI read the engine's per-run agent key from `mcp-agent.key` in FormCel's data folder; no key is written into a config file. Only the window can change that choice (Preferences, Trust Center, Outside agents). See [`AGENTS.md`](AGENTS.md).

## Demo

[`demo/index.html`](demo/index.html) is an offline demo that opens from `file://` or any static server and runs the real FormCel window with its calculation engine: A year of bike sales, an invented shop's 1,200 orders with a dashboard of formulas, a PivotTable, charts and sparklines that recalculate as you edit. See [`demo/README.md`](demo/README.md).

- [`demos/whatif/index.html`](demos/whatif/index.html): Loan and savings what-if, with named inputs, LAMBDA, a data table, scenarios and a schedule. See [`demos/whatif/README.md`](demos/whatif/README.md).
- [`demos/lab/index.html`](demos/lab/index.html): Lab measurements, a messy export cleaned, then statistics, a trendline and flagged outliers. See [`demos/lab/README.md`](demos/lab/README.md).

The pages replay the engine's recorded answers that open each workbook; saving and everything else that needs the engine process says so. The same three demos open inside the app from Home, from Help > Demos, or with the `demo-sales`, `demo-whatif` and `demo-lab` commands, each as a new workbook.

<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formcel/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formcel/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formcel/score.svg" alt="FormCel's current FormBench scores: Parity and Beyond" width="720">
    </picture>
  </a>
</p>

How FormCel compares with what it replaces and with its open rivals, check by check: [formai.tools/benchmarks/formcel](https://formai.tools/benchmarks/formcel/). The picture always shows the newest scores.
<!-- formbench:end -->

## Download

| Platform | Download | Release |
|---|---|---|
| macOS | [Download FormCel for macOS](https://formai.tools/get/formcel/macos) | [FormCel releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formcel-v&expanded=true) |
| Windows | [Download FormCel for Windows](https://formai.tools/get/formcel/windows) | [FormCel releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formcel-v&expanded=true) |
| Linux | [Download FormCel for Linux](https://formai.tools/get/formcel/linux) | [FormCel releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formcel-v&expanded=true) |

All FormCel builds are compiled and released from [FormCompiler](https://github.com/nodemode-dev/formcompiler); this repo holds the source.

### Android

FormCel for Android (Android 14 or newer, 64-bit Arm) runs the same window and engine on tablets, Samsung DeX, Chromebooks and phones: the desktop layout with a mouse on a wide screen, a touch-sized layout on tablets and a single column on phones, with the full menu row on each. Spreadsheets (`.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv`, `.tsv`) open from Files or any app's Share, and every save and export goes through Android's save sheet. The model providers work there too; Claude Code, Codex, OpenCode and Grok Build run inside Termux when it is set up, and the dock explains the two steps when it is not. The terminal, Python cells, macros and OCR stay on the desktop. `setup/build_android` builds `release-dist/formcel-<version>-android-arm64.apk`; see [`android/README.md`](android/README.md).

## Run it from source

Prefer it in your browser, or want to contribute? Run the web UI straight from this repo.

**Requires:** Python 3.12+, Node 20.19+ and Rust ([rustup.rs](https://rustup.rs)).

```sh
git clone git@github.com:nodemode-dev/formcel.git
cd formcel
./formcel_oc_install    # engine venv, Rust engine for Python, npm packages, Rust engine for the window
./formcel               # engine on 127.0.0.1:8199, web UI at http://localhost:5199
```

`./build_app` builds the desktop app instead (macOS and Linux; `./build_app --open` launches it). On Windows use `formcel_oc_install.bat`, `formcel.bat` and `build_app.bat`.

Ports are `FORMCEL_WEB_PORT` (5199) and `FORMCEL_PORT` (8199), bound to this computer only. `FORMCEL_DATA_DIR` moves the data folder (default `~/FormCel`).

> [!IMPORTANT]
> **Status:** released. FormCel is built and released for macOS, Windows and Linux. Comments, pictures, charts and PivotTables do not yet survive every file format, and FormCel says what it left out when it opens a file. See [`CHANGELOG.md`](CHANGELOG.md).

**Contributing:** branch from `main`, keep changes to source here, and leave packaging and releases to FormCompiler. See [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md).

## Repository

| Path | What it is |
|---|---|
| `engine/` | Rust workspace: `formcel-core` (the engine), `formcel-wasm` (window build), `formcel-py` (Python build) |
| `backend/` | FastAPI engine process: `app/main.py`, routers, services, tests |
| `frontend/` | Vanilla TypeScript and Vite window: `src/engine`, `src/ui`, `src/styles` |
| `src-tauri/` | Tauri 2 desktop shell |
| `docs/` | `functions.json` (every function and its arguments) and README images |

Docs: [`CHANGELOG.md`](CHANGELOG.md) · Agents: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md)

<br>

---

## Maintainers

| Maintainer | Role |
|---|---|
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormCel is licensed under the Apache License 2.0 ([`LICENSE`](LICENSE), SPDX `Apache-2.0`). Copyright 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md) (what each component is and why) and [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt) (their full licence texts).

<sub>Microsoft, Excel and Office are trademarks of the Microsoft group of companies. Google Sheets is a trademark of Google LLC. FormCel is an independent project and is not affiliated with or endorsed by Microsoft or Google; the names describe file formats and compatibility only.</sub>
