# User Manual

This is the FormCel user manual: how to use the app, written for the person working in a spreadsheet rather than for a developer. FormCel is a spreadsheet app with formulas, charts, PivotTables, tables, what-if tools and macros. It runs as a desktop app on macOS, Windows and Linux, in a browser from source, and (in testing) on Android. Your workbooks save as you type to a folder on your computer (`~/FormCel` unless you moved it); there is no account and no upload.

These pages are written from the app's own menus, ribbon and commands. Labels are shown as FormCel shows them. On a Mac read Cmd for Ctrl.

## The menus

| Menu | What is in it | Page |
| --- | --- | --- |
| File | New Workbook, New from Template..., Open..., Close Workbook, Save, Save As..., Save as Template..., Share..., Export, Page Setup..., Print to PDF..., Properties..., Info, Options... | [[Manual-Files-and-Export]] |
| Edit | Undo, Redo, Cut, Copy, Paste, Paste Special..., Clear, Delete..., Fill Series..., Find, Select All, Insert Link..., Spelling... | [[Manual-Workspace]], [[Manual-Formatting]] |
| View | Normal, Page Layout, Page Break Preview, Formula Bar, Status Bar, Freeze Panes, Split, zoom, Interface Size, Timeline View, Accessibility and Language, Show Home at Launch, Customize Ribbon..., Customize Quick Access Toolbar... | [[Manual-Workspace]] |
| Insert | Cells, Sheet, Page Break, Table..., PivotTable..., Slicer..., Chart..., Recommended Charts..., PivotChart..., Sparklines..., Picture..., Picture in Cell..., Shape..., Text Box, Button, Smart Chip, Link..., Comment, Note, Function..., Python Cell | [[Manual-Charts-and-Objects]], [[Manual-Data-and-Analysis]] |
| Format | Cells..., Row, Column, Sheet, Font, Align, Merge, Number Format..., Borders..., Fill Colour..., Conditional Formatting..., Cell Styles..., Theme..., Format Painter, Clear Formats | [[Manual-Formatting]] |
| Data | Sort, AutoFilter, Advanced Filter..., Filter Views..., Remove Duplicates..., Text to Columns..., Flash Fill, Data Validation..., Consolidate..., Group and Outline, What-If Analysis, Solver..., Data Analysis..., Analyze Data, Get Data..., Refresh All, Data Model..., Stocks, Currencies | [[Manual-Data-and-Analysis]] |
| Formulas | Insert Function..., Name Manager..., Named Functions..., tracing, Evaluate Formula..., Watch Window, Error Checking..., Calculate Now, Calculation Options..., Iterative Calculation, R1C1 Reference Style | [[Manual-Formulas]] |
| Review | Spelling..., Check Accessibility, Note, Comment, Comments Panel, Show Changes, Inbox, People and Chat, protection, Version History, Share..., Your Name..., Macros..., Record Macro..., Visual Basic Editor, Scripts, Assistant | [[Manual-Review-and-Sharing]], [[Manual-Macros-and-Scripts]] |
| Window | Home, Claude Code, Chat with Claude, Terminal, New Terminal, Install Agent Program, panes and zoom | [[Manual-Assistant-and-Agents]] |
| Help | Keyboard Shortcuts, Accessibility and Language, Demos, About FormCel | this page, [[Manual-Keyboard-Shortcuts]] |

The ribbon above the sheet has the same commands in tabs (Home, Insert, Draw, Page Layout, Formulas, Data, Review, View, Automate, Developer, Help) plus tabs that appear for what you selected ([[Manual-Workspace]]).

## Pages of this manual

- [[Manual-Workspace]]: Home, the ribbon, the menu bar, the formula bar, sheet tabs, the status bar, views
- [[Manual-Files-and-Export]]: workbooks, opening files, saving, exporting, printing to PDF, templates
- [[Manual-Formulas]]: typing formulas, functions, names, LAMBDA, auditing, calculation
- [[Manual-Formatting]]: fonts, alignment, number formats, borders, conditional formatting, styles, themes
- [[Manual-Data-and-Analysis]]: sort, filter, tables, PivotTables, the Data Model, what-if, Solver, queries, databases
- [[Manual-Charts-and-Objects]]: charts, sparklines, maps, pictures, shapes, buttons, slicers
- [[Manual-Review-and-Sharing]]: notes, comments, changes, protection, version history, sharing on your network
- [[Manual-Macros-and-Scripts]]: VBA macros, Office Scripts, Python cells and handlers, data forms
- [[Manual-Assistant-and-Agents]]: the Assistant, `=AI()`, the terminal dock, Claude Code and other agents
- [[Manual-Settings]]: every section of Preferences
- [[Manual-Android-and-Touch]]: the Android app, touch and small screens
- [[Manual-Keyboard-Shortcuts]]: every shortcut

## Common tasks

**Start a workbook**
1. On Home choose New workbook, or Templates to start from one of the finished workbooks.
2. Type in the cells. FormCel saves as you type; there is no Save button to remember.

**Open an Excel or CSV file**
1. File > Open... (Ctrl+O), or drop the file on the window.
2. FormCel opens a copy as a workbook. If the file held something FormCel cannot carry, it says what it left out.

**Send an Excel file to someone**
1. File > Export > Excel Workbook (.xlsx).
2. The file goes to your downloads (on Android, choose where in the save sheet).

**Add up a column**
1. Click the cell under the numbers.
2. Home > AutoSum, then Enter. Or select the numbers and read Sum in the status bar.

**Make a table and filter it**
1. Click inside your data, then Insert > Table... (Ctrl+T).
2. Use the filter buttons in the header row.

**Summarize with a PivotTable**
1. Click inside your data, then Insert > PivotTable....
2. Choose a recommended layout, or drag fields into Rows, Columns and Values.

**Undo**
Ctrl+Z undoes, Ctrl+Y redoes.

## The desktop app, the browser and Android

| | Desktop app | Browser (from source) | Android |
| --- | --- | --- | --- |
| Where workbooks live | `~/FormCel` | `~/FormCel` on the computer running the engine | The app's own storage |
| Exports | Your downloads | Your downloads | Android's save sheet (ACTION_CREATE_DOCUMENT) |
| Menus | macOS: the menu bar at the top of the screen. Windows and Linux: FormCel's own titlebar | In the window | A scrolling menu row |
| Terminal, Python cells, macros | Yes (Python cells not on Windows) | Yes | No |

## When something goes wrong

- The desktop app says its engine could not start: the window says why in one sentence. Restart FormCel; if another FormCel is open on the same folder, close it.
- A formula asks before reading files or web pages: that is a safety question, answered once per workbook.
- Help > About FormCel shows the version to put in a report.

More for developers on [[Troubleshooting]].
