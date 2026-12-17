# Scripts and Macros

FormCel runs five kinds of code a workbook can carry: Python cells and Python handlers, VBA macros, Office Scripts written in TypeScript, Apps Script, and custom JavaScript functions. Each runs apart from the window and the engine, with limits. The limits stop mistakes and casual misuse; they are not a security boundary, and the README says so: run only scripts you trust.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/services/pysand.py`, `backend/app/services/pyrun_child.py`, `backend/app/services/pyorder.py`, `backend/app/services/pyxl.py` | Python cells: the checks, the child process that runs them, the order cells run in, the `xl()` bridge |
| `frontend/src/automation/pyCell.ts`, `frontend/src/automation/pyHandlers.ts`, `frontend/src/automation/tabPython.ts` | The Python cell editor and the Python tab of handlers |
| `backend/app/services/vba/`, `backend/app/services/vbarun.py`, `backend/app/services/vba_runner.mjs` | Reading and writing the VBA project in `.xlsm`, and running macros headless in Node |
| `frontend/src/vba/` | The Visual Basic Editor, the Macros dialog, the recorder, macro trust |
| `frontend/src/vbalang/` | The VBA language: lexer, parser, interpreter and the Excel object model; built headless by `npm run build:vba` |
| `frontend/src/automation/scripts.ts`, `frontend/src/automation/scriptWorker.ts`, `frontend/src/automation/recorder.ts`, `frontend/src/automation/officeApi.ts` | Office Scripts in TypeScript, their worker, Record Actions, the workbook API |
| `backend/app/services/gasrun.py`, `backend/app/services/gas_runner.js`, `backend/app/services/gastriggers.py` | Apps Script and its triggers |
| `backend/app/services/jsfn.py` | Custom JavaScript functions |
| `backend/app/services/trust.py` | Which workbooks may read files and the web, and run scripts |
| `backend/tests/test_python_sandbox.py`, `backend/tests/test_script_runners.py` | Tests for the limits and the runners |

## How it works

**Python cells and handlers** run on Linux and macOS, not on Windows and not on Android. Each run is a separate process with a time limit, a file-size limit and, on Linux, a 1.5 GB memory limit. On Linux it has no network (its own empty network namespace). An import and attribute check runs on the code first, and an audit hook blocks file writes, reading or listing folders outside Python's own library, sockets and starting programs; on macOS the hook is all that stands in the way of the network. Preferences, Trust Center, Python cells holds the switch. A cell reads other cells with `xl()`. A handler on the Python tab can also read the workbook's SQLite database with `db.query`, save with `db.execute`, and write cells with `put()`; buttons and data forms run handlers.

**VBA** macros are kept with the workbook and saved into `.xlsm`. The Visual Basic Editor, the Macros dialog and Record Macro run in the window; the engine runs macros headless in Node with the same interpreter. Macro Security (Developer tab) chooses how macros in opened workbooks are treated.

**Office Scripts** are TypeScript against FormCel's workbook API, run in a worker from the Scripts panel (Automate tab), with Record Actions to write one from your edits.

**Apps Script and JavaScript functions** run in a separate Node process with its file, child-process and worker permissions off and no direct network. Apps Script triggers run only after you choose Enable Content for that workbook, and onOpen and open triggers only in a workbook you have allowed to run scripts (v0.48.1).

## The contract

1. No runner gets the window key, the agent key or provider keys.
2. A new runner starts a separate process with a time limit and refuses to run in a workbook the person has not trusted.
3. Every limit a runner applies is listed in the UI text that turns it on and in this page; a limit that is not enforced on a platform is said to be missing there.
4. Script features that need a program Android does not have (Node, a Python subprocess) say so on Android instead of failing silently.

## Gotchas

- VBA, Apps Script and JavaScript functions need Node on the computer; the desktop app does not bundle it for them.
- A workbook received from someone else asks again before it reads files or the web, writes to a database, or runs triggers.
- Nothing here is a sandbox you can rely on against hostile code.

## Related

[[Engine-Process]] · [[Manual-Macros-and-Scripts]]
