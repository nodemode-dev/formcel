# Manual: Macros, Scripts and Python

Code a workbook can run: VBA macros, Office Scripts, Python cells and handlers, and the buttons and forms that start them. Run only code you trust: these features have limits, but they are not a sealed sandbox. Back to [[User-Manual]].

## VBA macros

| Command | What it does |
| --- | --- |
| Review > Macros... (Alt+F8), Developer > Macros | Lists the workbook's macros to run, step through, edit, create or delete them, or set a shortcut key |
| Review > Record Macro..., Developer > Record Macro | Records your edits, formats, sorts and sheet changes as a VBA Sub; choose it again to stop |
| Review > Visual Basic Editor (Alt+F11), Developer > Visual Basic | The Project Explorer, a code window per module, and the Immediate, Locals and Watches windows |
| Developer > View Code | The code window of the active sheet |
| Developer > Macro Security | How macros in opened workbooks are treated (Preferences, Trust Center) |

Macros are kept with the workbook and saved into `.xlsm` (File > Export > Excel Macro-Enabled Workbook). A workbook with macros opens with them off and a message bar; choose Enable Content to allow them for that workbook. Workbooks in a trusted location open with macros allowed. Macros need Node on the computer, and do not run on Android.

## Office Scripts

**Automate > All Scripts** (Review > Scripts) opens the script editor: write TypeScript against FormCel's workbook API, run it, add buttons and triggers. **Automate > Record Actions** records your cell edits, formats and sorts into a script; **Run Script** runs the script shown.

## Python cells

1. Select a cell and choose **Insert > Python Cell** (Ctrl+Alt+Shift+P), or Automate > Python Cell.
2. Write Python. Read other cells with `xl()`; pandas and numpy are there when installed.
3. Commit the cell; the result appears in it.

Python cells run on Linux and macOS, not on Windows and not on Android. Each run is a separate process with a time limit, no network and no file writes. Preferences, Trust Center, Python cells shows the limits and turns them on or off.

## Python handlers

The **Python** tab (Python handlers) holds handlers that buttons and data forms run. A handler reads cells with `xl()`, reads the workbook's database with `db.query`, saves to it with `db.execute`, and puts values into cells with `put()`. Handlers follow the same switch as Python cells.

## Buttons, forms and reports

- Assign a script or macro to a button, shape, text box or picture ([[Manual-Charts-and-Objects]]).
- **Developer > Data Form** browses, adds, changes and deletes records of a SQLite table one at a time ([[Manual-Data-and-Analysis]]).
- A button can have FormTxt write a list report of the workbook's database as a PDF, when FormTxt is installed.

## Apps Script and custom functions

Workbooks that carry Apps Script run it in a separate process; its triggers run only after you choose Enable Content for that workbook. Custom JavaScript functions run the same way. Preferences, Add-ins, Open Scripts is the place to write and manage them.

## Related

[[Manual-Settings]] · [[Manual-Assistant-and-Agents]]
