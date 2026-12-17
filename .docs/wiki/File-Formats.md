# File Formats

FormCel keeps every workbook in its own format, `.fcel`, in the data folder, and reads and writes other formats on import and export. The engine process does all file work (`backend/app/services/store.py` and the format modules); the window only uploads a file to import and follows a link to download an export.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/services/store.py` | The workbook store: `.fcel` read and write, templates, trash, imports and exports |
| `backend/app/services/xlsx/` | `.xlsx` and `.xlsm`: `reader.py`, `writer.py`, and a module per part (styles, tables, pivots, charts, drawings, conditional formats, validation, slicers, review, protection, what-if) |
| `backend/app/services/ods/` | OpenDocument spreadsheets: formulas, number formats, conditional formats, validation, filters |
| `backend/app/services/xls.py`, `backend/app/services/xlsrecords.py`, `backend/app/services/xlsformula.py`, `backend/app/services/xlsstyle.py` | Reading legacy `.xls` files |
| `backend/app/services/csvio.py` | CSV, TSV and text import and export |
| `backend/app/services/pdf.py`, `backend/app/services/page.py` | PDF output with each sheet's Page Setup |
| `backend/app/services/html.py` | Web page export and HTML table import |
| `backend/app/services/crypto.py` | `.xlsx` with a password to open |
| `backend/app/services/ocrtable.py` | Tables read from pictures and PDFs |
| `backend/app/routers/workbooks.py` | `import_file` and the `/api/workbooks/<id>/export.<ext>` routes |
| `backend/tests/test_files.py`, `backend/tests/test_native_format.py` | Round-trip tests |

## The `.fcel` format

A `.fcel` file is a zip archive (format version 2) holding:

| Entry | What |
| --- | --- |
| mimetype | application/vnd.formcel+zip |
| workbook.json | Title, dates, locale, a small preview, names, tables, PivotTables, the Data Model, what-if, theme, cell styles, collaboration state, protection, records, properties, watches, the calculation state, and per sheet its cells, formats, styles, merges, rules, filter, validations, links, chips, objects and view |
| macros (folder) | VBA modules, when the workbook has any |
| scripts (folder) | Office Scripts as TypeScript files, when the workbook has any |

Workbooks live in `Workbooks/<id>.fcel` in the data folder, personal templates in its Templates folder, deleted ones in its Trash folder. A save writes `<id>.fcel.tmp` and replaces the file, so a stopped engine leaves the previous version whole.

## What opens and what saves

| Format | Open | Save |
| --- | --- | --- |
| `.fcel` | Yes | Yes (Save a copy, Download as .fcel) |
| `.xlsx` | Yes | Yes, also with a password to open |
| `.xlsm` | Yes, with its macros | Yes, with its macros |
| `.xls` | Yes | No |
| `.ods` | Yes | Yes |
| `.csv`, `.tsv`, text | Yes, with delimiter and column choices | `.csv` and `.tsv`, one sheet, values as shown |
| Web page (HTML) | Tables | Sheet or workbook as a web page |
| PDF | Tables | Sheet or workbook, with Page Setup |

Opening a file that holds things FormCel cannot carry says what it left out. Comments, pictures, charts and PivotTables do not survive every format (README status note).

## The contract

1. Every format module reads into and writes from the engine's model; none keeps its own copy of calculation rules.
2. A new feature that a workbook stores goes into workbook.json and into the `.xlsx` writer and reader where Excel has a place for it, with a round-trip test in `backend/tests/`.
3. A field the reader cannot carry is reported to the person on open, never dropped silently.
4. Imports cap their input: the Android inbox stops at 1 GiB, text imports honour Preferences, Data, Maximum rows to import from a text file.

## Gotchas

- CSV, TSV, PDF of one sheet and web page of one sheet take the active sheet (`sheet=<index>`); the workbook variants take `scope=all`.
- `.xlsm` goes through the `.xlsx` reader; the macro project the reader finds is kept with the workbook (`Book.vba`) and written to the macros folder in the `.fcel`. Saving as `.xlsm` refuses a workbook with no macros.
- A share link for one sheet takes values, not formulas (v0.48.1).

## Related

[[Engine-Process]] · [[Manual-Files-and-Export]]
