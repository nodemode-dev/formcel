# Changelog

## 0.53.2 · 2026-12-25

A fix release for saving, sheets, moving cells, numbers, imports, closing the app and the agent dock.

Added

- Opening another file from the desktop uses the window that is already running.
- FormCel says so when its engine stops while the app is open.

Changed

- Amounts in brackets such as (1,234.50), hours past 24 such as 25:30 and fractions such as 1 1/2 are read as numbers when typed, imported or edited. Cells saved earlier stay as they were.
- Very large and very small numbers show in scientific notation, and 0.1+0.2-0.3 shows 0.
- An entry that starts with + or - and is a formula is read as one.
- Dragging cells, or cutting and pasting them, moves the formulas that point at them too.
- A second window on a workbook follows every change made in the first.
- Choosing Allow in the agent question waits a second after it appears.
- The agent dock is the same version as in the other Form apps.

Fixed

- Saved numbers, percentages, amounts and codes such as 007 read back as entered, and formulas in Text cells stay as they were.
- Undo of a deleted row or column keeps formulas and named ranges after reopening.
- Tables, rules, watched cells and what-if tables follow sheets when they are renamed, moved or deleted.
- Changes made while the engine was not answering are kept and sent in order, and Saved shows only when they are.
- Closing or quitting waits for the last edits to be saved, and asks first if they could not be.
- Inserting rows or columns no longer drops data at the edge of the sheet.
- A circular reference through a name, INDIRECT or OFFSET is caught.
- Cut, copy, paste and fill keep text cells and continue numbers, times, amounts and dates.
- CSV files with decimal commas import with the right numbers, and text such as 1,2,3 stays text.
- Half cents show rounded up.
- The agent dock, terminals and chat hold up after a lost connection or a failed step, and selected text can be copied with a right click.
- Terminal tabs in the installed Linux app no longer search the temporary folder for programs and use your own libraries.
- A provider or market data key is not sent along when a server answers with a redirect, and a refused keychain question no longer brings an older key back.
- On Android, file names keep their letters, a failed save says so and a shared file is imported once.

## 0.53.1 · 2026-12-23

A small fix release.

Fixed

- Right-clicking the window no longer opens the browser's menu (Back, Refresh, Save as, Print). Text fields and the terminal keep Cut, Copy and Paste, and FormCel's own right-click menus work as before.

## 0.53.0 · 2026-12-21

A safer start on Windows, one command for agents, and the parts every Form app now shares. The Windows changes were not run on Windows before this release.

Added

- `./formcel run mcp` starts FormCel's MCP server for Claude Code and other agents, from the source or the installed app, also while the window is closed; a tool that needs the window opens it. `run mcp --check` says whether it works.
- Menus open from the keyboard on Windows and Linux: Alt with the first letter of a menu, and Alt or F10 on Home, where there is no ribbon. In an open menu, type to jump to a command.
- All 26 family themes are in Preferences, with Graphite, Dusk, Fjord, Aurora and Cocoa new, and FormCel's own 13 looks under More looks.
- Show agent dock tour again, in Preferences, Trust Center.

Changed

- The agent dock's tour shows the first time the dock opens and not again, whether you finish it, skip it or close the dock.
- The lists of the choice boxes follow the theme and scroll inside the window.
- Home's side panel: double-click its edge for the usual width, or use the arrow keys on it. Recent workbooks come before the demos.
- Preferences shows which keys are saved without opening the system's password store, so it asks for your password less often. A key is read only when something uses it.
- The gear is the last button of the title bar, and the arrow keys move through the sections of Preferences.
- The Windows app's engine is a folder beside the app, so nothing is unpacked at each start.

Fixed

- Windows: two ways a start could hang are closed. The engine no longer asks a Windows service (WMI) that may never answer, and nothing it loads or starts can wait on the pipe to its window, which stopped FormWav on one PC. Neither was reported for FormCel.
- A click on a section far down in Preferences lit the sections it passed on the way.
- The Assistant tab's icon in the dock was twice its size and ran into the name.

## 0.52.1 · 2026-12-16

A small fix release.

Fixed

- The Android app builds again. The build asked for the previous version of FormCel's own engine, which it no longer makes, so it could not finish; it now asks for the engine of the same release.
- The download of the Python runtime the Android app carries could be turned away by a busy server, which stopped the build. It now tries a second copy of the same file and checks that the file is exactly the expected one.

## 0.52.0 · 2026-12-15

FormCel can be your default spreadsheet app, and it remembers your settings.

Added

- FormCel opens a workbook you double-click. The installers register .fcel as FormCel's own file type and offer FormCel for .xlsx, .xlsm, .xls, .ods, .csv and .tsv files, so you can choose it in Open with or set it as the default app in Windows Settings, the Finder's Get Info or your Linux desktop. A file opened this way opens just like one dropped on the window. The AppImage's own menu entry lists the same file types.

Fixed

- The desktop app forgot your settings at every start: the theme went back to the default, and so did the ribbon, the quick access toolbar, the status bar and the other choices FormCel remembers. They are now kept in FormCel's settings folder and are back before the window first draws (issue #21).

## 0.51.0 · 2026-12-15

FormCel for Android, your choice of model provider for the assistant, OpenCode and Ollama in the dock, and FormCel's own titlebar on Linux and Windows.

Added

- FormCel for Android, on tablets, Samsung DeX, Chromebooks and phones running Android 14 or newer (64-bit Arm). It is the same window and calculation engine as on a computer: the desktop layout with a mouse on a wide screen, a touch-sized layout on tablets and one column on phones, with the full menu row on each. Spreadsheets open from Files or from Share in any app, and Save As and every export go through Android's save sheet.
- On Android, Claude Code, Codex, OpenCode and Grok Build run inside Termux. The dock lists the ones Termux has and explains the two setup steps when it is not ready yet. An Ollama tab reaches an Ollama server by its address and checks that it answers.
- The assistant and `=AI()` can use OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio or a provider of your own, chosen in Options, Assistant and Services or in the Assistant pane. List models reads the provider's own list. OpenCode's models are each sent to the endpoint they need. The endpoint you set before moves over by itself, key included.
- OpenCode and Ollama in the terminal dock and under Window, Install Agent Program. An OpenCode tab gets FormCel's tools; an Ollama tab runs the model chosen for the Ollama provider. `./formcel agents install` also sets up OpenCode.
- An Assistant tab in the dock shows which provider the assistant uses and opens it or its settings.
- Linux and Windows: FormCel's own titlebar with the menus, the workbook name, minimise, maximise or restore and close, with resize edges on every side. On Linux, View, Use the Desktop's Titlebar switches to your desktop's titlebar with the menus in the row under it.

Changed

- Grok is now shown as Grok Build.
- macOS: the menus are only in the menu bar at the top of the screen. The Menus in Window option is gone.
- Keys and the REST token stay in your system password store. Without one, they are now kept encrypted in FormCel's data folder, with the encryption key kept apart in your user settings folder (on Android, protected by the Android Keystore). A key or token an older version saved in plain text is encrypted when FormCel starts and the plain copy removed. A saved key that cannot be read says so and is kept, never dropped; enter it again to replace it.
- Android: FormCel opens files shared to it only through Android's content addresses, up to 1 GiB.

Not checked here: the Android app was not built or run on a device in this release's checks, and the new titlebar was checked on no Linux or Windows desktop and the menu bar on no Mac.

## 0.50.0 · 2026-12-11

The FormAI suite release: Grok joins the dock, every agent program can be installed with one click, Windows starts each of them safely, 26 themes, an interface size, and the AppImage in your applications menu.

Added

- Grok (xAI's Grok Build) is the fifth agent program in the terminal dock, next to Claude Code, Codex, Cursor and Antigravity. A Grok tab gets FormCel's tools through its own `.mcp.json`, which is removed again when the tab closes.
- Install buttons: a program that is not on this computer gets an Install button in the dock, and Window, Install Agent Program lists all five. One click runs the maker's own installer in a dock tab with the command shown; when it ends, the dock opens the program.
- When the dock opens with no tab, it opens Claude Code (or a shell when Claude Code is not installed). The shared dock is version 2.3.1.
- 26 themes, among them FORM-DARK, a true black AMOLED Black and new light themes (Paper, Mist, Sage and Blossom). A new install starts in FORM-DARK with the green accent `#3ecf8e`. If you already chose a theme or an accent, nothing changes for you; the new themes are in Preferences, General, Appearance whenever you want them.
- Text on accent-coloured buttons and tabs turns black or white by itself, so it stays readable on any accent.
- Interface size in Preferences, General: 75, 90, 100, 110, 125 or 150%, or any value from 50 to 200%. View, Interface Size has Zoom In, Zoom Out and Actual Size. The sheet's own zoom is separate. In the desktop app the size is applied before the window shows.
- Linux AppImage: FormCel adds itself to your applications menu, with its icon, the first time it starts. A notice says so and offers Remove, and Preferences, General has a switch to turn it off at any time.

Fixed

- Linux AppImage no longer crashes at start on Wayland desktops; it uses the system's Wayland libraries when present; FORMCEL_BUNDLED_WAYLAND=1 keeps the AppImage's own copies; deb, rpm and Flatpak are not affected.
- Windows: Claude Code tabs and Chat no longer put their connection settings and note on the command line; they go in private files, and a first message that the command interpreter would refuse is typed into the tab when it is ready. Codex gets its connection settings in a form the command interpreter passes unchanged. Paths with spaces fall back to their short names (the shared finder is 1.2.0).
- Windows: a shell tab starts your shell (COMSPEC, else PowerShell) in its folder even when that folder's path has spaces.
- Windows: the installer stops a running FormCel engine before it replaces or removes files.
- The page FormCel shows when its engine could not start has a readable button.

## 0.49.0 · 2026-11-30

Menus stay under the menu bar, never take more than three quarters of the window, and show when more rows are below.

- A long menu from the menu bar, or one of its submenus, opens under the bar and is at most three quarters of the window tall. Before, a long submenu in a short window was pushed up over the menu bar.
- A menu that is cut off shows a soft fade and a small pill with a down arrow at its bottom while rows remain below. Both go away when you scroll to the last row.
- Right-click menus (cells, rows, columns, sheet tabs, the status bar, the ribbon and the Quick Access Toolbar), paste special, the ribbon's dropdowns and the File button menu keep their place at the pointer or under their button, but never cover the menu bar, take the same three-quarter limit and show the same hint.
- The look of the menus is unchanged.
- About FormCel has a Third-party notices section with the full licence texts of everything FormCel ships, and every installer carries them in `THIRD-PARTY-NOTICES.txt`.
- Windows: agent programs installed through npm, pnpm or bun start through one starter, the same as in FormVis.
- Nothing in this release has run on Windows or macOS yet; the window was checked on Linux in a browser, and the desktop app was not built.

## 0.48.1 · 2026-11-29

Fixes: workbooks ask before they reach outside themselves on their own, share links stay with the workbook that made them, and agent programs on Windows start more often.

- Saved queries that refresh when a workbook opens or on a schedule now read files, folders, databases, web addresses or other workbooks only after you allow that workbook to read files and web pages, the same question formulas already ask. Refreshing a query by hand is unchanged.
- A workbook's onOpen function and open triggers run only in a workbook you have allowed to run scripts, as edit, change and time triggers already did.
- A duplicated or imported workbook, a personal template and a workbook made from one start without the original's share links, edit history, chat, notifications, watches and access log. Notes, comment threads and cell chips are kept. A share link opens only the workbook it was made for.
- Restoring an older version keeps the workbook's current share links, so a link you revoked stays revoked.
- A share link for one sheet takes values, not formulas. Links for the whole workbook still take formulas.
- The version history index is written whole, so an engine that stops while saving it leaves the previous index as it was.
- One saved query that cannot be read no longer stops scheduled refreshes for other workbooks.
- Windows: Claude Code, Codex, Cursor and Antigravity installed through a package manager start directly, without the command interpreter. When FormCel has to use the command interpreter and refuses a word, it names the characters it could not pass and suggests passing long text through a file or standard input.
- Nothing in this release has run on Windows yet. Its engine and window were checked on macOS, and the desktop app was not built.

## 0.48.0 · 2026-11-20

FormCel takes the family's look from FormVis, and the browser demo is current again.

- The window uses the same colours, corners and fonts as FormVis: muted text, the green and amber of status marks, slightly tighter corners on menus and in Preferences (10 px instead of 12), and the system's own interface and code fonts first (San Francisco on macOS, Segoe UI on Windows), with the bundled Inter and JetBrains Mono after them. Your accent colour, the text size and the order in which panels and menus stack are unchanged.
- The data model view shows its error text in the family's red.
- The window that says why FormCel could not start uses the same colours and fonts.
- The offline demo (`demo/index.html`, and the What-if and Lab pages) is rebuilt from this version; it had stayed at 0.43.0. Its window engine is smaller (about 5.5 MB instead of 6.1 MB).
- Nothing in this release has run on Windows or macOS yet; it was checked on Linux, and the desktop app was not built.

## 0.47.0 · 2026-11-20

When FormCel cannot start, it now says why in a window of its own, and on Windows nothing is left running after the app ends.

- When the engine cannot start, FormCel opens a small window of its own instead of leaving you with the loading screen. It says in one sentence what went wrong (for example that the engine stopped, that another FormCel engine holds the data folder, or that the engine gave no address within 90 seconds), shows the engine's last lines, its exit code and where its log is, and you can select and copy all of it. Close (or Escape) ends FormCel.
- FormCel waits up to 90 seconds for its engine on a first start, then stops waiting and says so.
- Windows: the engine ends together with FormCel however FormCel ends, even when it is closed from the Task Manager.
- Windows: the engine runs with no console window of its own. Whoever builds FormCel can keep the console with `FORMCEL_ENGINE_WINDOWED=0`.
- macOS: a start no longer refuses with "could not stop an engine that was left running" when that engine had in fact already ended.
- Terminal panel: the first-run guide says that Codex, Cursor and Antigravity each get a button of their own when they are on this computer.
- Nothing in this release has run on Windows or macOS yet; it was checked on Linux, and the desktop app was not built.

## 0.46.0 · 2026-11-20

FormCel starts and stops cleanly: one engine for a data folder, none left behind, and a log to read when a start fails.

- Only one FormCel works on a data folder at a time. A second one started on the same folder stops and says that FormCel is already running there, so two engines no longer change the same workbooks side by side.
- From this version on, an engine that was left running after its FormCel window was gone is stopped and replaced at the next start.
- The engine stops within about two seconds when the FormCel app that started it ends, however the app ended.
- The engine keeps a log, `Logs/formcel-engine.log` in FormCel's data folder (`FormCel` in your home folder unless you chose another). A start that fails leaves its reason there.
- The engine program inside the installed app, when someone opens it by itself, opens FormCel, or says that it is a part of FormCel and serves nothing on its own.
- Terminal panel: an Antigravity tab whose settings file in its folder is not valid JSON says so in a sentence and leaves the file as it is.
- Nothing in this release has run on Windows or macOS yet; it was checked on Linux.

## 0.45.0 · 2026-11-19

Antigravity joins Claude Code, Codex and Cursor, and FormCel finds all four however it was started.

- Antigravity (Google's `agy` program) is the fourth agent program FormCel works with. When it is installed it gets a tab of its own in the terminal panel, beside Claude Code, Codex and Cursor, and FormCel sets its tools up for that tab in the way Google documents. The tab runs in a folder of FormCel's own, not among your workbooks.
- `./formcel agents install` also connects FormCel to Antigravity, and `./formcel agents install antigravity` does only that. It adds FormCel to `~/.gemini/config/mcp_config.json`, keeps everything else in that file, makes a backup first, and leaves alone an entry named formcel that it did not write.
- FormCel finds Claude Code, Codex, Cursor and Antigravity when it is started from the Dock, the Finder or the Start menu, not only from a terminal. Programs installed with Homebrew, npm or a version manager are found, and a program that needs `node` beside it starts. When a program is not found, FormCel says where it looked and how to install it.
- Windows: the engine no longer stops at start when it is run without a console.

## 0.44.0 · 2026-11-19

Data forms and databases, Python handlers, a dashboard view, a terminal dock that can sit at the right, and tighter rules for who can change a workbook.

- Data forms: browse, add, change and delete the records of a SQLite table one at a time, with Text Field, Date Field and Data Grid controls.
- Databases: a workbook reads a SQLite database and saves to it one INSERT, UPDATE or DELETE at a time, only after you allow that database for that workbook on this computer; a workbook from someone else asks again.
- Python handlers: a new Python tab holds handlers that buttons and forms run, with `db.query`, `db.execute` and `put()`.
- Dashboard view shows a sheet without the ribbon, formula bar, headings and gridlines, and is kept per sheet.
- Reports: a Button can have FormTxt write a list report of the workbook's database as a PDF (`report.run`). When FormTxt refuses, its own message is shown, and the result appears in the title bar without moving the workbook name.
- Terminal dock: the dock can sit at the foot of the window or in a column at the right, and remembers its side and size. Codex and Cursor get tabs of their own when those programs are installed. The first time the dock opens, a short guide walks through it. Keys typed in the dock stay in the dock: Alt no longer brings up the ribbon's key tips while you type in the ask line.
- Outside agents: the question FormCel asks says which agent wants to do what, and offers Deny, Allow once and Always allow all outside agents. Questions wait their turn, a question still waits after the window reloads, and it goes away when the agent stops waiting. Preferences, Trust Center, Outside agents can block every agent, the dock's own Chat and agent tabs included, and says when the saved permission was changed outside FormCel.
- Only the FormCel window can change things through the engine; changes from outside the app's window are refused. Outside agents and `./formcel cli run` are asked first. The REST API writes only with its token; without one it reads.
- Workbooks ask before their formulas read files on this computer or fetch web pages, and remember the answer per workbook; web functions reach public addresses only. Apps Script triggers run only in a workbook you have trusted with Enable Content.
- Formulas written in Python run with fewer abilities than before. `import numpy.linalg as la`, `import collections.abc` and similar dotted imports now work.
- The desktop app waits at most 10 seconds for its engine and says that the engine did not start instead of opening a window that cannot make changes. `./formcel mcp` and the Claude Desktop extension find the desktop app's engine.
- AMOLED Black, a true-black theme for OLED screens, in Preferences, Family theme.
- For agents: `agents/manifest.json` lists the MCP tools (which only read, which wait for your Allow), the skills and the dock, and `./formcel agents check` fails when it is out of date.
- macOS: the app is built so that Apple's notary accepts it. The engine carries its Python library once, as a plain file; a second copy inside a framework folder carried a signature that was wrong where it sat, and the notary refuses an app with one.

## 0.43.0 · 2026-11-13

- The three demos also open as offline browser pages (`demo/index.html`, `demos/whatif/index.html`, `demos/lab/index.html`) that run the real FormCel window and recalculate as you edit.
- The title bar, the About dialog and the About block under File, Account show the same crisp formcel mark as Home.
- Home's side panel keeps the brand and Preferences and Help in view when the terminal dock is open; only the pages and groups between them scroll, with a soft fade where more is hidden.
- When a new workbook cannot be created, Home says so.

## 0.42.0 · 2026-11-13

FormCel joins the Form family standard for Home, agents and demos.

- Home: the side panel can be resized or hidden and remembers its size, shows the formcel mark with "by nodemode.ai", and has an Agents group for Claude Code, Chat and Terminal.
- Terminal dock: Window > Terminal (Ctrl or Cmd+J) opens a dock at the foot of the window with shell tabs, Claude Code tabs that have FormCel's commands attached, and a Chat tab; tabs survive a reload, and title bar buttons light while the dock shows them. Claude Code is your own install; FormCel does not bundle it.
- Agents: Claude Code, Codex, Cursor and other MCP clients can list, describe and run FormCel's commands in the open window through `./formcel mcp`; `./formcel agents install` connects them in one step and `./formcel cli` does the same from a shell. Outside agents are off until you allow them (Preferences > Trust Center > Outside agents), and FormCel asks once when one first calls.
- Demos: three demo workbooks (a year of bike sales, a loan and savings what-if, lab measurements) open as new workbooks from Home, Help > Demos or a command each.
- Icons: the Assistant buttons draw the family agent icon, and no sparkle or star glyph is left in the interface.

## 0.41.1 · 2026-11-13

The second pass of fixes from the full review, in the calculation engine and its bridge to the window; nothing new.

- Formulas: INDIRECT and OFFSET show the new value of the cell they point at right away; numbers compare to 15 significant digits, so `=0.1+0.2=0.3` is TRUE and lookups and COUNTIF find such values; `=SUM(B:B 2:2)` works as an intersection; AGGREGATE's ignore-hidden options also leave out rows hidden by hand; fraction formats with a long denominator, BESSELJ and the depreciation and loan functions no longer hang on extreme input; `inf%` and `nan%` stay text.
- Data tools: Find and Replace in values no longer rounds a formatted number or turns it into text; sorting a filtered range hides the right rows; Remove Duplicates and Insert or Delete Cells keep hyperlinks and chips with their rows, and Insert or Delete Cells moves defined names, validation and conditional formatting; Goal Seek reports the value it really came closest to.
- Rules and tables: conditional formatting formulas that use ROW() or COLUMN() work; rules split or pasted keep pointing at their own cells; table column types stay on their columns when a column is inserted or deleted.
- Undo: undoing a row or column delete no longer gives the restored rows the format of the row above.
- The window: if the calculation engine hits an internal error it restarts and says so instead of refusing every edit; opening another workbook frees the previous one from memory; a failed engine worker ends waiting operations with a message.
- Builds: building the app always picks up engine changes, and the Python engine package carries the FormCel version.

## 0.41.0 · 2026-11-12

A full review of the engine process, the file formats, the grid, the panels, charts, scripts, VBA and the build scripts. Fixes only; nothing new.

- Editing: a value typed in one cell is no longer saved into the cell you click next; copying the whole sheet no longer freezes the window; double-clicking the fill handle stops at the end of the neighbouring data; cut then paste keeps formula references; AltGr and Option characters can be typed straight into a cell; filling up or left keeps the filled cells selected; sheet names cannot repeat in another letter case; page setups follow a sheet that is moved or deleted.
- Opening files safely: a sheet name, chart colour or shape colour from an opened workbook can no longer inject markup into the window; script custom functions run only when macros are allowed for the workbook; packed .xlsx and .ods files that unpack to gigabytes, or expand to millions of repeated cells, are refused.
- Saving as .xlsx and .ods: sheet and workbook passwords still work after a save; formulas that name sheets such as 'Filter (2)' keep the name; 1904-system dates open on the right day; text with control characters saves; IMAGE addresses are not fetched when external content is blocked; macro sheets no longer shift other sheets' comments and shapes.
- The engine process: opening a workbook during an import no longer freezes everything; imports and live streams no longer stall other requests; a published CSV link with a huge range answers at once; Delete forever also deletes saved versions; two settings changed at once no longer lose one; Python cells and the scheduled refresh work in the desktop app; the engine stops when the desktop window's process ends.
- Formulas: WEEKDAY return types 12 to 16 are right; EXPAND and MAKEARRAY with enormous sizes give an error instead of ending the engine; REPLACE with a huge count replaces to the end.
- Charts and scripts: waterfall totals match whole words only; very large close values no longer hang a chart; error bars from a column draw on line and scatter charts; overlapping range copies keep their values; VBA loops with an empty body can be stopped, Resume continues inside a loop, array assignment fills only its target, and `\`, Mod and InStrRev follow VBA.
- Panels: comments keep the reply you are typing when someone else comments; Replace moves on from the match it replaced; Escape ends the password prompts; sharing controls report a refused change.
- Scripts and builds: `./formcel` stops both processes on exit; `formcel.bat` starts the window after a first engine build; `build_app --clean` really rebuilds the engines and uses the Python it found; `build_wasm` honours CARGO_TARGET_DIR; the installers carry the licence.

## 0.40.9 · 2026-11-03

- The README follows the Form family layout and ships real screenshots of a workbook, its summary sheet, the Insert ribbon and the template gallery.

## 0.40.8 · 2026-11-03

- The app icon is the unified family icon on the desktop, the web app and the splash, and the browser tab icon is a PNG instead of the old SVG.
- The repository names its owners in `.github/CODEOWNERS`.

## 0.40.7 · 2026-10-31

- The Windows desktop app no longer opens to a blank window on PCs where an installer set the `.js` file type to `text/plain` in the registry: the engine now serves scripts and stylesheets with their real types.

## 0.40.6 · 2026-10-30

- On Windows, `formcel_oc_install.bat` no longer stops when Tesseract is missing; Data from a picture stays optional. A step that does fail (the Python packages, the engine module, npm or the window's engine) now stops the install with an error, and `build_app.bat` with it.
- The macOS app's engine folder is signed with the Developer ID, hardened runtime and a secure timestamp, so the app can be notarized. The app and its engine carry an entitlements file that lets the bundled Python runtime load its own libraries.
- Line endings are fixed in the repository, so Windows checkouts get CRLF batch files and LF everywhere else.

## 0.40.5 · 2026-10-26

- A test opens the built window under a slow network and a slow processor and fails if it shifts, logs an error, or has a request fail or refused; it runs on every change.

## 0.40.4 · 2026-10-26

- Scripts in a workbook (Apps Script, JavaScript cell functions and VBA macros) now run with no access to your files, programs or the network beyond what the workbook offers them. Before this, an Apps Script or cell function could reach outside the workbook, and an onOpen script ran when the workbook opened. Scripts need Node.js 22 or later.
- A test suite checks the engine's guard, formulas, opening and saving .xlsx and .fcel files, and the script runners; it runs on every change.

## 0.40.3 · 2026-10-25

- A web page can no longer reach the engine through an image or a link.

## 0.40.2 · 2026-10-25

- The engine answers only this computer's own FormCel window and agents. A web page open in a browser can no longer import a workbook into your library or read your workbooks.

## 0.40.1 · 2026-10-24

- The copyright holder in LICENSE, NOTICE.md and the README is NodeAgentc, Inc.
- The Home screen credit reads "by nodemode.ai".

## 0.40.0 · 2026-10-23

- Stocks and Currencies data types keep their records in a workbook record store instead of inside each cell. A cell holds only its record id and the label it shows; the card, Insert Data, field formulas such as `=A2.Price`, refresh, and copy and paste all work as before. Cells that share a company or pair share one record, so a refresh updates them together.
- Workbooks saved by earlier versions open as before: the records in their cells move into the store as the workbook loads, and the next save writes the new form (file format version 2).
- Copying a linked cell into another workbook brings its record along. Excel export and import keep the display text, the field formulas and the data type part, which now lists each record once.

## 0.39.6 · 2026-10-23

- Lora, Merriweather, Playfair Display, Raleway and Source Sans 3 ship as their complete original font files instead of subsets, and PDF export embeds them from those files.
- The desktop engine no longer carries psycopg or chardet, and the installers carry LICENSE and NOTICE.md.
- NOTICE.md lists the frozen Python packages, the libraries inside Pillow with the FreeType credit, fontTools and the desktop shell crates under other licences.

## 0.39.5 · 2026-10-23

- The cell style gallery's sections have FormCel's own headings: Status, Inputs and results, Headings and totals, Accent colours and Number styles. Style names are unchanged, so workbooks keep their styles.

## 0.39.4 · 2026-10-23

- The Function conformance template covers every example table: 332 example sheets with 743 cases, up from 67, regenerated by the same generator that leaves out the function pages' descriptions.

## 0.39.3 · 2026-10-23

- The Function conformance template no longer carries the function pages' descriptions: column AE is gone from every example sheet, and the template's description and the Summary note are in FormCel's own words. The Summary still links each function page.

## 0.39.2 · 2026-10-23

- A trademark notice in the README and NOTICE: Microsoft, Excel and Office belong to the Microsoft group of companies, Google Sheets to Google LLC, and FormCel is not affiliated with either.
- The light theme and the File view use the family orange instead of green, and the theme option is called "Light".
- CLAUDE.md carries the trademark, copyright and licence rules for agents.

## 0.39.1 · 2026-10-22

- The repository's GitHub Actions now run basic checks (frontend, backend and scripts) on main, on pull requests and on `compile_vX.Y.Z` branches.
- Releases are built by formcompiler (`nodemode-ai/formcompiler`) and published on its release page as `formcel-vX.Y.Z`.
- There is no change to the app itself.

## 0.39.0 · 2026-10-22

- All 28 Form family themes. Preferences > General > Appearance has a Family theme list; the one you pick is shared with every Form app on this computer, and a theme picked in another Form app now opens here too instead of falling back to Studio.
- The FormCel icon follows the family rule: small icons, the favicon, the title bar, Home, About and the splash show the icon's tile edge to edge instead of a shrunken copy with an empty margin. The maskable web app icon is rebuilt.

## 0.38.0 · 2026-10-22

- Every font: the font box lists 28 bundled typefaces and every font installed on the computer (through the desktop app, the browser, or the engine process for Safari and Firefox), grouped as Theme, Recently used, Bundled, This computer and In this workbook, each name in its own face, with type-to-filter. Cells, shapes and charts draw the real face; fonts a file names but this computer lacks are kept and listed. PDF export embeds the fonts the sheet uses.
- 76 templates in seven categories. 40 are new, ten each in Finance, Sales & marketing, Operations and Personal & education, and the 14 Data & charts templates are rebuilt. Each is a finished workbook: a data sheet with real rows, a dashboard of formulas over it, and charts, sparklines and conditional formatting tied to its cells, so editing the data changes the dashboard. Chart kinds include combo with a secondary axis, waterfall, funnel, Pareto, treemap, sunburst, filled maps, Gantt timeline, org chart, box and whisker, histogram, scatter and bubble with trendlines, gauge, scorecard, radar and 100% stacked.
- The template gallery draws each template's first chart from its own data on the card, names its visuals, and opens a preview with larger charts before you create it.
- Charts: a separate number format for the secondary axis, reference lines on scatter charts linked to cells, error bars from a column, a Gantt timeline with one row per task coloured by phase, bubbles no longer clipped, room for tilted labels.
- The real FormCel logo everywhere: title bar, Home, About, File view, favicon, web app icons and the desktop app icons.
- Fixed: the REST API, Apps Script, Python cells, Power Query from a range and links to other workbooks read formatted numbers as text (for example "$912,200"); they now get numbers.

## 0.37.1 · 2026-10-22

- Fixed: on macOS 27 the engine process stopped at start with "mis-aligned LINKEDIT string pool", so the window showed no workbooks or templates. Release builds of the engine and the desktop app are no longer stripped (rustc before 1.98 strips Mac libraries in a way macOS 27 refuses). `./formcel_oc_install` now rebuilds the engine every time and stops with a clear message if it cannot load it.
- New: `./build_app` (macOS and Linux) and `build_app.bat` (Windows) at the top of the folder build the desktop app start to finish, as in formvis and formdeck: FormCel.app in Applications and a .dmg on macOS, a .deb on Linux, .msi and setup .exe on Windows.

## 0.37.0 · 2026-10-22

- FormCel now opens as a full spreadsheet window in the form family: a rounded splash with a loading bar, then the window appears whole; a 38 px title row with the workbook name, a command search box (Alt+Q), share, account and settings; on Windows and Linux optional custom minimize, maximize and close buttons.
- A ribbon replaces the flat toolbar: File, Home, Insert, Draw, Page Layout, Formulas, Data, Review, View, Automate, Developer and Help, with contextual tabs for tables, PivotTables, charts, shapes, pictures and sparklines. Groups shrink as the window narrows, Ctrl+F1 collapses the ribbon, Alt shows key tips, and the Quick Access Toolbar and Customize the Ribbon can be changed.
- A menu bar (File to Help) in the window, or in the macOS menu bar; a status bar with Ready, Enter, Edit and Point, Sum, Average, Count, Min and Max of the selection, accessibility status, view buttons and the zoom slider; drop a spreadsheet anywhere to open it.
- A File view: New, Open, Info, Save As, Save a Copy, Print with a real page preview, Share, Export, Publish, Close, Account and Options. The grid: 20 px rows, Aptos Narrow 11, a coloured selection, highlighted headers, cancel and enter beside the formula bar, sheet tab arrows and a tab splitter.
- A new Home screen with a greeting, Start from a file, recent workbooks as thumbnails or a list, and new workbook presets.
- Preferences (Ctrl+,) gather Excel's Options: general, formulas, data, proofing, save, language, accessibility, advanced, Customize Ribbon, Quick Access Toolbar, add-ins and the Trust Center with macro settings, trusted locations and an external content switch. Keys and tokens go to the system password store when one is available.
- VBA macros: a Visual Basic Editor (Alt+F11) with Project Explorer, code windows, Properties, Immediate, Locals, Watches, breakpoints and stepping; a Macros dialog (Alt+F8); Record Macro writes VBA; form controls; events and VBA functions in cells. .xlsm files keep their VBA project, open it in the editor and save edits back into vbaProject.bin. Macros are off until you enable them, as in Excel.
- The Data Model: tables, relationships, calculated columns, measures, hierarchies and KPIs in a Data Model window; the seven CUBE functions over it; PivotTables from the model and Convert to Formulas.
- Stocks and Currencies data types with cards, Insert Data and field formulas (=A2.Price, FIELDVALUE); GOOGLEFINANCE and STOCKHISTORY from a market data provider you choose with your own key, and free ECB exchange rates. 438 functions.

## 0.36.0 · 2026-10-22

- Start a workbook by pasting comma or tab separated text or an HTML table, or by dropping a PDF with tables. Check Spelling (F7) with a bundled English word list and your own dictionary.
- Excel's own colours for all 60 built-in table styles; tables without a header row, in the window and in .xlsx; nine more spreadsheet locales with their separators.
- Name Manager, Insert Function, Function Arguments and named LAMBDA functions checked end to end, with sheet-scoped names and LAMBDA names saved in .xlsx; all 18 checks on Microsoft's LAMBDA page pass. Web functions fetch for real; references to other workbooks read files on disk and keep cached values.
- .xlsx: slicers, chart sheets, print areas and titles, pivot charts with field buttons, pictures in cells as Excel stores them, and 100 shapes with fill, line, rotation and text formatting. .ods keeps filters and data validation. .xls brings in conditional formatting, validation, array and table formulas and charts.
- Charts: drag boxes in an org chart to change who reports to whom; annotated timelines; maps of states and provinces.
- Smart chips inside cells with the @ picker; drag and resize timeline cards; buttons on any shape or picture run scripts.
- Solver's Evolutionary engine and Options; ToolPak chart outputs; Analyze Data inserts its PivotTables and charts.
- Power Query as editable text with step undo, dependencies and tables that resize on refresh; PostgreSQL and MySQL queries with parameters; scheduled refresh with or without FormCel open; a better Data from picture; an extensions marketplace with signed packages; the REST API covers names, tables, charts, pivots, rules, validation and filters.
- Apps Script scripts and triggers run in the engine process, also with the window closed; Office Scripts get TypeScript checking and completions; Python cells use pandas and spill DataFrames; add-in functions show their help.
- Fixes found by driving every 0.35.0 feature in the window: scatter charts in .xlsx, undo with a chart selected, sparkline ranges growing, the Scenario PivotTable report, undoing an array delete, Ctrl+Shift+U, the accessibility checker's alt text.
- A last round drove the remaining rows in the window: Power Query tables saved to .xlsx as query tables; IMAGE results stored as Excel in-cell pictures; Python cells share variables top to bottom; streaming custom functions update in the engine process; maps for regions of 230 more countries; a bare table name, unions and point mode in structured references; recorded macros replay cell shifts, charts and sheet changes exactly.

## 0.35.0 · 2026-10-21

- Calculation: Automatic, Automatic except data tables and Manual with F9, Shift+F9 and Ctrl+Alt+F9; iterative calculation with maximum iterations and change, and a circular reference warning when it is off; the R1C1 reference style; Ctrl+Shift+Enter array formulas over a fixed range; the blue spill outline and `#SPILL!` reasons; error checking with green triangles, the smart tag and the Error Checking dialog; references to other workbooks with Edit Links; the engine process calculates on several threads. All of it is saved in .fcel and .xlsx.
- Names and functions: Name Manager with sheet-scoped names and comments, Create from Selection, Apply Names and Paste List; Insert Function and Function Arguments; named LAMBDA functions with import from another workbook; Evaluate Formula Step In and Step Out; XLOOKUP binary search and several-column results; regular expressions with lookaround; CELL and INFO in full; QUERY pivot, format and options; IMPORTFEED and full XPath; IMAGE, ISOMITTED, ISBETWEEN, ISDATE, ISEMAIL and ISURL. 428 functions.
- Charts: every kind is saved in .xlsx, the newer ones (histogram, box and whisker, waterfall, funnel, treemap, sunburst) as chartex parts; stacked and 100% variants; series colours, axis formats, limits, log scale, gridlines, legend position, label formats and fills; trendlines with equation and R squared; error bars; ranked recommended charts with previews; pivot charts with filter buttons; a country map chart.
- Objects: charts, pictures, shapes and text boxes are anchored to cells, follow inserted and deleted rows and columns, and every change is one undo step; shapes, text boxes and alt text are saved in .xlsx; sparkline groups (line, column, win/loss) in .xlsx; pictures in cells; a timeline view of dated rows; dragging page breaks.
- PivotTables and what-if: every Show Values As choice, grouping of dates and numbers, ranked suggestions, real pivot caches in .xlsx; Goal Seek options, Scenario Manager merge and summary PivotTable, data tables kept as TABLE formulas, Solver Sensitivity and Limits reports, the Analysis ToolPak tools, questions in Analyze Data.
- Entry and data tools: Go To with Go To Special, Insert and Delete Cells rewriting references, Series, Auto Outline, row height and column width dialogs, the expandable formula bar, Flash Fill preview, Paste Special in full, the Format Cells number dialog, de-DE and fr-FR formula separators, special formats, copy or move sheets to another workbook, grouped-sheet formatting, document properties; 60 table styles plus custom ones, column types, custom sort lists and sort by colour or icon, date and dynamic filters, filter views per person, slicers with several selections, dropdown chips, consolidate with links, advanced filter with formula criteria.
- Sharing: view, comment and edit links on the local network when you turn sharing on, an activity log of viewers, notifications and an inbox, chat beside the sheet, change history with sorts and inserts, threaded comments and protected ranges in .xlsx, an offline queue that replays saves, and publish and embed options. .xls files bring in formulas and formatting.
- Automation: more Power Query steps and sources, PostgreSQL and MySQL queries, data from a picture through an installed Tesseract, Python cells (off until you turn them on), custom functions computed by the engine process, extension packages, a fuller REST API, assistant chart and pivot proposals and offline data cleaning, and an installable web app.

## 0.34.0 · 2026-10-21

- Functions: 421 in all (was 112). Financial, math and trigonometry, statistical and every distribution, the D database functions, engineering and complex numbers, more text, date, lookup and information functions, REGEXMATCH and friends, QUERY, GROUPBY and PIVOTBY, FORECAST and FORECAST.ETS, LINEST and TREND, SPARKLINE, the web functions and AI. 632 of 669 judged examples on Microsoft's pages give the page's result (CONFORMANCE.md in the planning docs).
- Charts: insert a chart from the selection and edit it (type, range, titles, axes, legend, labels): column, bar, line, area, pie, scatter, combo, histogram, box, waterfall, stock, treemap, sunburst, funnel, gauge, scorecard, radar, org and timeline. Common kinds are saved in .xlsx. Pictures, shapes and text boxes float over the grid.
- PivotTables with Rows, Columns, Values and Filters, summaries, percent of totals, calculated fields, suggested layouts and refresh as the source changes.
- What-if: Goal Seek, Data Table, Scenario Manager, Solver, Forecast Sheet, Descriptive Statistics, Regression and Analyze Data.
- Data tools: remove duplicates, text to columns, trim and cleanup, checkboxes, consolidate, subtotals, advanced filter, Flash Fill (Ctrl+E), filter views, slicers, table column types, grouped sheets, hidden sheets, find and replace (Ctrl+F, Ctrl+H), AutoComplete, personal templates and a zoom slider.
- Review: notes, threaded comments with mentions, sheet, range and workbook protection, hidden formulas, Mark as final, version history, a change log per cell, share and publish links, and live editing between windows on this computer.
- Formula auditing: trace precedents and dependents, Evaluate Formula and the Watch Window.
- Automation: a script editor with a sandboxed workbook API, recorded macros, custom functions, triggers, script buttons, a REST API at /api/v1, data connections and queries, and an assistant that works with a model endpoint you set up.
- Print and access: Page Setup (orientation, paper, margins, print area, titles, scaling, headers and footers, breaks, gridlines) in PDF and .xlsx, web page export, an accessibility checker, light and high-contrast themes, a shortcuts reference, larger text and five spreadsheet locales. A Tauri 2 desktop shell is in `src-tauri/`, not yet built on Windows or macOS.

## 0.33.0 · 2026-10-21

- Tables: the Table button (or Ctrl+T) turns the data around the active cell into a table with a header row, filter buttons and banded rows. Inside a table the same button opens Table design: name, style (eight to choose from), resize, Total row, banded rows and columns, first and last column, filter button, and Convert to range.
- Structured references: `=SUM(DeptSales[Sales Amount])`, `=[@Qty]*[@Price]`, `DeptSales[[#Headers],[Region]]`, `#All`, `#Data`, `#Totals` and column ranges. Renaming the table or a header updates every formula that uses it; Convert to range turns them into cell references.
- Calculated columns: a formula typed into an empty table column fills the whole column, and new rows get it too. Typing just below or beside a table makes it bigger.
- Total row: a list on each total cell gives Sum, Average, Count, Count Numbers, Max, Min, StdDev and Var as SUBTOTAL formulas. New function SUBTOTAL, which leaves out rows a filter hides. 112 functions.
- Tables are saved in .xlsx files and read from them; LibreOffice opens them and computes the totals. In .ods files table formulas are written with plain cell references. Not yet: tables without a header row, Excel's exact style colours, and SUBTOTAL 101 to 111 leaving out rows hidden by hand.

## 0.32.0 · 2026-10-21

- Data validation: the Data validation button opens a dialog with Settings, Input message and Error alert. Allow whole numbers, decimals, a list, dates, times, a text length or a custom formula, between or beyond limits that can be values or formulas such as `=TODAY()+3`.
- Lists: items typed with commas or taken from a range. A cell with a list shows an arrow when selected; the arrow or Alt+Down opens the items.
- An input message shows beside the selected cell. Typing a value that is not allowed brings up the alert: Stop (Retry or Cancel), Warning (Continue? Yes, No or Cancel) or Information (OK or Cancel).
- Rules are saved in .xlsx files and read from them. Clearing cells and pasting are not checked yet, and rules in .ods files are left out with a note.
- New functions: FIND (matching case) and SEARCH (ignoring case, with `?` and `*`). 111 functions.

## 0.31.0 · 2026-10-21

- Filters: Filter on the toolbar, or Ctrl+Shift+L, puts a button on each header of the data around the active cell. A button, or Alt+Down on a header, opens the filter panel: sort by that column, filter by values (with search, Select all and Blanks), by one or two conditions joined by And or Or (equals, begins with, contains, greater than and the rest, with `?` and `*` wildcards), top or bottom N items or percent, above or below average, or by fill or text colour.
- A column with a filter shows a funnel on its button, and the row numbers turn blue. Reapply filter runs it again over changed data and takes in new rows below; Clear filter shows every row and keeps the buttons. Each change is a step to undo.
- Rows a filter hides are kept apart from rows hidden by hand, so Unhide does not undo a filter.
- Filters are saved in .xlsx files (and read from them) as Excel's AutoFilter. PDF leaves out the rows a filter hides; .ods files save those rows hidden. Not yet: date filters, icon filters and filters in .ods files.

## 0.30.0 · 2026-10-21

- Sorting: Sort A to Z and Sort Z to A by the active column from the toolbar, and a Sort dialog for several levels (Then by), a header row and case-sensitive order. With one cell selected, FormCel sorts the block of data around it and guesses whether its first row is a header.
- Whole rows move together, with their formatting, links and formulas; blank cells stay at the end. Sorting is one step to undo.
- Merged cells in the range stop a sort, with a message to unmerge them first.

## 0.29.0 · 2026-10-21

- Conditional formatting now travels in .ods files both ways, in the form LibreOffice uses. Stop If True and reversed icons are not part of that form and are dropped.
- ARRAYFORMULA from Google Sheets, for example `=ARRAYFORMULA(A1:A3+B1:B3)`, so formulas from Sheets work. 109 functions. In .xlsx and .ods files the formula inside it is written instead, since Excel and LibreOffice have no ARRAYFORMULA.

## 0.28.0 · 2026-10-21

- PDF: download this sheet or every sheet as a PDF, laid out on Letter pages with the cells' formatting, merges, conditional formatting colours and data bars. Wide sheets are scaled to fit.
- Passwords: password-protected .xlsx (and .xls) files ask for their password when opened, and Download can save an .xlsx that needs a password to open.
- Formulas: the spilled range operator, `=SUM(A1#)`, refers to everything a formula in A1 spills, and the implicit intersection operator, `=@A1:A10`, picks the value on the formula's own row. Both are kept in .xlsx files.
- Not yet: rotated text, icon sets and pictures in PDFs; page setup (margins, orientation, print areas) comes with Phase 12.

## 0.27.0 · 2026-10-21

- OpenDocument spreadsheets: open and download .ods, with values, formulas, number formats, cell formatting, merges, links, names, column widths and row heights. Files open in LibreOffice with their values.
- Legacy Excel .xls files open with their last saved values, number formats, merges and sizes. Formulas in .xls files come in as values.
- Macros: a .xlsm file's macros are kept, and Download offers .xlsm to save them back. FormCel does not run macros.
- Not yet: conditional formatting in .ods files, fraction and scaled number formats in .ods (written in a simpler form).

## 0.26.0 · 2026-10-21

- Conditional formatting now travels in .xlsx files both ways: every kind FormCel has, with its order and Stop If True.
- Open CSV, TSV and text files from Home. A preview shows the first rows, the separator (comma, semicolon, tab or vertical bar, guessed and changeable) and, for each column, what it holds; set a column to Text to keep values such as 00123 exactly. Formulas in a text file stay text.
- The download button now offers the workbook as .xlsx or the current sheet as .csv or .tsv.
- Fixed: text starting with `=`, such as `'=1+1`, became a formula after the workbook was reopened.

## 0.25.0 · 2026-10-21

- Open Excel workbooks: Open a file on Home, or drop a .xlsx or .xlsm file onto Home. The workbook opens as a new FormCel workbook; the save indicator says if anything was left out, and its tooltip lists what.
- Download as .xlsx, from the end of the toolbar.
- Both ways keep values, formulas, number formats, fonts, fills, borders, alignment, indent, wrap, rotation, cell styles, the theme, merges, links, names, frozen panes, column widths, row heights, hidden and grouped rows and columns, zoom and tab colours. Newer functions such as XLOOKUP, FILTER, LET and LAMBDA are written the way Excel files store them.
- Not yet: conditional formatting, data validation, comments, pictures, charts and pivot tables from a file; names that belong to one sheet; .xls, .ods and CSV.
- Fixed: a formula pointing at the first sheet by its name, such as `=Data!B2`, showed #REF! after reopening a workbook whose first sheet was not called Sheet1.
- Fixed: the version in the top bar had stayed at 0.10.1.

## 0.24.0 · 2026-10-21

- New template, Formatting check (Example projects):
  - 51 number format cases from Microsoft's format pages, each with the page's result, the cell shown with that format, and `TEXT` of the same code. All 51 match.
  - Every cell style setting, the 24 built-in cell styles, a merge, one conditional formatting rule of each kind, and the link examples, each row saying what it should look like.
- Templates can now carry number formats, styles, merges, conditional formatting and links.
- Fixed: a time with a fraction of a second, such as `[ss].00`, lost the fraction when the workbook was saved.
- Fixed: dark text colours from heading and title styles were unreadable on the dark grid; they are now lightened where the cell has no fill.
- Formatting (Phase 3) is complete. Checking against a workbook made in Excel moves to Phase 4, which brings .xlsx import.

## 0.23.0 · 2026-10-21

- Links in cells:
  - HYPERLINK(link_location, [friendly_name]), for example `=HYPERLINK("https://example.com/report","Report")`. 108 functions in all.
  - Typing a web address or an email address makes it a link.
  - Insert link or Edit link with Ctrl+K or right-click: text to display and a web page, an email address, or a place in the workbook such as `#Sheet2!A1`.
  - Selecting a linked cell shows its target with Open, Edit and Remove. Ctrl+click opens it. Remove link keeps the text; Delete removes both.
- Links are blue and underlined, saved with the workbook, undo, and move with inserted and deleted rows and columns.
- Only web, email, ftp and in-workbook links are made; other kinds of address stay plain text.

## 0.22.0 · 2026-10-21

- Conditional formatting, from the new toolbar button:
  - Highlight rules: greater than, less than, between, equal to, text that contains (with `?` and `*` wildcards), a date occurring, and duplicate or unique values.
  - Top and bottom rules: top or bottom N items or N percent, above or below average.
  - Data bars, two- and three-colour scales, and icon sets (3 arrows, traffic lights, flags, symbols, 5 arrows).
  - Formula rules, written for the first cell of the selection, for example `=$B1="Yes"` to format whole rows.
- Manage rules: see every rule on the sheet with where it applies, move rules up and down, turn on Stop If True, delete. When two rules set the same thing the higher one wins.
- Rules update as you type, are saved with the workbook, undo, and move with inserted and deleted rows and columns.
- Not yet: editing a rule after it is made, custom icon cut-offs and bar colours from the window, and references inside rule formulas moving when rows are inserted.

## 0.21.0 · 2026-10-21

- Cell styles: a gallery of 24 built-in styles, from Good, Bad and Neutral to headings, Total, Input and Output, accents and number styles. Applying a style resets the parts of the formatting it covers. Make your own from the selection, choosing which parts it includes (number, alignment, font, border, fill), then update or delete it. Changing a style changes every cell that uses it.
- Themes: FormCel, Slate, Forest, Ember and Mono, each with ten colours and a heading and a body font. Styles that use theme colours, and the default text font, follow the theme. The colour menus show the theme's colours first.
- Paste Special (Ctrl+Alt+V, or right-click): All, Formulas, Values, Formats, Formulas and number formats, Values and number formats, All except borders, Column widths, and Transpose.
- Pasting cells copied in FormCel now pastes their formulas, with relative references moved, instead of the text they showed.
- A leading apostrophe now keeps typed input as text, for example `'007`.
- Fixed: a menu opened from the toolbar lost keyboard focus right after opening, and Escape on a cell started an edit.
- Not yet: Paste Special's math operations and Skip blanks; custom themes.

## 0.20.0 · 2026-10-21

- Merged cells: Merge and center, Merge across, Merge cells and Unmerge cells. As in Excel, only the upper-left value is kept. A merged cell selects, moves and edits as one cell, and merges follow inserted and deleted rows and columns.
- Text rotation: angle counterclockwise or clockwise, rotate text up or down, and vertical text. Rows grow to fit.
- Format painter: copies the formatting of the selection onto the next cells you select. Double-click it to paint several times, and press Escape to stop.
- The fill handle and paste of cells copied in FormCel now carry fonts, colours, borders and number formats, in one undo step.
- Inserted rows and columns take the formatting of the row above or the column to the left.
- Fixed: undoing a row or column delete brought back the values but not their formatting.
- Clear formats now undoes in one step.
- Not yet: named cell styles and workbook themes; the format painter does not copy merges.

## 0.19.0 · 2026-10-21

- Cell styles from the toolbar: font and size, bold, italic, underline, strikethrough, text colour, fill colour, borders, left, center and right alignment, top, middle and bottom alignment, indent, wrap text, and Clear formats.
- Borders: all, outside, inside, top, bottom, left, right or none, in thin, medium, thick, dashed, dotted or double lines. Outside borders undo in one step.
- Excel's shortcuts: Ctrl+B, Ctrl+I, Ctrl+U and Ctrl+5 (also Ctrl+2, 3, 4) turn bold, italic, underline and strikethrough on or off; Ctrl+Shift+& draws an outline border and Ctrl+Shift+_ removes borders.
- Text now sits at the bottom of its cell, as in Excel, and long text spills into empty cells beside it.
- Rows grow to fit wrapped text and larger fonts.
- Colours in number format codes, such as `[Red]` or `[Blue]`, now show.
- Styles are saved in the workbook, undo and redo, and move with inserted and deleted rows and columns.
- Not yet: merged cells, rotation, cell styles, themes and the format painter; copying, filling and pasting do not carry styles yet.

## 0.18.0 · 2026-10-21

- Number formats per cell. The new Number format button lists General, Number, Currency, Accounting, Percent, Scientific, Fraction, Short date, Day month year, Long date, Time, Time with seconds and Text, and Custom format takes any format code.
- Excel's shortcuts: Ctrl+Shift+~ General, ! Number, @ Time, # Date, $ Currency, % Percent, ^ Scientific.
- Increase and decrease decimal places, from the toolbar.
- Formats are saved in the workbook, undo and redo, and move with inserted and deleted rows and columns. Formatting whole columns or the whole sheet covers the used range.
- The cell and the formula bar keep what you typed: 0.256 under Percent shows 26% in the cell and 25.6% in the bar. Under Text, `007` stays `007`.
- Numbers now align right because they are numbers, not because their text looks like one.
- Not yet: colours from a format code such as `[Red]`. They arrive with font and fill colours.

## 0.17.0 · 2026-10-21

- Phase 2 (formula engine) is closed; Phase 3 (formatting) begins.
- Number format codes: the engine reads Excel's format codes. That covers sections for positive, negative, zero and text values, colours and conditions, digit placeholders, thousands separators and scaling, percent, scientific, fractions, dates, times and elapsed time, and quoted text.
- TEXT shows a value in any of those codes, for example `=TEXT(1234.567,"$#,##0.00")` gives $1,234.57 and `=TEXT(4.34,"# ?/?")` gives 4 1/3. 107 functions in all.
- The Function conformance template now matches Microsoft's pages in all 186 compared cases.
- Not yet: giving a cell a format code from the window. That is the next step.

## 0.16.0 · 2026-10-21

- New template, Function conformance: every example table on Microsoft's function pages for FormCel's functions. Each sheet holds the page's data, each formula, the page's result and a live TRUE/FALSE check, and a Summary sheet totals them. 181 of the 186 compared cases match. The 5 others need TEXT, and the cases not compared say why.
- New: ERROR.TYPE and EXACT (106 functions in all).
- Templates can carry workbook names, and a template whose first rows hold formulas shows computed values in its Home preview.
- Phase 2 exit check: one edit among 100,000 formulas recalculates in 3 to 10 ms in the window. A 100,000-step chain still takes 300 to 360 ms. The items still open are moved to later phases in the plan.

## 0.15.0 · 2026-10-21

- Array shaping: VSTACK and HSTACK, TOCOL and TOROW, TAKE and DROP, CHOOSECOLS and CHOOSEROWS, WRAPROWS and WRAPCOLS, and EXPAND. All spill, and gaps are padded with `#N/A` unless you give a pad value.
- TEXTSPLIT splits text into columns and rows at one or more delimiters, for example `=TEXTSPLIT(A1,",",";")`.
- 104 functions in all, and all of them are in autocomplete.
- Fixed: autocomplete missed letters typed very quickly right after moving to a cell, and Tab then committed the cell instead of inserting the function.
- The Microsoft pages for these functions show results only as pictures. All 44 of their examples were run on the pages' own data and checked against each example's description: 41 agree, and 3 contradict their own page.

## 0.14.0 · 2026-10-21

- Formula autocomplete: typing a formula lists the matching functions and workbook names, in the cell and in the formula bar. Up and Down choose, Tab inserts (with the opening bracket for a function), Escape closes the list, and Alt+Down turns it on or off.
- Argument help: inside a function, a tip shows its arguments with the current one highlighted, and what the function does.
- `docs/functions.json` lists all 92 functions with their arguments, a one-line summary, and whether Microsoft's and Google's function lists include each (all are on Microsoft's; SORTBY and XMATCH are not on Google's list as fetched).

## 0.13.0 · 2026-10-21

- FILTER, SORT, SORTBY and UNIQUE: results spill and can be nested, as in `=SORT(FILTER(A2:C99,B2:B99>3),2,-1)`. FILTER shows `#CALC!` when nothing matches, unless it is given a value for that case.
- LAMBDA helpers: MAP, REDUCE, SCAN, BYROW, BYCOL and MAKEARRAY, as in `=MAKEARRAY(3,3,LAMBDA(r,c,r*c))`.
- New: SUMSQ (92 functions in all).
- `r` and `c` now work as LET and LAMBDA parameter names (0.12.0 refused them). They are still not allowed as workbook names.
- Typing a table: after moving right with Tab, Enter goes to the next row in the column where you started.
- Conformance with Microsoft's function pages: 176 pass, and the same 5 still need TEXT. The pages for the ten new functions show their results only as pictures, so 29 cases for them were worked by hand and all pass.

## 0.12.0 · 2026-10-21

- Names: select cells, type a name in the Name Box and press Enter. Formulas can then use it (`=SUM(Sales)`), typing it in the Name Box jumps back to it, and the box shows the name whenever that range is selected. Names are saved with the workbook and follow inserted and deleted rows and renamed sheets. A name starts with a letter, underscore or backslash, has no spaces, and is not a cell address; the Name Box says why when one is refused.
- LET gives names to values inside one formula: `=LET(x,2,y,3,x*y)`.
- LAMBDA makes your own functions: `=LAMBDA(n,n+1)(41)` calls one straight away, and a LAMBDA saved as a name is called like a built-in function, recursion included. An uncalled LAMBDA shows `#CALC!`, the wrong number of arguments `#VALUE!`.
- New: SUBSTITUTE (81 functions in all).
- Conformance with Microsoft's function pages, now including LET, LAMBDA, SEQUENCE, TRANSPOSE and SUBSTITUTE, with the LAMBDA page's Name Manager definitions entered as the page gives them: 175 pass. The 5 that fail are one example that needs TEXT, which waits for number formats.

## 0.11.0 · 2026-10-21

- Dynamic arrays: a formula whose result is several cells (`=A1:A3*10`, `=SEQUENCE(4,2)`, `=TRANSPOSE(A1:C1)`) fills the cells to its right and below. If one of them is in use the formula shows `#SPILL!`; clearing that cell lets it spill again. Spilled cells are not saved as values and their formula bar is empty.
- Array constants such as `{1,2;3,4}`, usable in lookups (`=HLOOKUP(3,{1,2,3;"a","b","c"},2,TRUE)`) and arithmetic.
- INDEX takes row or column 0 for a whole column or row, a list of areas with an area number (`=INDEX((A1:C6,A8:C11),2,2,2)`), and INDEX, CHOOSE and IF can end a range (`=SUM(B2:INDEX(A2:C6,5,2))`).
- New: SEQUENCE, TRANSPOSE (78 functions in all).
- Conformance with Microsoft's function pages: all 159 runnable cases pass; 2 are inconsistent on the page itself, 9 depend on the day they run, 5 have their data only in a picture.

## 0.10.1 · 2026-10-21

- DATEVALUE and TIMEVALUE return plain serial numbers, as Microsoft's pages show (they were shown as a date and a time).
- A day and month without a year (`5-Jul`) is read as a date in the current year.
- Conformance, now including the 16 date and time pages: 153 pass, 6 need unbuilt features, 2 are inconsistent on the page itself, 9 depend on the day they run (TODAY and NOW), 5 have their data only in a picture.

## 0.10.0 · 2026-10-21

- Dates and times: type `2026-10-21`, `10/21/2026`, `12/8/08`, `October 21, 2026`, `21-Oct-2026`, `13:45`, `1:30 PM` or a date with a time, and the cell holds a date serial (Excel's 1900 system) shown as a date or time. Date arithmetic works (`=A1+30`).
- Currency and percent keep their look: `$1,234.50` and `15%` show as typed while holding numbers. Formulas pick up a date, time or currency look from what they compute.
- 16 date and time functions: DATE, YEAR, MONTH, DAY, HOUR, MINUTE, SECOND, WEEKDAY, TODAY, NOW, TIME, DATEVALUE, TIMEVALUE, EDATE, EOMONTH, DAYS (76 functions in all). TODAY and NOW follow the computer's local clock and update on every change.
- The fill handle continues m/d/yyyy dates; dates, times, currency and percent line up on the right.
- Conformance with Microsoft's function pages: 125 pass (the date cases now run), 6 still need unbuilt features, 1 case is inconsistent on the page itself, 5 have their data only in a picture.

## 0.9.0 · 2026-10-21

- Conformance with Microsoft's function pages: every example table on the page of each function FormCel has was run through the engine as published. 123 cases pass; the 6 that fail need array constants, references returned by functions, multi-area references or INDEX with row 0, all still to come; 8 are skipped (dates, or data only in a picture). The report is in the planning sidecar.
- Typing `$1,234.50`, `-$5` or `50%` stores a number (1234.5, -5, 0.5); typing an error such as `#N/A` stores that error. (0.10.0 shows the `$` and `%` again.)
- New: ISNA, ISERR, ISLOGICAL, ISREF, ISNONTEXT (60 functions in all).

## 0.8.0 · 2026-10-21

- Faster recalculation: the engine keeps its dependency graph between edits. Changing one value in a sheet of 100,000 formulas recalculates in 2.5 to 7 ms in the window (it took about 45 ms before). A single 100,000-step chain still takes about 300 ms.
- Functions with criteria: SUMIF, SUMIFS, COUNTIF, COUNTIFS, AVERAGEIF, AVERAGEIFS, with `<`, `>`, `<=`, `>=`, `<>`, `=`, the wildcards `*` and `?` and `~` to escape them.
- Lookups: VLOOKUP, HLOOKUP, INDEX, MATCH, XLOOKUP (with if-not-found, match mode and search mode) and XMATCH.
- IFS, SWITCH and CHOOSE. 55 functions in all.

## 0.7.0 · 2026-10-21

- Formulas (Phase 2, first slice): type `=` to enter a formula. References to cells, ranges, whole columns and rows, other sheets (`Sheet2!A1`, `'My sheet'!A1:B4`), `$` anchors, the operators `+ - * / ^ & = <> < > <= >= %`, and 40 functions: IF, IFERROR, IFNA, SUM, PRODUCT, AVERAGE, MIN, MAX, COUNT, COUNTA, COUNTBLANK, AND, OR, XOR, NOT, TRUE, FALSE, ABS, INT, SQRT, POWER, MOD, PI, ROUND, ROUNDUP, ROUNDDOWN, LEN, UPPER, LOWER, TRIM, LEFT, RIGHT, MID, CONCAT, CONCATENATE, ISBLANK, ISNUMBER, ISTEXT, ISERROR, NA.
- Dependent cells recalculate after every edit, undo and redo; circular references show `#REF!`; errors show as `#DIV/0!`, `#VALUE!`, `#REF!`, `#NAME?`, `#N/A`, `#NUM!`, `#ERROR!`.
- Inserting and deleting rows and columns adjusts references on every sheet (deleted ones become `#REF!`, and undo restores them); renaming a sheet updates references to it.
- The fill handle copies formulas with their relative references moved.
- The formula bar and the cell editor show the formula; the cell shows its result. Numbers display to 15 significant digits.
- Workbooks save formulas as typed and recalculate on open.
- Tracker: five more Phase 2 cells checked against vendor pages (R1C1 in Sheets, recalculation mode, autocomplete in both, named ranges in Sheets).

## 0.6.0 · 2026-10-21

- Split panes: the toolbar's split button divides the sheet above and left of the active cell into two or four panes. Panes scroll on their own (side-by-side panes share their rows, stacked panes share their columns), the wheel scrolls the pane under the pointer, and keys move in the pane last clicked. Drag a split bar to move it, double-click it or press the button again to remove the split. Split and freeze turn each other off. The split is saved with the sheet.
- Each pane, and each frozen band, keeps its own window of cells, so panes far apart on a large sheet show their data without reloading each other's.
- Fixed: after jumping to a far cell (Name Box, Go To, Ctrl+End) the formula bar could stay empty until you moved again; it now fills in when the cells arrive.
- Phase 1 is complete: its exit check (a workbook from Home, 10,000 typed values, the last cell XFD1048576, row 1 frozen, reopened from Recent with everything there; 1,000,000 filled rows scrolling at a 16.7 ms p95 frame with the CPU slowed 4x) passes.

## 0.5.0 · 2026-10-21

- The form family app icon (the owner's artwork): a dark glass sheet with spectrum-gradient cells and a selected cell with its fill handle, as the window's icon.
- Outline groups: group and ungroup rows or columns (Alt+Shift+Right and Left, or the header menu), up to 7 levels. A gutter shows each group's bracket with a button to collapse or expand it, and numbered buttons show one level at a time. Groups move with inserted and deleted rows and are saved with the sheet.
- Fixed: clicking soon after typing could put the typed values in the clicked cells, because clicks did not wait for keys still being processed.
- Fixed: an undo that switched to another sheet reset that sheet's column widths, hidden rows and columns, frozen panes and zoom.
- Fixed: shift-clicking a row header scrolled the sheet out to column XFD.

## 0.4.0 · 2026-10-21

- Insert and delete rows and columns (Ctrl+Plus, Ctrl+Minus, or the header menu); cells, sizes and hidden marks move with them, and each is one undo step in the window and the engine process alike.
- Hide and unhide rows and columns (Ctrl+9, Ctrl+0, Shift to unhide); arrow keys skip hidden ones.
- Fill handle: drag to fill down or across, double-click to fill down to the end of the neighbouring data. Copies single numbers, continues number and date steps, weekday, month and quarter names, and text ending in a number.
- Zoom from 50% to 200% in the bottom bar or with Ctrl+wheel.
- Go To: F5 and Ctrl+G put the cursor in the Name Box.
- Sheet tabs: double-click to rename; a menu to rename, move left or right, pick a colour and delete (with a second click to confirm).
- Right-click menus on cells, row headers and column headers.
- Each sheet's sizes, hidden rows and columns, frozen panes, zoom and tab colour are saved in the `.fcel` file and restored on open.
- Fixed: the engine process could stop answering after its first request on a second thread (the Rust module refused cross-thread use and aborted the process).

## 0.3.0 · 2026-10-21

- Home screen after formdeck: Start (greeting, Blank workbook, the four most recent workbooks, eight templates), Recent, Templates with category chips and search, and Trash with restore and a two-click delete. Every card shows a thumbnail of its first sheet.
- Workbooks save to `~/FormCel/Workbooks` as `.fcel` files (a zip holding `workbook.json`) as you type, through the Python build of the engine; the top bar shows Saving, Saved or Not saved. The workbook name is editable in the top bar.
- Several sheets per workbook: tabs to switch, a button to add one; undo across sheets returns to the sheet it changed.
- 34 templates: six spreadsheets made for FormCel (monthly budget, invoice, a 360-payment loan schedule, weekly schedule, task tracker, gradebook) and form.md's 14 Data and charts and 14 Example projects templates with their rows (84 sheets, 2,451 rows), exported from form.md 0.46.0.
- Engine: load without an undo step, add and rename sheets, list sheet names, read every cell of a sheet.
- `/api/workbooks`, `/api/trash`, `/api/templates` and `/api/commands` (the window publishes its 10 commands).

## 0.2.0 · 2026-10-21

- Engine: a chunked cell store (32 by 32 blocks), undo and redo of up to 500 steps, batched edits as one step, viewport reads, the used range, and Ctrl+arrow data-edge jumps with Excel's rules, in the WebAssembly and Python builds alike.
- Window: a canvas grid over the full 1,048,576 by 16,384 sheet with row and column headers, cell, range, row, column and whole-sheet selection, keyboard navigation, typing and F2 editing with Alt+Enter line breaks, the Name Box, a formula bar, undo and redo, clear, copy, cut and paste of tab-separated text, column and row resizing with column autofit, and freeze panes. Keys are handled in order, so fast typing never lands in the wrong cell.
- Scrolling 1,000,000 filled rows holds a 16.7 ms p95 frame at 4x CPU throttling.

## 0.1.0 · 2026-10-21

- Scaffold (DEV_PLAN Phase 0): Rust engine core with a WebAssembly build for the window and a Python build for the engine process; FastAPI engine process on 127.0.0.1:8199 with health and version routes; TypeScript and Vite window on localhost:5199 with the family theme boot, the engine in a Web Worker and an engine status check; install and boot scripts for macOS, Linux and Windows.
