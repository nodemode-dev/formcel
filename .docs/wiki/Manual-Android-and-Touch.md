# Manual: Android and Touch

FormCel on Android tablets, Samsung DeX, Chromebooks and phones. The Android app is **in testing**: it is built for each release, but it has not been checked on a physical device by the maintainers, so expect rough edges and report what you find. Back to [[User-Manual]].

## Install

1. Download `formcel-<version>-android-arm64.apk` from FormCel's release page (https://github.com/nodemode-dev/formcel/releases), when the release has one.
2. Open it on the device and allow installs from that source when Android asks.
3. It needs Android 14 or later on a 64-bit Arm device, and an up-to-date Android System WebView.

## Layouts

FormCel picks a layout from the screen and what is attached:

| Layout | When | What changes |
| --- | --- | --- |
| Desktop | At least 1024 dp wide with a mouse or touchpad (DeX, Chromebooks, tablets with a keyboard case) | The desktop layout |
| Tablet | At least 600 dp wide | Larger buttons and menu rows for touch |
| Phone | Narrower | One column, the simplified ribbon, and no status bar, search box or workbook name in the titlebar |

The menu row (File, Edit, View and the rest) shows on every layout and scrolls sideways when it does not fit. With a hardware keyboard attached, shortcuts work and are shown.

## Opening files

- Open a spreadsheet (`.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv`, `.tsv`) from Files, Drive, a mail attachment or any app: choose FormCel, or Share to FormCel. FormCel copies the file (up to 1 GiB) and opens it as a workbook.
- File > Open... shows Android's file picker.

## Saving

Your workbooks save as you type, inside the app's own storage. To get a file out of the app, use File > Save As... or File > Export: Android's save sheet opens (ACTION_CREATE_DOCUMENT), and you pick the folder, SD card or cloud provider and the file name. Every download and export goes through that sheet.

## Agents and the Assistant

The Assistant and `=AI()` work with the same model providers as on a computer. The terminal dock has three tabs:

- **Assistant**: which provider the Assistant uses.
- **Ollama**: an Ollama server reached by its address; the tab checks that it answers.
- **Termux agents**: Claude Code, Codex, OpenCode and Grok Build running inside Termux. The tab checks that Termux is installed, asks for Termux's Run commands permission, and lists the programs Termux has. When Termux is not ready it shows the two setup steps.

Cursor and Antigravity have no Android build.

## What stays on the desktop

Terminals inside FormCel, Python cells and handlers, VBA and Apps Script macros, OCR of pictures and PDFs, PostgreSQL queries, and scheduled refresh while FormCel is closed. Each says so where you would use it.

## Related

[[Manual-Files-and-Export]] · [[Manual-Assistant-and-Agents]]
