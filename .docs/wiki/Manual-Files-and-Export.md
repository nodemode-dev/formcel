# Manual: Files, Saving and Export

Workbooks, opening files from other apps, saving, exporting and printing. Back to [[User-Manual]].

## How FormCel keeps your work

FormCel saves as you type. Each workbook is a `.fcel` file in the Workbooks folder of your FormCel folder (`~/FormCel` unless it was moved). How long FormCel waits after an edit before saving is set in Preferences, Save, Autosave (a moment, 0.4 seconds, by default). **File > Save** (Ctrl+S) saves anything still waiting and confirms it.

Workbooks you delete go to the Trash on Home, where you can restore them or delete them for good.

## New and open

| Command | What it does |
| --- | --- |
| File > New Workbook (Ctrl+N) | An empty workbook. Preferences, General, New workbooks sets the font, size, view and number of sheets |
| File > New from Template... | Home's Templates: finished workbooks with data, formulas and charts, plus your own |
| File > Open... (Ctrl+O) | Recent workbooks, the library, or a file from this computer |
| Drop a file on the window | Opens it as a new workbook |
| Home > Paste data | Starts a workbook from text or a table you copied |
| Double-click a file (desktop app) | The installers offer FormCel for `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv` and `.tsv`, and own `.fcel` |

Files FormCel opens: `.fcel`, `.xlsx`, `.xlsm` (with its macros), `.xls`, `.ods`, `.csv`, `.tsv`, text, web pages (their tables) and PDF (their tables). Opening a file makes a FormCel workbook from it; the original file is not changed. If the file held things FormCel cannot carry, it says what it left out.

Text files ask for the delimiter and which columns stay text. Preferences, Data sets the most rows to import and whether numbers, dates and times are converted.

## Save As and Export

**File > Save As...** (Ctrl+Shift+S) asks which format to download in. **File > Export** has each one directly:

| Export item | What you get |
| --- | --- |
| Excel Workbook (.xlsx) | The whole workbook for Excel and other spreadsheet apps |
| Excel Macro-Enabled Workbook (.xlsm) | The workbook with its macros (only for a workbook that has macros) |
| Excel Workbook with a Password | An `.xlsx` that asks for a password to open |
| OpenDocument Spreadsheet (.ods) | The workbook for LibreOffice and others |
| CSV (Sheet) | The values of the active sheet, as shown, separated by commas |
| Tab-Delimited Text (Sheet) | The same, separated by tabs |
| PDF (Sheet), PDF (Workbook) | Laid out with each sheet's Page Setup |
| Web Page (Sheet), Web Page (Workbook) | A web page file with values, basic formatting and merged cells |

The **Save a copy** command saves in the format chosen in Preferences, Save, "Save a copy in this format by default": FormCel Workbook (.fcel) keeps every feature, Excel Workbook (.xlsx) is for sharing.

Where the file goes: in the desktop app and in a browser, your downloads folder. On Android, Android's save sheet opens (ACTION_CREATE_DOCUMENT) so you choose the folder or cloud provider ([[Manual-Android-and-Touch]]).

## The File view

**File > Info** opens the File view, with Home, New, Open, Info, Save, Save As, Save a Copy, Print, Share, Export, Publish, Close, Account and Options. Info shows the properties, protection (Mark as Final, Protect Structure, Protect Current Sheet, Encrypt with Password), inspection and version history.

**File > Properties...** edits the title, subject, author, manager, company, categories, tags, status and comments, which are written into `.xlsx` files.

## Printing

FormCel prints by making a PDF. **File > Print to PDF...** (Ctrl+P) saves the active sheet as a PDF; print that from your PDF viewer.

- **File > Page Setup...** sets orientation, paper size, margins, scaling, print area, print titles, gridlines, headings, and headers and footers for the sheet (Letter portrait unless you change it).
- Page Layout tab: Margins, Orientation, Size, Print Area (Set Print Area, Clear Print Area), Breaks (Insert, Remove, Reset All Page Breaks), Print Titles, Scale to Fit, and Gridlines and Headings for printing.
- View > Page Break Preview shows where each page starts.

## Templates

- **File > Save as Template...** saves a copy of the workbook in your personal templates.
- Home > Templates lists the built-in templates by category, with a search box, and yours.
- A workbook made from a template starts without the template's share links, edit history and chat.

## The demos

Help > Demos opens three finished workbooks as new workbooks: A year of bike sales, Loan and savings what-if, and Lab measurements.

## Related

[[Manual-Review-and-Sharing]] · [[Manual-Settings]]
