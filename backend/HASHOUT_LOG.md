# HASHOUT_LOG · backend · formcel

Living log of comment content and rationale for the engine process. Source stays comment-free; it lives here.

Current build version: v0.53.2
Last updated: 2026-11-13 · v0.43.0 has no change in the engine process; `scripts/demo-record.py` records the three demo workbooks for the browser demo pages (frontend log) and CI's sparkle step also reads `demo`, `demos` and `.js` files. Before: 2026-11-13 · v0.42.0: the agent bridge, MCP, terminals and Claude Code, the agent kit and demos (entries below). Before: 2026-11-13 · v0.41.1 has no change in the engine process; `setup/build_frontend` now always runs `engine/build_wasm` (removed: `[ -f public/engine/formcel.wasm ] || ../engine/build_wasm`), so a plain build after a Rust change no longer ships the old window engine, and the Python wheel takes the workspace version. The engine and frontend logs carry the rest. Before: 2026-11-12 · the v0.41.0 review fixes (entries below). Before: 2026-10-31 · .js, .mjs and .css keep their types on Windows (app/main.py). Before: 2026-10-30 · the Windows install stops on a failed step and never on a missing Tesseract. Before: 2026-10-26 · scripts run with no file, process or network reach (FB-043), and the test suite. Before: LocalGuard refuses cross-site requests that carry no Origin (FB-035). Before: only this computer's own window and agents reach the engine (FB-030), and full fonts in PDF export, freeze exclusions

## v0.53.2 · review fixes (2026-12-25)

- services/csvio.py · decimal commas are detected only for semicolon files, and any point-decimal value turns it off.
- services/agent_lookup.py 1.2.2 · the PATH lookup and shell tabs get the environment without the app's bundled libraries and AppImage variables.
- setup/build_app · removed the skip branch and its line "already installed; ./formcel_oc_install rebuilds it".
- engine_main.py · the server waits one second for open connections on quit. Unpacked folders left by earlier versions are not swept: a sweep by name would also reach other programs' folders.
- engine_main.py :: `last_port` · the port of the last desktop start is tried first, and pages are sent with `no-cache`.
- services/store.py · `numberForms` marks files written by this reading of numbers; `kept` lists formulas and numbers in Text cells; `calc_command` tells other windows when arrays changed.
- services/quotes/net.py · a request that sends a key in a header does not follow a redirect.

## v0.53.0 · the Windows start, and MCP without a window (2026-12-21)

- engine_start.py :: `own_stdin`, called by `prepare` · it moves stdin to a private descriptor and gives 0 the null device before anything loads. On Windows the C runtime locks descriptor 0 while a read waits; NumPy's OpenBLAS (its Fortran runtime looks at stdin as it loads), or a program that inherits the pipe, then waits for ever. This, not WMI, is what stopped FormWav 2.48.5: no report has shown the WMI hang described below, so that part is a precaution. GFORTRAN_STDIN_UNIT=-1 is set with `os.putenv`, so programs given a copy of `os.environ` do not get it. Checked on Linux with a shim that adds Windows' lock; not run on Windows.
- engine_start.py (new, the family's file) :: `no_wmi`, `prepare`, `check`, `watch_start`; engine_main.py :: `main`, `serve` · Python 3.12's `platform` module asks WMI for the machine with no time limit, and on a PC whose WMI never answers the engine hung before it served (FormWav 2.48.5 had the report). `prepare()` is the first call in `main()`, before any app import, and makes that question fail at once. `watch_start` logs the place the start stands at after 30 seconds.
- setup/freeze_backend, freeze_backend.bat; src-tauri/tauri.windows.conf.json (new) · on Windows the engine is a one-folder build (`--contents-directory formcel-engine-files`): a one-file engine unpacked itself into %TEMP% at every start, and antivirus could hold it past the window's 90 seconds. The program stays the sidecar and its folder is a resource beside it. The self check runs in dist-engine, where the folder is beside the program. The bash freeze does the same, since Tauri now needs that folder in every Windows build. Linux and macOS packaging are unchanged.
- engine_mcp.py (new, the family's file); engine_main.py :: `mcp`, `app_env`; setup/mcp_stdio.py :: `answering`; setup/agents.py :: `launch` · the packaged engine had no MCP entry. `run mcp`, `mcp` and `--mcp` now ask the running app, answer `initialize` and the lists in the engine's own process when none runs (no lock, nothing written to the data folder), and open the app for a tool call. The address is read again for each message, since the app's port changes between starts. `answering` checks that the program at the address says it is formcel, so another program there never gets the agent key. From an AppImage the app opened is the AppImage file itself (`beside`): a window started from inside the mount would lose its files when the MCP server leaves. agents/manifest.json names the program and its words under `mcp.launch`.
- key_index.py (new, the family's file); services/keys.py :: `summary`, `where`, `get`, `put`; services/providers.py :: `public`; services/aiclient.py :: `api_token_state` · opening Preferences read every key from the system password store only to say "saved, ends in 1234", so macOS and some Linux desktops asked for the password there. `keys.json` in the data folder now holds which keys are saved and their last four characters, never a key (0600), and a key is read only when something uses it. Keys saved before this version are listed once by name, with no last four until their next use. A refusal by the password store is no longer seen in Preferences but where the key is used, and the REST guard still answers 401 when it cannot read its token.
- services/appsettings.py :: `SWITCHES`, `dock_tour_seen`; routers/settings_app.py · whether the dock's tour was seen, kept here because the window's own storage follows the engine's port in a browser.

## v0.50.0 · the FormAI suite release: Grok, install buttons, finder 1.2.0, Windows launch (2026-12-11)

- services/agent_lookup.py · the family's finder is now 1.2.0, copied whole (SHA-256 `83cce4f6826747d70ade7f0340e69602187ca27b8e386e0f913ac06b5bfd911b`). New in 1.2.0: Grok (`grok`, xAI's Grok Build) as the fifth program with its install lines and folders (`~/.grok/bin`, `%USERPROFILE%\.grok\bin`, `%LOCALAPPDATA%\Programs\grok`); Cursor's Windows install line in PowerShell; `install_argv`, the words that run an install line in a terminal tab (PowerShell on Windows, the login shell elsewhere); `short_name`, and `start_argv` retrying with the 8.3 short names of spaced words when the program path and another word both hold a space.
- setup/agents.py :: `LOOKUP_HASHES` · gains 1.2.0 and keeps 1.1.0; `agents check` still fails on an edited copy. tests/test_agent_lookup_windows.py checks the entry for the running version and that 1.1.0 stays. Its spaced-path refusals use made-up paths that do not exist, so `short_name` leaves them as they are and they are refused on Windows too.
- services/agent_programs.py :: `PROGRAMS`, `TABS`, `OWN_FOLDER`, `_mcp_file`, `_entry`; services/claude_code.py :: `OVERRIDES`; services/terminal.py :: `restart`; routers/terminal.py :: `AgentBody` · Grok is the fifth program: status, `POST /api/terminal/agent` kind `grok`, restart, `FORMCEL_GROK_BIN`. Grok Build reads a project `.mcp.json` the way Claude Code does, so a Grok tab works in its own folder `<data>/agent-tabs/grok` (as Antigravity's does) and its `.mcp.json` holds `formcel_tab` as `{"type": "http", "url", "headers": {x-formcel-inapp: <the tab's token>}}` while the tab is open, 0600, written whole and renamed, other entries kept, removed on close only when it still holds this tab's token. Antigravity keeps `.agents/mcp_config.json` with `serverUrl`. `./formcel agents install` stays with the four programs whose user-wide MCP files are documented. setup/notices_texts.py names Grok among the dock's programs.
- services/claude_code.py :: `own_file`, `forget_files`, `FILES`, `beside`, `BESIDE`, `launch`, `type_when_ready`, `PASTE`, `inapp_mcp_file`, `terminal_words`, `open_terminal`, `start` · no word FormCel makes for Claude Code is refused or changed by cmd.exe on Windows (after formpdf 0.69.0). The connection settings were inline JSON on the command line (`--mcp-config {...}`) for both a Claude Code tab and Chat; they are now always a private file (0600, `<data>/agent-files/`, created with O_EXCL) whose path is passed, holding the `${FORMCEL_INAPP_TOKEN}` placeholder (the token stays in the child's environment). `launch` tries the words as they are; on Windows, when the finder refuses them, the note goes into a file named by `--append-system-prompt-file`; when that is still refused (a spaced data folder whose short name is not available), both files are copied into `.formcel-tab/` in the working folder and passed by their relative paths; when it is still refused and there is a first message, the tab starts without it and `type_when_ready` types it as a bracketed paste once the tab's output has been still for 1.5 seconds (at most 45). The finder's own short-name retry covers spaced program paths. A message sent to a Claude Code tab that already runs is typed as a bracketed paste too, so a message of several lines arrives whole. Every file goes when its tab closes (`on_close`), when the start fails, or when Chat stops or starts again.
- services/agent_programs.py :: `tab_command`, `tab_argv` · Codex's two `-c` overrides carry quotes and braces. When the finder refuses them on Windows (a `codex.cmd` that is not an npm, pnpm or bun shim), they are passed in the plain form Codex also reads, with no quote or brace: `mcp_servers.formcel_tab.url=http://127.0.0.1:<port>/mcp` (a value that is not TOML is read as text) and the dotted key `mcp_servers.formcel_tab.env_http_headers.x-formcel-inapp=FORMCEL_INAPP_TOKEN`. Cursor, Antigravity and Grok start with no words of FormCel's.
- services/terminal.py :: `login_shell` · on Windows a shell tab starts `COMSPEC` when it names a file, else PowerShell (`powershell.exe`, then `pwsh.exe`, with `-NoLogo`), else `cmd.exe`; before, a `COMSPEC` that named nothing made the tab fail. No word of FormCel's goes to the shell, and the folder (which may hold spaces) is the process's working folder given to ConPTY, never a word on a command line, so cmd.exe parses nothing FormCel made.
- routers/mcp.py :: `InstallBody`, `agent_install`; services/agent_programs.py :: `TITLES`, `install_tab`, `_forget_when_done`; services/terminal.py :: `open_session` (`banner`) · `POST /api/agents/install {kind, cols, rows}` (window key and local origin, like every terminal route) opens a shell tab titled "Install <Program>" in the home folder running `agent_lookup.install_argv(kind)`: PowerShell with `-Command <line>` on Windows (an .exe, so cmd.exe reads nothing), the login shell with `-l -c <line>` elsewhere. The line itself is kept in the tab's scrollback before the program starts, so it shows above the output. A kind with no line for this system is refused with 404, an unknown kind with 422; a second click while that install tab runs returns the same tab. When the tab ends, the finder's and both status caches are dropped so the dock's next status sees the new program. Seen with a stand-in line on Linux; the makers' installers were not run.

## Unreleased · the family MCP standard: window claim code, agent key, guarded reads, per-call consent (2026-12-09)

- window_key.py :: `CLAIM_ENV`, `CLAIM_CODE`, `claim`, `code_matches`, `claim_printable`, `announce`, `restore`, `SESSION_FILE`; main.py :: `claim_window_key` · no route hands the window key to the first caller any more. Packaged, the shell still reads `formcel-window-key: KEY` from stdout and the claim route answers 404. From source, `./formcel` makes a claim code only when its stdout and stderr are a terminal, exports `FORMCEL_WINDOW_CLAIM_CODE` and `FORMCEL_WINDOW_URL` and prints `<url>/#claim=<code>`; the engine pops the code out of its environment at import so terminals, tabs and scripts it starts never inherit it. `POST /api/window/key {code}` answers 404 while unclaimed unless the engine's stderr is a terminal (or `FORMCEL_WINDOW_CLAIM_PRINT=1`, tests), 403 for a missing or wrong code, 409 for a second valid claim. Codes and keys are compared as SHA-256 digests with `hmac.compare_digest`. A claim is recorded in `window-session.json` (0600) and `restore` takes it back after `uvicorn --reload`, so a reload neither breaks the window nor reopens the claim. The record holds the key digest and an HMAC-SHA256 over it keyed by the claim code (`_record_mac`), never a digest of the code; the launcher keeps the code across a reload and the file never has it, so a record written by anything else does not verify. `restore` reads the record only when the engine was given a claim code and the file is a regular file, owned by this user, mode 0600 (`_private_file`); `_save` writes nothing without a claim code. On Windows the engine console is a terminal, so the engine prints its own claim line.
- window_key.py :: `WindowKeyGuard`, `caller`, `OPEN`, `AGENT_PATHS`, `AGENT_READS`, `REST`, `is_guarded` · deny by default. Every `/api/` request needs the window key header, GETs included, except `OPEN` (`/api/window/key`, `/api/health`, `/api/version`, `/api/docs`, `/api/openapi.json`, which carry no data). `/mcp` takes the agent key (`Authorization: Bearer`) or an agent tab's token and answers 403, never 401 (a 401 starts an OAuth flow in MCP clients). The agent key also reads `GET /api/commands` (the CLI's list and describe) and nothing else. `/api/v1/` passes to its own bearer check while a REST token is set; with no token it answers only the window (before, any local program could read every workbook through it). Every other write still needs the window header, whatever its path. The caller is recorded as `scope["formcel_caller"]`. LocalGuard is now outermost.
- window_key.py :: `sign`, `ticket_valid`, `TICKET_READS`, `TICKET_PARAM`; main.py :: `window_ticket` · elements that cannot send a header (the download link, the collaboration EventSource) carry a signed ticket `?wt=<expiry>.<mac>`: HMAC-SHA256 over the exact path, the expiry and the sorted query without `wt` (`canonical_query`), with a per-process secret, at most 120 s, only for the export and events routes, issued by `POST /api/window/ticket {path, query}` to the window. A non-ASCII ticket is a 403, and the access log shows `wt=-` (`HideTickets`). No cookie: a localhost cookie reaches every port.
- agent_key.py · copied from the family kit: a fresh token per engine run in `<data>/mcp-agent.key` (0600, written whole and renamed), only its digest in memory; `withdraw` at shutdown removes the file only when it still holds this run's token.
- routers/mcp.py :: `_tool`, `HINTS`, `_bad_args`, `text_result` · every tool is declared through `_tool`, which takes the four hints as required keyword booleans and refuses a non-bool, read-only plus destructive, a missing title or a title equal to the name, and a required key that is not a property. Schemas have `additionalProperties: false`; an unknown, missing or wrong-typed argument is a tool error that names what the tool takes. `run_command` is destructive and open-world (commands run scripts, macros and Python handlers and fetch web data). Results that are data also carry `structuredContent`.
- routers/mcp.py :: `consent`, `question`, `_describe_args`, `_shown`, `_ask_name`, `NO_ALWAYS`, `ALWAYS_TOOLS`, `_declined`, `MAX_WAITING`, `ASK_ARGS_MAX` · consent is per call and per tool. The question names the command and shows every param in full (JSON, sorted), with characters in Unicode categories Cc, Cf, Zl, Zp, Co, Cs and Cn written as `\u{XXXX}`; a param whose name `is_secret_name` matches (split on `_`, `-` and camelCase; a secret word, or api, access, secret, private or signing followed by key) shows as a short SHA-256 fingerprint of its whole value. A question longer than 20,000 characters is refused, never cut. `run_command` is in `NO_ALWAYS`: it offers Deny and Allow once, and an always answer counts once; it never sets the saved Allow outside agents switch (before, always turned every outside agent on for good). The agent is shown as `Outside agent: <name>` (NFKC, escaped, 60 characters), so a client that calls itself the tab's name is still labelled outside. 90 s wait, at most 4 questions waiting, a no cools that tool down for 120 s. The saved Allow outside agents switch never skips the question for a tool in `NO_ALWAYS`; it still covers the other tools, and `list_commands` and `describe_command` never ask, so today it changes nothing an outside agent can do. The cool-down text names the switch only for tools it covers. Preferences, Trust Center says each command asks whether the switch is on or off.
- routers/mcp.py :: `_param_refusal`, `_path_values`, `DRIVE`; routers/commands.py :: `CommandIn.params`, `CommandIn.paths`, `agent_params` · commands declare the params they read and which of them are paths. An agent may send only declared params that are not paths (a command that declares none takes none), so a path under any other name is refused; as a second line, any string (or key) that is absolute, starts with `~`, has a `..` part, a drive letter or starts with `file:`, `data:`, `pipe:`, `concat:` or `subfile,` is refused. Database commands then use the workbook's own database and `report.run` makes the FormTxt document without writing a file.
- routers/queries.py :: `formtxt_headers`, `FORMTXT_KEY_FILE` · FormTxt's report route now needs FormTxt's agent key, so FormCel reads it from FormTxt's data folder (`FORMTXT_DATA_DIR`, default `~/FormTxt`) on each report.
- setup/mcp_stdio.py :: `agent_key`, `agent_headers`; setup/catalogue.py; setup/agents.py :: `declared_tool` · the bridge and the CLI read the agent key file on every request; the manifest reader reads `_tool` calls.
- tests/test_mcp_standard.py · the standard's tests. On origin/main 22 fail and 1 errors, 2 pass by design (stdout mode has no claim route; no window is refused), and 3 hang there (the long-argument and path refusals reach a question or a run that never answers) and were deselected for that proof.

## Unreleased · the family's finder 1.1.0, and the full third-party licence texts (2026-11-29)

- services/agent_lookup.py · the family's finder is now its version 1.1.0, copied whole and unchanged from FormVis (`backend/app/services/agent_lookup.py`, SHA-256 `313fcd40541199c920314516026a0b225aeb4915e9a5dc26bf51d1ba05f1da8e`). It replaces 1.0.2. What 1.1.0 changes: `plain_name` and `batch_file` read a program name the way Windows opens it (any letter case, trailing dots or spaces, a `::$DATA` stream name); `shim_target` follows npm, pnpm (which sets `NODE_PATH`, allowed but not carried over) and bun shims, and only when every script line names the same runner; when cmd.exe is still used, `cmd_safe` refuses any word, the program path included, that holds `& | < > ^ ( ) ! % "` or a control character, and a program path with a space may not hold `@` or be followed by a word that has a space or is empty. The refusal is `CommandLineRefused` (an `OSError`, so a check reports the program broken), whose sentence suggests standard input or a file. 1.0.2's `UnsafeCommand`, `CMD_REFUSED`, `SHIM_TARGET` and `SHIM_LIMIT` are gone; nothing in FormCel used them outside the file. No FormCel wrapper duplicated the hardening, so nothing else changed: `claude_code.py` and `agent_programs.py` still start every program through `agent_lookup.start_argv`, and `services/terminal.py` still opens a shell tab with `COMSPEC`.
- setup/agents.py :: `LOOKUP_HASHES` · holds only 1.1.0, so `agents check` fails on an older copy as well as on an edited one.
- tests/test_agent_lookup_windows.py · FormVis's 1.1.0 Windows tests (npm, pnpm and bun shims, a shim to an .exe, runners that disagree, a launcher that sets its own variables, every refused character in a word and in the program path, the quoted program path rule, plain words, a non-batch program, `batch_file`, a refusal reported as broken) plus `test_the_recorded_hash_is_the_one_for_this_version`. All run on any system with platform "win32" and a made-up environment; nothing is started.
- setup/notices.py, setup/notices_texts.py, setup/notices_crates.py · write and check `THIRD-PARTY-NOTICES.txt` at the repository root, after FormDAM's. Python: the names in `requirements.txt` and `requirements_macos.txt` with their extras (uvicorn's `standard`) and everything they require on macOS, Linux and Windows at Python 3.12, without what the freeze leaves out or never imports (`psycopg`, `psycopg-binary`, `chardet`, `maturin`), each with every licence file its distribution lists; plus the interpreter's LICENSE.txt and PyInstaller's (its bootloader is in the packaged engine). `--also DIR` reads distributions another platform installs from a `pip install --target DIR --platform ...` folder; a package not installed where the file is written keeps its section from the previous file. npm: the packages `package-lock.json` does not mark dev, plus `typescript5`, a dev package the window imports in its script editor worker. Rust: every crate `src-tauri/Cargo.lock` reaches from `formcel-desktop` and `engine/Cargo.lock` reaches from `formcel-py` and `formcel-wasm`, with the licence files from `cargo metadata` or the registry cache (`--crate-src DIR` adds a folder of unpacked crates; a crate missing from both keeps its previous section); a crate whose package carries no licence file is listed with its SPDX licence and repository and a note saying so. Data: the en_US dictionary licence, the five full fonts' OFL.txt, Natural Earth (public domain, a note) and the ECMA-376 preset table styles via Apache POI (Apache-2.0). FormCel downloads no binary. Identical texts are printed once at the end and referred to by number; written twice in the same environment the file is byte-identical.
- `python3 setup/notices.py --check` (CI, test job, after pytest) fails when a pinned requirement's version differs from the listed one, an installed shipped Python package has no section, the PyInstaller pin differs, the npm, crate or data list differs from what ships in either direction, or the runtime is missing. It needs no cargo and no network. Unpinned Python packages are checked by name only.
- config.py :: `NOTICES_NAME`, `notices_path` · the file at the repository root, or in the frozen engine's `_MEIPASS`. routers/notices.py · `GET /api/notices` serves it as text (404 when a build lacks it, capped at 16 MiB). `setup/freeze_backend` and `freeze_backend.bat` add it to the engine; `tauri.conf.json` `bundle.resources` puts it beside LICENSE and NOTICE.md in every installer.
- tests/test_notices.py · the check passes on the tree; it names a crate, an npm package and a pinned Python package left out, and a notice for something that no longer ships; a missing file; the file parses back with every section; the freeze exclusions have no section and `typescript5`, PyInstaller and the runtime do; every section has its texts or a note; the route serves the file and answers 404 without it; the installers and both freeze scripts carry it.
- Generated with: `CARGO=/usr/bin/false python3 setup/notices.py --also <win dists> --also <linux dists> --also <pyinstaller> --crate-src <cc and tokio>` (the registry cache lacked cc 1.9.0 and tokio 1.54.0). 33 crates carry no licence file and say so.

## v0.47.0 entries · an engine that has ended but was not yet collected counts as gone on macOS (2026-11-20)

- app/startup.py :: `finished`, `gone_by` · FormCut's macOS job found it: ending a leftover engine waits until it is gone, `_alive_posix` asks `kill(pid, 0)`, which still answers for a process that has ended and that its parent has not collected, and it tells such a process apart only by reading `/proc`, which macOS does not have. The wait ran out and the start was refused with "could not stop an engine that was left running". `finished(pid)` asks `ps -o stat= -p <pid>` where there is no `/proc` (never on Windows, never on Linux) and answers true for a state that starts with `Z`. `gone_by` stops waiting when the process is not alive or is finished. `alive` is unchanged, so the two second watch on the app starts no program.
- tests/test_startup.py :: `test_a_holder_that_has_ended_and_was_not_collected_counts_as_gone_where_there_is_no_proc` · points `PROC` at a folder that does not exist. Seen on Linux: it failed with the macOS job's own sentence before the change and passes after it. Not run on macOS.

## v0.46.0 entries · one engine per data folder, a leftover engine is replaced, the engine leaves with its app, and it keeps a log (2026-11-19)

The family's Windows start pattern, engine side, as built in FormTools 0.10.0. Before this FormCel's engine had no lock and no log: a second engine served the same data folder beside the first, an engine left behind after a quit stayed until someone ended it, and an engine that died at start left nothing to read.

- app/startup.py · FormTools's `backend/app/core/startup.py` at its `origin/main`, with only the names at its top changed: `APP = "formcel"`, `NAMES = ("formcel-desktop", "FormCel", "formcel")` (the shell's Cargo package is `formcel-desktop` and `tauri.conf.json` sets no other program name), `SHELL_ENV = "FORMCEL_PARENT_PID"`, `ALONE_ENV = "FORMCEL_NO_SHELL"`, `ERRORS_NAME = "formcel-engine-errors.log"`. Standard library only, no import of the app. FormCel has no `app/core`, so it sits beside `window_key.py`.
- `SHELL_ENV` is the variable the released shell already sets (`src-tauri/src/main.rs` :: `spawn_engine`), on purpose: with a new name, a packaged engine started by a shell that does not know the name yet would take the started-alone branch and stop. The shell needed no change.
- app/runtime.py (new) · `start_logging(data)` writes `<data folder>/Logs/formcel-engine.log` (rotating, 1 MB, 3 kept) from the loggers `formcel`, `uvicorn` and `uvicorn.access`. `uvicorn.error` is not in the list: it passes its records up to `uvicorn`, and with the handler on both every line was written twice (seen in the first proof run, one line each after the change). A second call for the same file adds the handler again where uvicorn's own log setup removed it. `claim(data)` and `release(data)` are the lock.
- engine_main.py :: `serve`, `watch_shell`, `main` · the serving path, in this order: the log (a data folder that cannot be made is one sentence on standard error and exit code 5); `startup.keep_errors` (an absent standard error goes to `Logs/formcel-engine-errors.log`); a packaged engine started with no app opens the app found near it and exits 0, or says "formcel-engine is a part of FormCel and serves nothing on its own. Open FormCel instead." and exits 4, with no lock and no port; the lock `engine.lock` (refused: the sentence in the log and on standard error, exit code 2); the watch; then the window key line and the server as before; the lock is given up when the server returns. An error that ends the engine is written to the log before it is raised. `--selfcheck`, `-I` and `-m app.refresh_cli` are decided before all of this, as they were.
- Removed: `watch_parent`. Kept from it: with no `FORMCEL_PARENT_PID`, on POSIX, the engine watches its direct parent and leaves when that goes. New in the watch: a finished process that something still holds open no longer counts as alive, and the lock is given up before the engine leaves.
- The lock governs engines started through `engine_main.py`: the packaged engine and the shell's `FORMCEL_BACKEND_DIR` start. `backend/boot_backend`, the MCP bridge's own start and the window tests run `uvicorn app.main:app` directly and take no lock, as before.
- No released FormCel engine wrote a lock, so the first start after the update meets no lock from an older engine: an older engine left running on Windows is not ended by this one (it is on another port and holds no lock). The launcher's cleanup or the person ends it.
- An engine ended by a signal (the shell's own stop, SIGTERM) leaves its lock file behind; the next engine finds a process id nobody has, or one whose start time differs, and takes the lock. Seen: exit 143 with the file left, and the next start served.
- Seen on Linux with stand-in shells (`sleep`), one script run, engine process ids ended by the script's own trap: a second engine on the folder exits 2 with "formcel is already running on <folder> (engine process N)." on standard error and in the log while the first still answers `/api/health`; when the first one's shell ends the engine exits 0 in 0.23 s and the lock is gone; a stopped holder whose shell is gone is ended after 5.1 s (its exit 137) and the new engine serves, with "an engine left running without its app was stopped" in the log; a lock with `started` and no `shell` key held by a live process is obeyed by an engine with no shell (exit 2, the holder left alone) and replaced by one with a shell; locks holding `not json at all`, `[1, 2]`, `{"pid": "x"}` and nothing are replaced; a lock naming an unrelated process with an old start time is replaced and that process still runs, and one with no time at all is obeyed (exit 2); with standard output closed, with output and error closed, and with all three closed the engine serves, descriptors 0, 1 and 2 are the null device, and the log has its first line and uvicorn's address line once; with no variable the engine left 2.5 s after its direct parent ended; a data folder under a plain file gives the sentence and exit 5; started alone (the entry run with `sys.frozen` set and a stand-in program path) it opened the stand-in app beside it, one folder up, in `Contents/MacOS` and in `usr/bin`, each with exit 0, no lock and no port file, and with no app near it exit 4 and the sentence; with `FORMCEL_NO_SHELL=1` or with `FORMCEL_PARENT_PID` it serves.
- tests/test_startup.py · FormTools's 13 tests with FormCel's names, plus two of FormCel's own (a second real engine is refused; a packaged engine started by the app serves), added after the behaviour above was seen. Run with `test_f5_boot.py` and `test_window_key.py`: 30 passed. POSIX stand-ins only; the file skips on Windows.
- Not run: Windows, macOS, a packaged engine, the desktop shell.

## v0.46.0 entry · an Antigravity tab whose folder file is not JSON says so (2026-11-19)

- Fault: `services/agent_programs.py` :: `_servers` read `.agents/mcp_config.json` of the tab's folder with `json.loads` and let its `ValueError` out; `routers/terminal.py` :: `open_agent` turns only `LookupError` and `OSError` into an answer, so the window got a 500 with no words. Seen in the test below before the change: the JSON error came out of the route.
- services/agent_programs.py :: `_servers` · a file that is not valid JSON (or not UTF-8) now raises `OSError` with one sentence that names the file, so the route answers 500 with "The program could not start: <file> is not valid JSON, so FormCel left it alone and did not open the tab". The file is not touched, no tab is opened and the tab's token is revoked, as for a file that is JSON but not an MCP servers file. `remove_tab_entry` already returned quietly on both errors.
- tests/test_agent_programs.py :: `test_an_antigravity_tab_says_so_when_the_file_in_its_folder_is_not_json` · written first, failed with the JSON error, passes with the change. Run: the file, 19 passed.

## v0.45.0 entries · four agent programs: Antigravity beside Claude Code, Codex and Cursor (2026-11-19)

- services/agent_lookup.py · the family's finder is now its version 1.0.1, copied whole and unchanged from FormVis ddc893ae (SHA-256 `62667f9b68b7d101e1896ce617240424e33b7e498c560bc79d45f0ab26c77d51`). The entry below describes 1.0.0; the rule is the same, the file is never edited here.
- setup/agents.py :: `LOOKUP_HASHES` · holds both versions, 1.0.0 and 1.0.1, so `check_lookup` accepts either file as a whole and nothing in between.
- tests/test_dock_module.py :: `test_an_edited_agent_finder_is_named` · reads the version from the file's `VERSION` line, so no test pins a version number in a sentence.
- tests/test_agent_programs.py :: `dock_start` · the made-up home also removes the four `FORMCEL_*_BIN` overrides and `NPM_CONFIG_PREFIX`, `npm_config_prefix`, `PNPM_HOME`, `VOLTA_HOME`, `BUN_INSTALL`, `NVM_SYMLINK`, so a package manager's folder named by the machine cannot stand in for the made-up home. The build machine has `BUN_INSTALL` set.
- Run: the three test files about agents and the dock (28 passed) and `agents sync --check` (clean) with finder 1.0.1 in place.
- tests/conftest.py :: `AGENT_STAND_INS`, `AGENT_CALLS`, `AGENT_SHELL`, `only_stand_in_agent_programs`, `pytest_terminal_summary` · no test can start a real agent program. Before anything is imported the suite puts a folder of stand-ins (`claude`, `codex`, `cursor-agent`, `agent`, `agy`, each answering only `--version`) first on PATH and a stand-in login shell in SHELL, removes the package managers' folder variables, and for every test the finder's machine folders are empty. The rest of PATH is kept, unlike FormPath's four system folders, because the script runner tests need `node`, and on the build machine `node` sits in the same folder as a real Claude Code; the stand-ins come first, so that one is never reached. The last line of a run says how often a stand-in was started. Run: the whole suite with a second folder of recording decoys ahead of everything and a recording shell, 194 passed, 3 skipped, as before; the suite's stand-ins were started 0 times and the decoys 0 times.
- engine_main.py, the first lines · an engine frozen without a console on Windows starts with `sys.stdin`, `sys.stdout` and `sys.stderr` set to None, and the first write to one of them stops it. Before any other import the entry now gives each missing stream the null device, the way FormWeb's entry does. Run on Linux: `python engine_main.py >&- 2>&-` with its own port and data folder answered `/api/health`; started normally it still printed its log lines. Not run: Windows, a frozen engine.
- services/agent_programs.py :: `TABS`, `open_terminal`, `tab_folder`, `_mcp_file`, `_servers`, `_replace`, `write_tab_entry`, `remove_tab_entry` · an Antigravity tab. `agy` is found and started the way Codex and Cursor are (the finder, its start path, the tab's own token in the environment, never on the command line). Antigravity reads its MCP servers from a file in its workspace, so before the start the tab's entry `formcel_tab` (the engine's address as `serverUrl` and the tab's token as the `x-formcel-inapp` header) goes into `.agents/mcp_config.json` of the tab's working folder: everything else in the file is kept, and the file is replaced whole at mode 0600. A file there that is not an MCP servers file is left alone and the tab does not start (not run). At close the entry is taken out only while it still carries this tab's token. Decision: Codex and Cursor tabs run in the Workbooks folder (Cursor's file there holds a placeholder, never the token); the Antigravity tab runs in FormCel's own folder `agent-tabs/antigravity` under the data folder, so a token is never written among the person's workbooks.
- services/terminal.py :: `Session.on_close`, `close`, `restart` · a session carries a list of calls made once when it is closed, after its token is revoked; `restart` accepts kind `antigravity` (same token, same entry).
- routers/terminal.py :: `AgentBody.kind` · takes `antigravity`.
- setup/agents.py :: `CLIENTS`, `DOCK`, `ours`, `install_antigravity`, `install`, `main` · `./formcel agents install` takes `antigravity` and includes it when no client is named. It writes FormCel's MCP server (this folder's launcher with `mcp`) into `~/.gemini/config/mcp_config.json`, the file Google documents for Antigravity: everything else is kept, the file is backed up and replaced whole, a second run changes nothing, a server named formcel that FormCel did not write is left alone and reported, and when only the older `~/.gemini/antigravity-cli/mcp_config.json` exists the documented file is written and the older one is named and left alone. No skill is copied for Antigravity. `DOCK` lists the tab, and `agents sync` regenerated `agents/manifest.json`.
- tests/test_agent_programs.py · `test_antigravity_is_reported_and_has_no_tab` pinned the 422 for an Antigravity tab; it is replaced by the tab test (entry written beside a seeded server and key, mode 0600, the tab's own folder, gone after close, token dead) and a test that an entry carrying another token is left alone. tests/test_dock_module.py expects `antigravity` in the manifest's tab list.
- Run on Linux against the running engine with a stand-in `agy` first on PATH: both status answers reported it (`runs`, version from `--version`, `signedIn` null); `POST /api/terminal/agent` with kind `antigravity` answered 200, the tab's stream showed the stand-in's banner printed from `agent-tabs/antigravity`, the seeded file held `formcel_tab` beside the seeded server and key at mode 0600, and after `DELETE` the file was exactly as seeded. `agents install antigravity` in made-up homes: dry run, first run, second run, only the older file, a foreign entry. Not run: a real `agy` (whether it reads `serverUrl` and `headers` from the workspace file is Google's documentation, not something seen), Windows, macOS, two Antigravity tabs at once, a restart of the tab.

## After v0.44.0 · the family's finder for Claude Code, Codex, Cursor and Antigravity (2026-11-19)

The version bump and the CHANGELOG entry come in a later release commit.

- Fault: FormCel started from the Dock, the Finder or the Start menu gets the system's short program path, so a Claude Code, Codex or Cursor installed by Homebrew, npm or a version manager was reported as not installed, and a tab or Chat could not start a script whose `node` was not on that path.
- services/agent_lookup.py · the family's finder, copied whole and unchanged from FormVis 146dddd1 (`VERSION = "1.0.0"`, SHA-256 `252ea9bb9419d4990f174f91914f09800497bc69e98f849f5643bbf4217cc3f3`). It is never edited here; it changes only as a whole new version with a new recorded hash. It carries its own doc strings, the one exception to comment-free source, because the file must stay byte for byte the family's.
- services/claude_code.py :: `OVERRIDES`, `setting`, `located`, `usable`, `said`, `child_env(path)` · `located(kind, fresh)` is the one lookup: the finder's `find` (override variable `FORMCEL_CLAUDE_BIN`, `FORMCEL_CODEX_BIN`, `FORMCEL_CURSOR_BIN` or `FORMCEL_ANTIGRAVITY_BIN`, then the engine's PATH, the known install folders, the person's shell PATH) and then `check`, which runs `--version` the way a tab starts the program. `setting` returns None because FormCel has no path setting. `usable` asks once more, fresh, before a refusal. `child_env` is the finder's environment with the repository folder in front and `CLAUDE_PROJECT_DIR`; it now takes the program's path, whose folder goes first on PATH.
- services/claude_code.py :: `cli`, `info`, `_signed_in`, `start`, `program`, `terminal_env`, `terminal_argv`, `open_terminal` · the same names and answers, with the finder underneath. `info` adds `finding` (runs, broken, missing), `how`, `looked`, `error` and `said` to its fields, and `installed` is true only when `--version` ran. `start` (Chat) and `open_terminal` refuse with the finder's sentence and start the program through `agent_lookup.start_argv` in `child_env(path)`. `terminal_env(path, token, extra)` still mints its own token when none is given. Removed: `_from_login_shell`, `CANDIDATES`, `SYSTEM_PATHS` (the finder's folders and shell step replace them). `MISSING` is left as it was and is no longer used.
- services/agent_programs.py :: `PROGRAMS`, `TABS`, `find`, `status(fresh)`, `report`, `_say`, `_signed_in`, `open_terminal` · Codex and Cursor go through `claude_code.located`; `status` and `report` give the finder's fields beside `signedIn`, `install` and `title`. `PROGRAMS` gains `antigravity` (Google's `agy`), so both status answers report it; `TABS` stays Codex and Cursor, so there is no Antigravity tab, label or file. Its `ask` is empty and `_signed_in` answers None for it without starting it: `agy` has no status command and with no arguments opens its session. Removed: `_version` (the finder's check gives the version).
- routers/claude_code.py :: `window_status` · passes `fresh` on to `agent_programs.status`, so `?fresh=true` asks again for every program.
- setup/agents.py :: `LOOKUP`, `LOOKUP_REL`, `LOOKUP_HASHES`, `check_lookup`, `lookup`, `install_claude` · `agents sync`, `agents sync --check` and `agents check` fail, naming the file, when `agent_lookup.py` is missing or its bytes do not match the hash recorded for its `VERSION` line. `install_claude` loads the finder from its file (the script needs no engine) and finds and runs `claude mcp` with it, in place of a bare `which`; when Claude Code is not found it prints the finder's sentence. Run: `agents install claude` in a made-up home, with nothing installed (the sentence) and with a recording node-style stand-in under `~/.nvm` (it was asked `--version`, `mcp get formcel`, `mcp add --scope user formcel -- <launcher> mcp`); the check on the file as copied, on a copy with one byte added and on a missing file.
- tests/test_agent_programs.py · `stand_in` now answers `--version`, because a program counts as installed only when that ran with exit code 0 (the old stand-in slept on every argument, which the old lookup never noticed). Every test in the file runs as from a Dock start (`dock_start`: a made-up home, a stand-in login shell, the four system folders on PATH, no machine install folders). Two status tests name `antigravity` in the expected set.
- Run on Linux with stand-in programs and a stand-in shell, engine PATH `/usr/bin:/bin:/usr/sbin:/sbin`: the four programs found under known folders, through the shell PATH, missing with the list, one broken; a Codex, a Cursor and a Claude Code tab and Chat started node-style stand-ins with the program's folder first on PATH. Not run: the real programs, macOS, Windows, a frozen engine.

## v0.44.0 entry · the Mac engine carries its Python library once, as a plain file, so Apple's notary accepts the app (2026-11-19)

- Fault, seen on FormTools 0.9.0 on 2026-11-19 (the first Mac build with notarization on, formcompiler 0.16.0): Apple's notary answered `Invalid`, "The signature of the binary is invalid", for `engine/_internal/Python.framework/Versions/3.14/Python`. FormCel's Mac engine has the same layout, and no FormCel build has been through the notary with it.
- Cause: PyInstaller puts the Python library at `_internal/Python.framework/Versions/3.x/Python` and makes `_internal/Python` a link to it. It signs the library as a loose file, and `sign_engine` kept that signature (it has the hardened runtime and a timestamp). The app bundle carries the link as a second plain file. The notary checks every file where it sits: at the framework path it expects a signature bound to the framework, finds one that is not, and refuses the app. Signing it in place instead would break the plain copy, which is the file the engine loads. No single signature is right in both places.
- setup/freeze_backend :: `plain_framework_libraries` (new, called first by `sign_engine`) · a link outside a framework that points at a Mach-O inside a `*.framework/` folder of the engine becomes the file itself, its old signature is removed so `sign_engine` signs it alone, and that framework folder is deleted. The engine then holds the library once, as `_internal/Python`. This is the layout FormVis has shipped through the notary.
- setup/freeze_backend :: `sign_engine`, the new check before its last line · a Mach-O still inside a framework folder must pass `codesign --verify --strict` where it sits, or the build stops with the reason before the compile and the upload to Apple.
- `--selfcheck` still runs after signing, now in the layout the app carries (no link).
- Checked on Linux with stand-in `codesign` and `file` in which a signature holds only in the kind of place it was made for: the script as released leaves a file the stand-in notary refuses at the framework path; this one leaves every Mach-O valid where it sits, no framework folder, `Python` a real file, an ordinary link still a link. `bash -n`. Not run: a macOS build, the real `codesign`, the notary. Only signed Mac builds take this path.

## Unreleased entries · data forms, SQLite saving, Python handlers, reports (discussion #12, 2026-11-18)

The version bump and the CHANGELOG entry come in a later release commit. The commit of the same subject has the detail and what was run.

- services/pquery.py :: `sqlite_exec`, `WRITE_START` · the one write path to a SQLite file. It opens `mode=rw` (never `rwc`, so a missing file is an error and nothing is created), runs exactly one statement that starts with INSERT, UPDATE or DELETE after comments are dropped (the same `qparams.scan` that `one_statement` uses), commits, and returns `{rowcount, lastrowid}`. Params bind both ways: `@name` through `qparams.bind`, and `:name` straight from the params dict (sqlite3 ignores keys a statement does not use). It does not check who may write; the callers do (`dbWrite`, below).
- services/pquery.py :: `write_allowed`, `WRITE_REFUSED`; routers/queries.py :: `DbIn`, `_auto`, `db_query`, `db_exec` · `POST /api/workbooks/{wid}/db/query` (one SELECT through `sqlite_table`, answers `{columns, rows}`) and `POST /api/workbooks/{wid}/db/exec` (through `sqlite_exec`). `db/exec` answers 403 with `WRITE_REFUSED` unless the workbook's stored `settings.dbWrite` lists the file: both sides must be absolute and are compared after `realpath`, so `..` and links match and a relative path never does. The list is read from the stored workbook, never from the request. It is written only by the window's `data.dbAllowWrite`, which asks the person in the window for each new path. Open: the list travels inside the workbook file, so a workbook from someone else arrives with its own list; see the build report.
- services/pyrun_child.py :: `HANDLER`, `FRAMES`, `db_query`, `db_execute`, `Database`, `ask` · Python code gets `db.query(sql, **params)` and `db.execute(sql, **params)`; both go to the engine through `ask({"db": {op, sql, params}})` the way `xl()` does, so the child itself never opens a file and `audit()` is unchanged. `db.query` gives a list of rows (no header row, so `db.query(...)[0][0]` is the first value and a cell shows plain values); it gives a DataFrame with the column names only when the code (or an earlier PY cell it runs after) imports pandas, read from the AST into `FRAMES`, because pandas is always preloaded and the plan's handler example indexes rows. `db.execute` raises `PermissionError` at once outside handler mode. `ask` raises `PermissionError` instead of `ValueError` when the engine's reply carries `denied`. `Database` is a class with static methods so user code reaches only `query` and `execute` (underscore attributes stay banned by the AST check).
- services/pysand.py :: `database`, `run(db=, handler=)` · `msg["db"]` is answered by `database()`: `query` runs `sqlite_table` on `db["path"]` (the workbook's `settings.dbPath`); `execute` needs handler mode and `write_allowed(db["auto"], path)` and then runs `sqlite_exec`. Refusals reply with `denied`, so the child raises `PermissionError`. `handler` is also sent to the child in the first message.
- services/pyrun_child.py :: `writes`, `put`, `event`; services/pysand.py :: `run(context=)`; routers/queries.py :: `PyRunIn`, `py_run` · `POST /api/workbooks/{wid}/py/run` body `{name, event}` runs the workbook's `settings.pyHandlers[name]` in handler mode with `xl()` on the stored workbook and `db` on `settings.dbPath`, and answers `{value, printed, writes}`. Inside a handler `put(ref, value)` only queues `[ref, value]` (at most 10000); the window applies the writes, so the engine never edits cells for a handler and undo stays the window's. `event` is the dict the caller sent. The route answers 403 while Python cells are off in Preferences (the same switch as PY cells), 404 for an unknown name and 422 with the Python error. The code is read from the stored workbook, never from the request. On an error the queued writes are dropped.
- routers/queries.py :: `PyRunIn.record`; services/pyrun_child.py :: `record`; services/pysand.py :: `run` · a data form's onLoad and onSave handlers get the record as the dict `record`; whatever it holds when the code ends is returned as `record` (values made plain with `plain_cell`), and the route answers `record` only when one was sent. Seen while checking: `datetime.date.today()` fails in the sandbox with "time is not available", because the C datetime code imports `time` through the guarded `__import__`; this was so before and is left alone. The window sends `event["today"]` (yyyy-mm-dd) to form handlers instead.
- routers/queries.py :: `ReportIn`, `formtxt_port`, `run_report`, `FORMTXT_DOWN` · `POST /api/workbooks/{wid}/report` body `{template, sql, out}` posts `{template, data: {path: settings.dbPath, sql}, mode: "list", format: "pdf", out}` to FormTxt's `POST /api/reports/run` on 127.0.0.1 at `FORMTXT_ENGINE_PORT` (default 8210) and answers FormTxt's `{id, title, records, file}`. The window never calls another app's port; this engine does, with urllib in a worker thread (120 s), so no new dependency. Nothing listening answers 503 with `FORMTXT_DOWN`; an error answer from FormTxt becomes 502 with its detail; a workbook with no `dbPath` answers 422. The database path comes from the stored workbook, not the request. Written against the request and answer shape in the plan (FormTxt T4) and checked against a stand-in server, not the real FormTxt route. Whether FormTxt asks its own outside-agent question for this call is FormTxt's side.
- routers/queries.py :: `ReportIn.overwrite`, `FORMTXT_TEMPLATE_MAX`, `FORMTXT_SQL_MAX`, `run_report` · found by running the route against FormTxt's real `/api/reports/run`. `out` is left out of the request when empty (FormTxt's `out` is a plain string, so `null` was refused with a validation list), and `overwrite` is sent with `out` (body field, default false, FormTxt's own default) because without it a fixed path worked once and then FormTxt answered 409 "already exists"; the Button sends true for a fixed path, `report.run` alone sends false. The route checks the template and the SQL itself with FormTxt's limits (80 and 20000 characters, and neither empty) and answers 422 with a plain sentence, because the old wider limits let a value through that FormTxt then refused with a pydantic list. The template is trimmed before it is sent.
- routers/queries.py :: `FORMTXT_OPENER`, `_NoRedirect` · FormTxt's agent key is sent only to 127.0.0.1 on FormTxt's port: the report request goes through an opener with no proxy (so `HTTP_PROXY` and the like are ignored) and no redirects (a redirect is an error, never followed with the key).
- routers/queries.py :: `formtxt_detail`, `formtxt_refusal`, `REPORT_WAIT`, `FORMTXT_SLOW` · the report route no longer flattens every FormTxt answer to 502. FormTxt's 403 (outside agents not allowed, declined, or no FormTxt window open; FormTxt's own text goes after "FormTxt said:" and the sentence tells the person to allow outside agents in FormTxt) stays 403, 409 (the file exists) stays 409, 400, 404, 413, 415 and 422 become 422 "FormTxt did not accept the report", anything else is 502, and nothing listening is still 503 `FORMTXT_DOWN`. A `detail` that is a list (pydantic) is turned into "field: message" text. The wait is `REPORT_WAIT` = 200 s: FormTxt waits up to 180 s for the person to answer its Allow question (routers/mcp.py there, `CONSENT_SECONDS`), so FormCel must outlast it; when the wait still runs out the answer is 504 `FORMTXT_SLOW` ("did not answer in time"), not the not-running text, which is kept for a refused connection. Seen while checking: FormTxt does not stop its work when FormCel hangs up, so a late Allow still writes the file; the 504 text says it may have been written. The 403 code is FormCel's own choice and is distinct from the window-key refusal by its text.
- services/hostcalls.py :: `python_cell` · passes `db={path: settings.dbPath, auto}` from the cell's workbook, always in cell mode, and skips the result memo when the code contains `db.`, since the memo only tracks `xl()` ranges and a database row change would otherwise never show.
- window_key.py :: `KEY`, `WindowKeyGuard`, `open_path`, `admit`, `claim`; main.py :: `claim_window_key`, `window_state` · only the person's window changes things. The engine makes a key at start (`secrets.token_urlsafe(32)`, memory only, compared with `hmac.compare_digest`). `WindowKeyGuard`, added once in main.py beside `LocalGuard`, refuses every request whose method is not GET, HEAD or OPTIONS with 403 "Only the FormCel window can do this" unless it carries `X-Formcel-Window-Key` or its path is on the open list: `/mcp` (outside agents, which go through consent), `/api/window/key` (the bootstrap), and `/api/v1/...` only while a REST API token is set, because then the existing bearer check guards it and the person's own scripts are the caller (without a token the REST API reads but does not write). The key reaches the window two ways. Packaged: the shell sets `FORMCEL_WINDOW_KEY_STDOUT=1`, engine_main.py prints `formcel-window-key: KEY` flushed before uvicorn starts (so before the address line), and `/api/window/key` answers 404. From source: `POST /api/window/key` answers the key once per engine launch, then 409, and `GET /api/window/state` reports `secondClaim`. Sockets cannot carry headers, so `/api/live`, `/api/terminal/{sid}/stream` and `/api/agent/claude/stream` take the key as the first message (`{"type": "key", "key": ...}`, 10 s) through `admit` and close with 4403 otherwise; a live client that is not admitted never becomes a window, so it can neither answer the outside-agent question nor receive commands. The old `require_local` Origin checks stay as they are; the key is an added layer.
- main.py :: `check_window_key` · `POST /api/window/check` answers `{ok: true}` and nothing else. It is a write method, so `WindowKeyGuard` answers 403 without a valid key; the page uses it on reload to learn whether the key it kept in sessionStorage still works before it asks the one-time bootstrap.
- ../src-tauri/src/main.rs :: `KEY_GRACE`, the reading thread in `main` · the shell waits up to 30 s (`ENGINE_WAIT`) for the address and then at most 10 s (`KEY_GRACE`, the family value; it was 2 s) for the key line, through `recv_timeout` on the channel the stdout reader fills, so the wait always ends. The engine prints the key before the address, so the key normally arrives first. When either is missing at the deadline the shell takes `engine_failed`, the existing "engine did not start" path; before, a missing key still opened a window that could not write. Not compiled here (no system WebKit); only standard library calls changed.
- services/agents.py :: `mint`, `revoke`, `drop`, `is_inapp`; services/claude_code.py :: `terminal_env`, `start`, `stop`; services/terminal.py :: `close` · the in-app token is now one per Claude Code tab and one for the Chat agent, handed only through that child's environment (`FORMCEL_INAPP_TOKEN`, read by the MCP config as `${FORMCEL_INAPP_TOKEN}`, never on a command line, never in a plain shell tab). Closing the tab revokes its token; stopping Chat drops the chat token. There is no setting that names the Claude program (only the `FORMCEL_CLAUDE_BIN` environment variable of the engine), so nothing else needed the key.
- services/seal.py :: `effective`, `sign`; services/agents.py :: `state`, `allowed`, `set_allowed`; routers/mcp.py :: `get_allowed` · the stored "allow outside agents" choice is sealed: HMAC-SHA256 over `{"agentsAllowed": ...}` with a 32-byte key kept in the system keychain (service `formcel`, account `settings-seal`, through the existing `services/secrets._store`, so a null or failing backend counts as none). The seal is written only by `set_allowed`, which only `PUT /api/agents/allowed` (window key) and the window's own consent answer reach. A stored "allowed" with a missing or wrong seal reads as not allowed, so the next outside agent is asked again, and `GET /api/agents/allowed` reports `seal: broken, sealBroken: true`. With no keychain the stored value stands and `seal` is `unavailable`; keyring is imported lazily, so a packaging miss cannot stop the engine. keyring 25.6.0 was already a dependency with its NOTICE row.
- engine_main.py :: `announce_port`, `PORT_FILE`; ../setup/mcp_stdio.py :: `published`, `FIXED_URL`; ../setup/catalogue.py :: `run_over_mcp` · the engine writes its real port to `engine.port` in the data folder once it listens (the packaged app listens on a random port). The stdio bridge uses `FORMCEL_PORT`, then that file when the port there answers `/api/health` as formcel, then 8199; the .mcpb's default `--url` (8199) gives way to a published port. The file is not removed on exit (uvicorn re-raises the stop signal), so a stale file is ignored by the health check. `./formcel cli run` now goes through `/mcp` (initialize, then `run_command`) as client "formcel cli": it follows the stored choice and asks in the window like any outside agent, and it cannot change the choice. `list` and `describe` still read `/api/commands`.
- services/pquery.py :: `ALLOWED_FILE`, `machine_allowed`, `record_allow`, `write_allowed(auto, path, wid)`; routers/queries.py :: `db_allowed`, `db_allow`; services/hostcalls.py, services/pysand.py :: `db["wid"]` · the save list for databases is honoured only with this machine's Allow. `settings.dbWrite` stays in the workbook as the plan has it, but a path in it counts only when `db-allowed.json` in the data folder records the person's Allow for that workbook id and that path (stored after `realpath`). The record is written only by `PUT /api/workbooks/{wid}/db/allowed {path, allow}`, a write route and so behind the window key, which the window calls from `data.dbAllowWrite` after the person answers Allow (and with `allow: false` when the Data tab switch is turned off). `GET .../db/allowed?path=` answers whether saving is honoured, and the Data tab paints its switch from it. A workbook received from someone else, or imported as a copy under a new id, has no record, so `db/exec` and `db.execute` refuse with the existing `WRITE_REFUSED` text and the switch shows off until the person allows it here.
- services/trust.py :: `external`, `allows`, `put`, `wanting`, `BLOCKED`; services/hostcalls.py :: `resolve`, `external(wid=)`, `importrange(caller=)`; routers/queries.py :: `get_trust`, `put_trust`; routers/automation.py :: `resolve` (`ask`) · external content is off for every workbook until the person allows it for that workbook on this computer. `trust.json` in the data folder keeps `{wid: {external, scripts}}`; it is written only by `PUT /api/workbooks/{wid}/trust` (window key). The web functions (WEBSERVICE, IMPORTDATA, IMPORTHTML, IMPORTXML, IMPORTFEED, GOOGLEFINANCE, STOCKHISTORY) and EXTERNALREF or IMPORTRANGE by a file path outside the FormCel folder answer #N/A with `BLOCKED` until then; references to workbooks in the FormCel folder are not external and still work. A workbook never asked is put in `wanting`, and `POST /api/host/resolve` answers `ask: "external"` for it, which makes the window ask once. A "Don't Allow" is stored too, so the question is not repeated. The Preferences switch `external_content` stays as the master switch (when off, nothing is fetched or asked); its default is unchanged because the per-workbook answer is now what is off by default.
- services/webdata.py :: `fetch` · every web function fetch resolves the host and refuses when any address it resolves to is loopback, private, link-local, multicast, reserved or unspecified (the same `gasrun.private_host` that UrlFetchApp uses, including its `FORMCEL_ALLOW_PRIVATE_FETCH` escape for development), and follows at most five redirects by hand so each new host is checked. Not covered: a host whose DNS answer changes between the check and the connection.
- services/gastriggers.py :: `spawn`, `tick` · Apps Script simple triggers (onEdit, onChange, onOpen) and installed time triggers run only in a workbook whose `trust.json` entry has `scripts: true`.
- ../agents/manifest.json, ../setup/agents.py :: `build_manifest`, `served_mcp`, `check_manifest`, `sync_manifest`, `DOCK`; routers/mcp.py :: `TOOLS` (2026-11-18) · `agents/manifest.json` is what the family spec reads at a released tag (formadaptor, spec/agent-manifest.schema.json). `./formcel agents sync` writes it and `sync --check` and `agents check` fail naming it when it differs. Every field is read from source, none typed except `DOCK` and the registry name: `mcp.tools` from the `TOOLS` literal in routers/mcp.py (read with `ast`, so the sync needs no installed packages and reads the registry the server lists from); `mcp.read_only` the tools whose declaration carries `annotations.readOnlyHint` (list_commands and describe_command now send it; they did not send any annotation before, so the manifest would have said none); `mcp.approval_gated` every tool that is not read-only, because the gate (`consent` in `call_tool`) is reached by every tool except list_commands and describe_command, which answer before it, and a gated tool is only ever run_command; `mcp.transports` is `http` when routers/mcp.py has a `POST /mcp` route and `stdio` when setup/mcp_stdio.py exists and the launcher runs it for `mcp`; `skills` from `.claude/skills` and each skill's `sub-skills` folder. `extensions` is null: the Extensions folder (services/extpkg.py) holds FormCel's own script packages, not form.ext extensions. `DOCK` is the one declared value: the dock is a single panel under the grid (`.ft-dock` in styles/terminal.css, grid row 3, resized only by its top edge), so `bottom`; its tabs are Terminal (shell, titled "Terminal N"), Claude Code (also "Claude Code (from Chat)") and Chat, written with a hyphen because the schema's names allow no space. The truth lives in frontend/src/ui/terminal-dock.ts (`DockKind`, the tab titles in backend/app/services/terminal.py and claude_code.py) and styles/terminal.css; change `DOCK` with them. Test: tests/test_agent_manifest.py (the check passes; the manifest equals the running server's `tools/list` and its read-only flags; a read-only tool is answered without the outside-agent question and run_command is not). The window writes it when the person chooses Enable Content for the workbook's macros (`vba/trust.ts`) and clears it with Forget. Running a script by hand is unchanged. With the macro level "Enable all", triggers still wait for the per-workbook Enable Content; noted for the owner.
- services/pyrun_child.py :: `shield`, `guarded_import`, `DENY`, `HIDDEN`, `INSPECT`, `LIST`, `ROOTS`, `audit`, `eval_attribute`; services/pysand.py :: `status` (2026-11-18) · what Python cells and handlers now refuse. Code gets each allowed module (and pd, np) as a stand-in that hands out the module's own functions, classes and values; an attribute whose value is a module is refused unless it is a submodule of the same package, and the submodules in `HIDDEN` (pandas internals, numpy's ctypes and stride helpers, test and build helpers) are refused too. `import` and `from ... import` go through the same stand-ins, so they refuse the same names; `import a.b as c` and `import collections.abc` now work (before, the guarded import returned the leaf module and both failed). `operator.attrgetter`, `operator.methodcaller` and `string.Formatter` are refused. The source check also refuses frame, traceback, generator and code attributes (`INSPECT`), and pandas `eval` and `query` expressions refuse attributes that start with an underscore or are in `INSPECT` (the child wraps pandas' expression visitor). The audit hook now refuses folder listing (`os.listdir`, `os.scandir`, `glob.glob`) outside Python's own library folders; Python raises no audit event for `os.stat`, so that rests on the module stand-ins alone. Reads (and listing) are allowed only under the stdlib, platstdlib, purelib and platlib folders, with a separator after each so a sibling folder does not match; the prefix folders (on a source run the venv and the base install, with their bin and config files) are allowed only in a frozen build, where the prefix is the bundle. Lazy imports keep working because the interpreter's own listing and reading stay inside those folders. The Preferences and Python tab text now says: a time limit, a memory limit on Linux only (RLIMIT_AS is not enforced by macOS), no file writes, no reading or listing outside Python's own library, no child processes; README says the same and that Python cells do not run on Windows. Still open and unchanged: `datetime.date.today()`, tz data read from /usr/share/zoneinfo (refused before and after), handlers and the macro security level. These are restrictions, not a security boundary, as the README says. Test: tests/test_python_sandbox.py.
- services/agent_programs.py :: `PROGRAMS`, `find`, `status`, `open_terminal`, `MCP_URL_VAR`; routers/terminal.py :: `AgentBody`, `open_agent`; routers/claude_code.py :: `window_status` (`agents`); services/terminal.py :: `restart` (2026-11-19) · the family dock (frontend/src/dock) offers Codex and Cursor as tabs only when their programs are on this computer, so the engine says which are and starts them, as FormVis's engine does (its services/agent_programs.py at 38148cba), written in FormCel's own services. `codex` and `cursor-agent` are found on the engine's PATH, then by `command -v` in the login shell; `GET /api/claude-code/status` adds `agents: {codex, cursor}` with installed, path and the install line. `POST /api/terminal/agent {kind, cols, rows}` starts the program in a PTY tab of kind `codex` or `cursor` in the Workbooks folder, through the login shell with `exec` and the path quoted; 404 with "... is not installed on this computer." when it is not found, 422 for any other kind. The tab gets its own in-app token from `agents.mint` in the child's environment only (`FORMCEL_INAPP_TOKEN`, and `FORMCEL_MCP_URL` with this engine's `/mcp`), never on its command line; `terminal.close` already revokes the token in a session's environment, so it dies with the tab. Restart accepts both kinds. The route is a write and so behind the window key like every other (the write sweep in tests/test_window_key.py covers it: 161 write routes before, 162 after, all refused without the key). How each real program reads the token to reach `/mcp` (Codex's `mcp_servers`, Cursor's `mcp.json`) is not wired, as in FormVis. Test: tests/test_agent_programs.py.
- ../setup/agents.py :: `DOCK`, `DOCK_DIR`, `DOCK_MANIFEST`, `dock_files`, `check_dock`, `sync`, `check` (2026-11-19) · `frontend/src/dock/` is the family's shared module, copied whole from FormVis, and its `MANIFEST.json` (module version and each file's SHA-256) comes with it. `agents check`, `sync --check` and `sync` itself fail and name each file whose hash differs, or that is missing or extra, because a local edit of the shared folder is the one thing the port forbids. Unlike FormVis's sync, which writes `MANIFEST.json` from its files because FormVis is the source, FormCel's never writes it: the fix for a mismatch is to copy the module in again, not to re-hash it. `DOCK` is still declared, and its truth now lives in `frontend/src/dock/dock.ts` (the kinds a tab can have: chat, shell, claude, codex, cursor and the engine's read-only `agent` tab) with `frontend/src/dock-adapter.ts` (`tabs`) and `frontend/src/styles/terminal.css` (the bottom row and the right column); the names are the module's kinds, the same list FormVis declares, in place of the old "Terminal", "Claude-Code", "Chat". Test: tests/test_dock_module.py (the files match; an edited copy is named; the folder imports only itself and `@xterm/*`; the manifest's dock block; the one-time move of `formcel.terminal` run through node's type stripping, skipped without node).
- routers/automation.py :: `bearer` (2026-11-19) · the OpenAPI description of the REST token said "Calls are open when no token is set." Since the window key guard (`window_key.open_path`), `/api/v1` is exempt from the key only while a REST token is set, so with no token a read is answered and a write is refused with 403. The description now says so: "While no token is set, reads are answered and a call that changes anything is refused." Text only; `guard` is unchanged. Seen through `app.openapi()` and on the engine from source: no token, GET 200 and POST 403; token set, 401 without it, 200 and 201 with it. The Preferences note that said the same is corrected in the frontend log.
- routers/mcp.py :: `question`, `consent`, `CONSENT_SECONDS`, `ANSWERS`, `ALWAYS_COVERS`, `WITHDRAWN`; services/bridge.py :: `request_id`, `tell`, `call` (`request`) (2026-11-19) · engine side of the family dock's one dialog for outside agents, added before the frontend takes the next module version, so everything here is additive and the present window (which reads only `params.client` and answers `{allowed}`) behaves as before. The question is still the `/api/live` message `{t: "run", id, command: "__consent__", params}` sent to the newest window; `params` keeps `client` and gains `request` (the same value as `id`, made by `bridge.request_id` so the engine knows it before sending), `agent` (the client name announced at `initialize`, else the user agent, else "an outside agent"), `tool` ("run_command", the only tool that is asked about), `command` (the command id), `what` ("run the command " and the catalogue title, or the id when the catalogue has none), `answers` (`["deny", "once", "always"]`), `alwaysCovers` ("all": FormCel stores one yes for every outside agent, nothing per agent), `expiresIn` (seconds, `CONSENT_SECONDS`, 180 as before) and `expiresAt` (Unix seconds). Answers: `{allowed: false}` refuses and starts the ten-minute pause, as before; `{allowed: true}` turns Allow outside agents on, as before (this is "always"); `{allowed: true, once: true}` is new, runs this one call and stores nothing, so the next call asks again. When the question ends, every window gets `{t: "consent-withdrawn", id, reason}` (`bridge.tell`), reason `answered`, `expired` (nobody answered within the limit) or `closed` (the asked window went away); the present page ignores messages whose `t` is not `run`. Not done because it would change what the present window does: asking every window instead of the newest, queueing two questions (the present page answers the older one "Don't Allow" when a second arrives), and ending a waiting question when the switch is turned on in Preferences. There is no Blocked state in the engine (one sealed boolean, `agents.allowed`); it is left for the port. Seen on the engine from source through `/mcp` with two stand-in windows on `/api/live`: the fields above; deny refused and the next call was refused at once; once ran, left `allowed` false, and the next call asked again; allow without `once` ran, stored `allowed: true` (seal ok) and the next call ran unasked; with the limit set to 4 s and no answer the call was refused after 4.0 s and both windows got `expired`; closing the asked window gave the other one `closed`; a call with a tab's token was never asked. Test: tests/test_agent_consent.py.
- routers/mcp.py :: `agent_status`; services/agent_programs.py :: `report`, `_say`, `_version`, `_signed_in`, `tab_command`, `cursor_config`, `TAB_SERVER`, `PROGRAMS` (`keys`, `ask`), `open_terminal` (2026-11-19) · two more pieces of the dock's engine contract, additive. (1) `GET /api/agents/status` (`?fresh=true` skips the one-minute cache) answers `{claude, codex, cursor}`, each `{installed, path, version, signedIn, install, title}`, in one call; `install` is always the line to paste, also when the program is found (the older `agents` block inside `GET /api/claude-code/status` is untouched and still gives an empty `install` for a found program, because the present page reads it). Claude's part is `claude_code.info`. For Codex and Cursor the version is the first word that starts with a digit in the output of `--version`; signed in is true when one of the program's key variables is set (`OPENAI_API_KEY` or `CODEX_API_KEY`; `CURSOR_API_KEY`), else read from `codex login status` or `cursor-agent status`: "not logged in" false, "logged in" true, anything else null (cannot tell). No model call is made. The engine never calls `report` itself: only the route does, so nothing runs at engine start or page load; the route is a read behind the same local-origin rule as the terminal routes. (2) A Codex or Cursor tab is told where the engine's `/mcp` is and which variable holds its token, with the token itself still only in the child's environment. Codex gets two `-c` overrides, `mcp_servers.formcel_tab.url` and `mcp_servers.formcel_tab.env_http_headers` (header name to variable name), so the command line carries the variable's name and never its value. Cursor reads `.cursor/mcp.json` from its working folder, so `cursor_config` writes `mcpServers.formcel_tab` there (the Workbooks folder), mode 0600, with the header as the placeholder `${env:FORMCEL_INAPP_TOKEN}`; other entries in an existing file are kept and a file that does not parse is left alone. The server is named `formcel_tab` so it cannot collide with the `formcel` entry that `./formcel agents install` writes for the same programs. Seen with stand-in programs on the engine's PATH: the status with and without them; each tab started, its token in `/proc/<pid>/environ` and absent from `ps -eo args`, a call with it ran unasked, and after the tab closed the same token was asked like any outside agent; the Codex stand-in printed both overrides; the Cursor file was 0600 and held the placeholder. Not seen: the real Codex or Cursor reading these settings, their real `--version` and sign-in output, and whether Cursor asks before it uses a project server. Tests: tests/test_agent_programs.py.
- routers/mcp.py :: `wait_for_answer`, `consent` (`gone`), `call_tool` (`gone`), `RELOAD_SECONDS`, `BLOCKED`, `Allowed` (`choice`), `stored_choice`, `get_allowed`, `put_allowed`; services/agents.py :: `choice`, `blocked`, `set_choice`, `allowed`, `set_allowed`; services/seal.py :: `sealed`; services/claude_code.py :: `inapp_mcp_config`, `terminal_argv` (2026-11-19) · what module 2.0.1 of the family dock needs from the engine, in four parts. (1) A waiting question outlives its window. `consent` used to end with reason `closed` one second after the asked window went away, so a reload of the window refused the call. `wait_for_answer` now sends the same question (same id, same `expiresAt`) to the newest window again when one is connected, and gives up with `closed` only after `RELOAD_SECONDS` (10) with no window at all; the time limit still runs from the first asking. An answer from any window with that id counts (`bridge.resolve` never looked at the owner). (2) A caller that hangs up withdraws its question: while it waits, `wait_for_answer` asks `request.is_disconnected` every half second, cancels the bridge call and the windows get `consent-withdrawn` with the new reason `hungup`; nothing is stored and no pause starts. (3) Blocked. `agents.blocked` is a second stored flag beside `agents.allowed`; `seal.sealed` covers it only when it is true, so every seal written before stays valid. `GET /api/agents/allowed` adds `choice` (`ask`, `allowed`, `blocked`) and `PUT` takes `choice` beside the old `allowed` (which keeps Blocked when it turns Allowed off, and leaves Blocked when it turns Allowed on). `call_tool` refuses `run_command` with `BLOCKED` before it looks at the tab token, so Chat and the Claude Code, Codex and Cursor tabs are refused as outside agents are; the two read-only tools still answer, and the terminal routes are untouched (a shell is the person's). Without a valid seal a hand edit can take Blocked away, which lands on Ask, never on Allowed. (4) The MCP entry the engine writes for Chat and for a Claude Code tab is `formcel_tab` (it was `formcel`, the name `./formcel agents install` writes for outside use), and the tab's `--allowedTools` is `mcp__formcel_tab`; Codex and Cursor tabs already used that name. Removed from `consent`: `out = await bridge.call("__consent__", question(rid, client, cid), CONSENT_SECONDS, rid)` and `reason = "answered" if out.get("ok") else "expired" if time.monotonic() - asked >= CONSENT_SECONDS else "closed"`; from `put_allowed`: `return {"allowed": agents.set_allowed(body.allowed)}` (the answer now also carries `choice`, `seal` and `sealBroken`). Seen on the engine from source with the window in headless Chrome and an outside client on `/mcp`: a question still shown after the window reloaded, with its caller still waiting; the caller's connection closed and the dialog closed with it; Blocked refused an outside call and a call with a live tab token with the `BLOCKED` sentence while a shell tab still opened; the Claude Code stand-in printed `formcel_tab` in its arguments. Tests: tests/test_agent_consent.py, tests/test_agent_programs.py.

## v0.42.0 entries · the agent bridge, MCP, terminals and Claude Code, the agent kit, demos (2026-11-13)

Ported from formtxt (bridge), formtools (MCP shell, kit) and formvis (terminals, Claude Code), renamed for formcel. The commit of the same subject has the detail and what was run.

- services/bridge.py :: `attach`, `detach`, `resolve`, `call`; routers/live.py :: `live` · the `/api/live` socket the window answers. Message format is formtxt's: the engine sends `{t:"run",id,command,params}`, the window answers `{t:"result",id,ok,result|error}`. formtxt's `versions.agent_mark` is not ported.
- routers/commands.py :: `find`, `search`, `window_only`, `execute`, `describe_command`, `run_command` · `GET /api/commands?text=`, `GET` and `POST /api/commands/{id}` run through the bridge; `WINDOW_ONLY` refuses `terminal-toggle`, `terminal-new`, `claude-code`, `claude-chat` to agents. Removed from the GET reply: `"run": "Running a command needs the agent bridge (DEV_PLAN Phase 10)."`
- routers/mcp.py :: `dispatch`, `call_tool`, `consent`, `TOOLS` · Streamable HTTP MCP at `/mcp` with `list_commands`, `describe_command`, `run_command`, protocol versions 2025-11-25 down to 2024-11-05. services/agents.py :: `INAPP_TOKEN`, `is_inapp`, `allowed`, `set_allowed` · the per-run token (`x-formcel-inapp`, `FORMCEL_INAPP_TOKEN`, compared with `hmac.compare_digest`) names the dock's own Claude Code and skips consent. Outside agents: when `agents.allowed` in settings.json is off, the first `run_command` sends `__consent__` to the window and waits up to 180 s; a no holds for 10 minutes. `GET`/`PUT /api/agents/allowed`, `GET /api/mcp/status`.
- services/terminal.py, routers/terminal.py · PTYs at `/api/terminal` (list, open, `/claude`, resize, restart, delete, WS `/{id}/stream`), formvis's formats. The PTY import is guarded (`PtyProcess = None`), so an engine whose venv predates it still starts and the terminal answers with the install line. `document_folder()` is `DATA_DIR/Workbooks`.
- services/claude_code.py, routers/claude_code.py · `/api/agent/claude` (status, start, send, stop, permission, WS `/stream`) and `/api/claude-code/status`; the Claude Code tab runs the person's own install with `--allowedTools mcp__formcel`, the token only in the environment. `FORMCEL_CLAUDE_BIN` overrides the binary.
- main.py :: `lifespan` binds the loop and on shutdown stops Claude Code and closes every terminal; config.py :: `REPO_DIR`. All routes sit behind LocalGuard (it covers the WebSocket scope) and `origin_ok`.
- requirements.txt, requirements_macos.txt · ptyprocess 0.7.0 (ISC) and pywinpty 3.0.5 (MIT) with platform markers and NOTICE rows. The desktop and test requirement files install on top of these and need no lines.
- services/templates.py :: `SOURCES`, `listing` · `templates/demos.json` (three demo workbooks, 582 KB) is a source, and its "Demos" category stays out of the gallery. scripts/demo-workbooks.py :: `Builder` generates it through `Store` and `formcel_engine` from a fixed seed (two runs are byte-identical); all content is invented.
- Launcher and kit (no log of their own): `./formcel` is a case dispatcher (boot stays the default; `mcp`, `agents`, `cli`, `mcpb`, `help`), formcel.bat matches; setup/mcp_stdio.py, setup/agents.py (sync, check, install), setup/catalogue.py (`./formcel cli`), setup/mcpb.py with manifest (the build injects the version from frontend/package.json, so it is not a version site); `.mcp.json`, `.cursor/mcp.json`, `.codex/config.toml`, `.claude-plugin/plugin.json`; skills `formcel-driving` and `formcel-harness` mirrored to `.agents/skills`. CI runs `agents check` and `mcpb check`, and its shell-syntax loop skips folders.
- Open: backend/tests/conftest.py still has `WS_PATH = None` and `MCP_PATH = None`; pointing them at `/api/live` and `/mcp` would put both under the family guard tests. The stdio bridge has no `--attach` mode (the extension uses the `--url` form).

## v0.41.0 entries · review fixes (2026-11-12)

Each line names the file and symbol, then what changed and why. The commit of the same subject carries the full reasoning and what was run.

### Engine process and store

- services/store.py :: `Store._load` · takes `ENGINE` before `self.guard`, the order every other path uses. It was the one place that took them the other way round, so an import in one thread and a first open in another deadlocked the whole engine. kind: rationale.
- services/store.py :: `_write` · retries `os.replace` on `PermissionError` (Windows readers hold the file without FILE_SHARE_DELETE) and then raises a plain `OSError`, so routes do not report it as a protection refusal. Not reproduced on Windows.
- services/store.py :: `purge` · also removes `Versions/{id}/`; Delete forever left every saved version on disk.
- services/store.py :: `to_trash`, `restore_version` · hold `ENGINE` across the file move or copy and the `open.pop`, so a save already under way cannot undo them.
- routers/workbooks.py, printpreview.py, collab.py, share.py · the import, preview and event-stream handlers run their blocking engine and file work in a thread (`run_in_threadpool`, `asyncio.to_thread`); a large import stalled every route and keepalive.
- services/collab.py :: `csv_of` · clamps the range to the used extent, as `render_sheet` already does; a published CSV link with `range=A1:XFD1048576` looped over the whole grid under the engine lock.
- services/collab.py :: `Hub.leave`, routers/collab.py and share.py `events` · a subscription is removed only when the queue passed in is the one registered, so an old stream ending cannot unsubscribe the reconnect that reused its client id.
- engine_main.py :: `main` · handles `-I <script>` and `-m app.refresh_cli` before starting the server. In the frozen app `sys.executable` is the engine itself, so Python cells and the OS refresh schedule were launching a second engine server.
- engine_main.py :: `watch_parent` · watches the pid in `FORMCEL_PARENT_PID` when the shell sets it (POSIX: `os.kill(pid, 0)` every 2 s; Windows: `OpenProcess` and `WaitForSingleObject`). The direct parent is the onefile bootloader, which outlives a crashed shell. Without the variable the old behaviour stays.
- services/pysand.py :: `run`, `status` · on a non-POSIX system a PY cell answers a clear note; `os.killpg` and `resource` do not exist on Windows and the request failed with 500.
- services/gasrun.py, vbarun.py, jsfn.py, ocr.py · child output is decoded as UTF-8 with replacement and Windows children get `SYSTEMROOT`. Not reproduced on Windows.
- services/csvio.py :: `rows_of`, routers/workbooks.py · `csv.Error` becomes a `ValueError` with the line number and the routes answer 422.
- app/main.py · `OverflowError` from a negative sheet, row or column index answers 422 instead of 500.
- routers/automation.py :: `v1_put_values`, routers/queries.py :: `refresh_queries` · `PermissionError` from protected cells answers 403 and no longer stops the remaining queries.
- services/aiclient.py :: `save_settings` and the callers in appsettings.py, extmarket.py, ossched.py, pysand.py · one module lock around each load, modify and save, and a unique temp file; two concurrent settings writes could lose one or leave invalid JSON, which wiped the stored REST token.
- services/pquery.py :: `sqlite_table` · the path is percent-quoted in the `file:` URI, so `#`, `?` and `%` in a file name no longer open another file.
- services/hostcalls.py :: `resolve` · `OverflowError` joins the caught errors so one bad key does not fail the batch.

### File formats

- services/xlsx/protect.py :: `sheet_out`, `book_out` · the stored value is already the legacy hash, so it is set with `already_hashed=True`; openpyxl's plain setters hashed it a second time and the password stopped working after a save.
- services/xlsx/formulas.py, services/ods/formulas.py · the protected spans now cover single-quoted sheet names, so `'Filter (2)'`, `'Q1#2'`, `'a@b'` and `'a,b'` are no longer rewritten as function calls, anchors or separators on export.
- services/xlsx/reader.py :: `_value` · dates are converted with the 1900 epoch whatever the workbook's date system; a 1904 workbook opened four years early.
- services/xlsx/reader.py :: `read`, services/ods/__init__.py :: `read` · refuse an archive whose members unpack past the limit (zip bomb); ods also keeps a per-sheet budget of 2,000,000 cells for repeated rows and columns and notes what was left out.
- services/xlsx/writer.py, arrays.py, services/ods/__init__.py · characters XML 1.0 forbids are stripped from text on export; one control character failed the .xlsx save and produced an .ods that would not open.
- services/xlsx/imagefn.py :: `collect` · remote IMAGE sources are fetched only when external content is allowed in Preferences; `data:` sources are unaffected.
- services/ods/__init__.py :: `_value_attrs` · a number outside the date range under a date format is written as a float.
- services/xlsx/calcio.py, overlay.py, review.py · the per-sheet scanners accept every sheet part that is not a chartsheet, matching openpyxl, so a macro sheet or dialog sheet no longer shifts flags, shapes and comments onto the wrong sheet.
- services/xlsx/shapexml.py :: `_color`, services/xlsx/chartex.py · a colour read from a file is kept only when it is six hex digits.
- services/quotes/model.py :: `parse_date` · a numeric date text outside 1 to 2958465 is a bad argument.
- services/vba/mlz.py :: `compress` · a chunk whose compressed body is longer than the chunk is written raw; 4097 and 4098 byte bodies overflowed the 12-bit size field.

### Scripts and desktop shell (no log of their own)

- formcel :: exit trap · kills the process group, so uvicorn and vite stop with the launcher.
- frontend/boot_frontend.bat, engine/build_wasm.bat · the window starts after a first engine build (the called script changed the working directory) and a failed build stops the boot.
- engine/build_wasm, build_wasm.bat · copy the built engine from `CARGO_TARGET_DIR` when it is set.
- build_app :: `--clean` · removes the window's engine and reinstalls the Python engine module; build_app passes the Python it found to backend/oc_install as `FORMCEL_PYTHON`.
- src-tauri/src/main.rs :: `spawn_engine` · sets `FORMCEL_HOST=127.0.0.1` and `FORMCEL_PARENT_PID`.
- src-tauri/tauri.conf.json :: `bundle` · `license` is the SPDX id and `licenseFile` the path.

### Open, recorded and not changed in 0.41.0

- src-tauri/capabilities/default.json grants IPC to every 127.0.0.1 port; narrowing it needs a runtime capability once the port is known.
- src-tauri/tauri.conf.json has `csp: null`; a real policy needs checking against workers, wasm and inline styles.
- frontend/src/automation/scriptWorker.ts filters `import()` by source text only.

## v0.40.6 entries

### Windows install: failures stop it, a missing Tesseract does not
- refers-to: oc_install.bat; ../formcel_oc_install.bat; ../frontend/oc_install.bat
- kind: rationale
- logged: v0.40.6 · 2026-10-30

`oc_install.bat` stops with exit code 1 when the venv, its activation, the pip upgrade, the requirements, the engine module or its import fails, and ends with `exit /b 0` after the Tesseract checks. Tesseract is optional (only Data from a picture needs it), and before this the last command was `where winget`, which leaves ERRORLEVEL 1 on a machine with neither Tesseract nor winget, such as the Windows build runner. The batch returned that 1, `pushd backend && call oc_install.bat && popd` in `formcel_oc_install.bat` skipped `popd` and the window install, and `build_app.bat` stopped. pip runs as `python -m pip` so the venv's own interpreter is the one that installs. `formcel_oc_install.bat` now runs each side with `pushd`, `call`, then `if errorlevel 1` to `popd` and `exit /b 1`, so a failed side restores the folder and stops the install with a non-zero code, and it ends with `exit /b 0`. `frontend/oc_install.bat` stops when `npm install` or `engine\build_wasm.bat` fails and ends with `exit /b 0`.

### macOS engine signing for notarization
- refers-to: ../setup/freeze_backend :: needs_sign, sign_macho, sign_engine; ../src-tauri/entitlements.plist; ../src-tauri/tauri.macos.conf.json bundle.macOS.entitlements
- kind: rationale
- logged: v0.40.6 · 2026-10-30

On macOS the engine ships as a PyInstaller onedir folder under the app's Resources (`src-tauri/engine`), which Tauri does not sign, so every Mach-O in it has to carry a Developer ID signature with hardened runtime and a secure timestamp or notarization refuses the app. When `APPLE_SIGNING_IDENTITY` is set (formcompiler puts the certificate in a build keychain before the build) PyInstaller gets `--codesign-identity` and `--osx-entitlements-file src-tauri/entitlements.plist`. After the folder is copied to `src-tauri/engine`, `sign_engine` walks every regular file (symlinks skipped), deepest paths first so inner files are signed before outer ones, and re-signs any Mach-O that `codesign -dvv` reports as unsigned, ad hoc, without the `runtime` flag or without a `Timestamp=` line, with `codesign --force --options runtime --timestamp --entitlements` and the identity. The main `formcel-engine` executable comes last and is also re-signed when its entitlements lack disable-library-validation; then `codesign --verify --strict` must pass before the selfcheck runs. The plist allows `com.apple.security.cs.disable-library-validation` (the frozen Python loads extension modules from the folder) and `com.apple.security.cs.allow-unsigned-executable-memory` (ctypes and cffi callbacks); `bundle.macOS.entitlements` in `tauri.macos.conf.json` gives the app the same plist. Without `APPLE_SIGNING_IDENTITY` nothing changes: PyInstaller signs ad hoc and `build_app` passes the ad hoc `signingIdentity "-"` to Tauri.

- v0.39.6: `services/full_fonts.py` finds the five full variable fonts (the frozen window's `fonts/full`, else `frontend/public/fonts/full`) and `face(family, bold, italic)` returns a static instance at weight 400 or 700, every other axis at its default, made with fontTools' instancer and cached. `pdf_fonts._register` tries it before the Fontsource files, so exported PDFs embed glyphs from the full original font; a static instance embedded in a document is allowed by the OFL. The freeze now excludes psycopg, psycopg_binary (LGPL-3.0) and chardet, which the engine never imports in a desktop build, so NOTICE.md's claim that psycopg is never shipped is true of the bundle.

- v0.39.4: the owner chose the full regeneration. `conformance.json` is now the output of the fixed `tools/conformance_template/build.py` over the conformance run's `ms_examples.json` and `ms_results.json`: a Summary and 332 example sheets (743 cases, 683 compared, 4 names), up from 67. Same template id, fields and sheet shape as before; no column AE, and no cell equals any of the 569 page descriptions in `ms_examples.json`. Cases where FormCel's result differs from the page's, and prose-only results, show as such in the match column rather than being dropped. Not loaded through the service here, because `formcel_engine` was not built in this session.
- v0.39.3 (copyright C1): column AE, "Page description", is gone from all 67 example sheets (228 cells, the header included): it copied the function pages' explanations word for word. The owner chose both fixes. (b) The shipped file was rewritten once by a script the owner authorised, because it is one 81 KB line no hand edit can hold; the script only dropped AE and replaced the template's `description` and the Summary's note, so everything else is unchanged (no cell now equals any page description in `ms_examples.json`). (a) The generator `tools/conformance_template/build.py` writes 30 columns and the new wording, so a regeneration cannot bring AE back. A full regeneration now gives 332 sheets (743 cases, 37 failing and 13 prose-only among them), not the shipped 67, so the shipped file was not swapped for it. The Summary keeps the "Microsoft page" link column: a link is not a copy.
- v0.17.0: `conformance.json` was regenerated. TEXT exists now, so all 186 compared cases match. The generator's text and date tests also accept an exact match against the page's result as written, because a formula that returns text such as "11/26/2020" is not equal to the date typed in AB. The runner already compared text before value.

## v0.16.0 entries

### templates/conformance.json, services/templates.py · the Function conformance template
- refers-to: SOURCES, names_of, computed_preview, summary; Store.create
- kind: explainer

`conformance.json` is generated by `tools/conformance_template/build.py` in the planning sidecar from the conformance run's `ms_examples.json` and `ms_results.json`, and is not edited by hand. It holds one workbook:
- A Summary sheet counts cases, compared cases and matches per table, with a total.
- Then one sheet per Microsoft example table. The page's data is at A1; from row 2 come the formula (AA), the page result (AB), a match test (AC) and a note (AD). Since v0.39.3 there is no column AE: the page's own description is not copied.
- The match test is `ERROR.TYPE` equality for an error result, `ROUND` at the page's decimals for a number, `=` for a date or TRUE/FALSE, and `EXACT` for text, each inside `IFERROR(..., FALSE)`. These are the conformance runner's rules, so the workbook and the runner agree case for case (checked: 181 of 186 in both).

Templates may now carry `names` (`[name, refers]` pairs), defined after the sheets load; the LAMBDA page's four Name Manager definitions use this. A template whose preview area holds formulas gets its preview computed by the engine over the whole template (cross-sheet formulas included), cached per template. The other templates hold no formulas there and keep the raw preview.

## v0.12.0 entries

### services/store.py, routers/workbooks.py · workbook names
- refers-to: Store._write, Store._load, Store.get, Store.set_name; PUT /api/workbooks/{id}/names
- kind: explainer

`workbook.json` gains a top-level `names` list of `[name, refers]` pairs, written from the engine's `names()`. A file without it opens as before. On open, each name is defined after every sheet's cells are loaded; a name the engine refuses is skipped rather than failing the whole file. `PUT /api/workbooks/{id}/names` with `{name, refers}` defines or replaces a name, and an empty `refers` removes it. A name the engine rejects is a 422 carrying the engine's reason. `GET` returns the list so the window can load it into its own engine.

---

## Org-navi-map

```
backend/
├── requirements.txt / requirements_macos.txt   fastapi, uvicorn, maturin
├── oc_install(.bat)        venv, requirements, then the Rust engine as formcel_engine
├── boot_backend(.bat)      uvicorn on FORMCEL_HOST:FORMCEL_PORT, default 127.0.0.1:8199
└── app/
    ├── main.py             FastAPI app, /api/health, /api/version, mounts the routers
    ├── config.py           host, port, data folder and its subfolders
    ├── version.py          VERSION
    ├── routers/workbooks.py   /api/workbooks, /api/trash, /api/templates
    ├── routers/commands.py    /api/commands, published by the window
    ├── services/store.py      .fcel files, open workbooks held in the Rust engine
    ├── services/templates.py  the template catalogue
    └── templates/             native.json (6 made for FormCel), formmd.json (28 from form.md)
```

## v0.3.0 entries

### services/store.py · the .fcel file
- refers-to: app/services/store.py :: Store._write, _read
- kind: explainer
- logged: v0.3.0 · 2026-10-21

A zip with `mimetype` and `workbook.json`: format "fcel", version 1, id, title, created, modified, template, an 8 by 6 preview of the first sheet for Home, and each sheet's name and cells as [row, col, text]. Written to a `.fcel.tmp` and moved over the old file, so a crash mid-write leaves the last good copy. Cells are stored as their display text until Phase 2 adds formulas and types.

### services/store.py · one engine per open workbook
- refers-to: app/services/store.py :: Store._load, edit
- kind: rationale
- logged: v0.3.0 · 2026-10-21

The engine process keeps each opened workbook in a `formcel_engine.Workbook` (the Rust core) and applies the window's edits with `load`, which records no undo step: history lives in the window. Every edit batch rewrites the file; the window batches keystrokes for 400 ms.

### services/store.py · ids and paths
- refers-to: app/services/store.py :: Store.path
- kind: warning-context
- logged: v0.3.0 · 2026-10-21

Ids are 12 hex characters; `path` refuses anything that is not alphanumeric, so no request can name a file outside `Workbooks` or `Trash`. Checked: `..%2F..%2Fetc` and `zz..zz` both answer 404.

### services/store.py · listing, not list
- refers-to: app/services/store.py :: Store.listing
- kind: warning-context
- logged: v0.3.0 · 2026-10-21

The method was first called `list`, which shadowed the built-in inside the class, so the later annotation `list[tuple[...]]` raised at import and the reloading server stopped answering. Renamed.

### templates/formmd.json · how it was made
- refers-to: app/templates/formmd.json
- kind: explainer
- logged: v0.3.0 · 2026-10-21

Exported from form.md 0.46.0 by a scratch exporter placed inside a copy of `internal/templates` (the package keeps rows unexported): 28 templates, 84 sheets, 2,451 rows. Kept columns: title, text, number, select, status, multi-select, date, checkbox, email, url, phone, place, relation. Dates given as day offsets resolve against 2026-10-21. Formula columns are left out of the rows and kept per sheet under `formulas` for Phase 2.

### routers/commands.py
- refers-to: app/routers/commands.py
- kind: todo
- logged: v0.3.0 · 2026-10-21

The window PUTs its command catalogue at start and GET lists it; running a command needs the agent bridge (Phase 10).

## v0.7.0 entries

### Formulas are saved as typed
- refers-to: app/services/store.py :: Book.preview, _write, get; engine Workbook.cells, values
- kind: explainer
- logged: v0.7.0 · 2026-10-21

`Workbook.cells(sheet)` now returns each cell's input (a formula as `=...`), so `.fcel` files keep formulas and the window gets them back on open; the engine on each side recalculates. `Workbook.values(sheet)` returns computed results and feeds the Home thumbnails. Files written before v0.7.0 hold display text only and open unchanged. The window sends the formula text for every changed formula cell, so edits never replace a formula with its result on disk.

## v0.4.0 entries

### services/store.py · sheet views in the file
- refers-to: app/services/store.py :: Book.views, fit_views, _write, _load, sheet_op
- kind: explainer
- logged: v0.4.0 · 2026-10-21

Each sheet in `workbook.json` is now `{name, view, cells}`. The view holds what the window needs to show the sheet as it was left: row and column sizes, hidden rows and columns, frozen rows and columns, zoom and the tab colour. Files from v0.3.0 have no `view` and load with an empty one. `fit_views` keeps the list the same length as the sheets after any add, delete or move, and `sheet_op` moves a sheet's view with the sheet. A PATCH of a view merges into what is stored, so the window can send only the part it changed.

### services/store.py · shift
- refers-to: app/services/store.py :: Store.shift, routers/workbooks.py :: ShiftIn
- kind: rationale
- logged: v0.4.0 · 2026-10-21

Inserting or deleting rows or columns is sent as the operation (`POST /shift` with sheet, rows, at, n, insert), not as the thousands of cell edits it causes, and the engine process runs the same Rust shift as the window. The window chains the shift after any pending cell save, so the two never arrive in the wrong order.

### Threads
- refers-to: app/services/store.py :: Book.lock
- kind: warning-context
- logged: v0.4.0 · 2026-10-21

FastAPI runs these `def` routes on a thread pool, so one workbook is reached from several threads. Every call goes through `Book.lock`. Before v0.4.0 the Rust class refused cross-thread use and, with `panic = "abort"`, took the process down on the first request that landed on a new thread (see engine HASHOUT_LOG, #py). Checked after the fix: eight threads reading one workbook all answered.

## Table of contents

- [app/main.py](#main)
- [app/config.py](#config)

---

## app/main.py {#main}

### engine_info probe
- refers-to: app/main.py :: engine_info
- kind: explainer
- logged: v0.1.0 · 2026-10-21

Health writes "1,234.5" into XFD1048576, the last cell of the grid, and reads it back as 1234.5. That proves the Python build loaded, accepts the full grid and parses input, in one call. The window compares this engine version with its own wasm build.

### Optional import
- refers-to: app/main.py :: import formcel_engine
- kind: rationale
- logged: v0.1.0 · 2026-10-21

The process still starts when the Rust module is missing, so health can say so (`ok: false`) and the window can tell the person to rerun the installer, instead of the server failing to boot.

### app/main.py · .js, .mjs and .css keep their types on Windows
- refers-to: app/main.py :: the three mimetypes.add_type calls after the last import
- kind: rationale
- logged: v0.40.7 · 2026-10-31

Python's `mimetypes` takes file types from the Windows registry (`HKEY_CLASSES_ROOT\.js`, value `Content Type`) over its own table, and some installers and editors set `.js` to `text/plain`. On those PCs the engine served the built window's scripts as `text/plain`, WebView2 refused every module script under strict MIME checking, and the desktop window stayed blank; macOS, Linux, dev mode (Vite serves the page) and Windows PCs with the default value never showed it. The three calls pin `.js` and `.mjs` to `text/javascript` and `.css` to `text/css`, which covers `StaticFiles`, `FileResponse` and any direct `guess_type`. They sit after the last import, not above the imports: a module that re-reads the registry while importing cannot undo them, and no import follows a statement (E402). They look redundant off Windows; keep them. Repro on a Windows PC: `reg add "HKCU\Software\Classes\.js" /v "Content Type" /d "text/plain" /f`, then launch the rebuilt app; restore with `/d "text/javascript"`. Checked here: with the table poisoned to `text/plain` for js, mjs and css through `mimetypes.init(files=...)`, the three calls return `text/javascript`, `text/javascript` and `text/css`; `py_compile` passes. Not yet run on a Windows PC.

---

## app/config.py {#config}

### Local only
- refers-to: app/config.py :: HOST
- kind: rationale
- logged: v0.1.0 · 2026-10-21

Defaults to 127.0.0.1. A deployment that needs another address sets FORMCEL_HOST; the local default never listens on the network.

## app/services/store.py {#store-formats}

### Formats in the file
- refers-to: app/services/store.py :: _write, _load, get, set_formats; app/routers/workbooks.py :: set_formats
- kind: explainer
- logged: v0.18.0 · 2026-10-21

Each sheet in `workbook.json` gains `formats`, a list of `[row, col, code]`. Loading applies the formats before the cells, so a cell under `@` reads `007` back as text and not as 7. `POST /api/workbooks/{id}/formats` takes the same body as `/cells`; an empty code clears that cell's format. The window sends formats before the cells of the same change for the same reason.

### Styles in the file
- refers-to: app/services/store.py :: _write, _load, get, set_formats(styles=True); app/routers/workbooks.py :: set_styles
- kind: explainer
- logged: v0.19.0 · 2026-10-21

Each sheet also gains `styles`, a list of `[row, col, style]` in the engine's canonical style text. `POST /api/workbooks/{id}/styles` takes the same body as `/formats` and shares its handler; an empty style clears the cell. Row heights grown for wrapped or large text are saved through the sheet's view like any other row height.

### Merges in the file
- refers-to: app/services/store.py :: _write, _load, get, set_merges; app/routers/workbooks.py :: set_merges, MergesIn
- kind: explainer
- logged: v0.20.0 · 2026-10-21

Each sheet gains `merges`, a list of `[r0, c0, r1, c1]`. `PUT /api/workbooks/{id}/merges` replaces a sheet's whole list; the window sends it after any change that touched merges, including undo, because the engine process only replays inserts and deletes and would otherwise keep merges an undo restored.

### Theme and cell styles in the file
- refers-to: app/services/store.py :: _write, _load, get, set_look; app/routers/workbooks.py :: set_look, LookIn
- kind: explainer
- logged: v0.21.0 · 2026-10-21

`workbook.json` gains `theme` (the theme text) and `cellStyles` (one line per named style). They are loaded before the sheets so number formats from styles apply as cells load. `PUT /api/workbooks/{id}/look` replaces either or both. A file from before v0.21.0 opens with the FormCel theme and the built-in styles.

### Conditional formatting rules in the file
- refers-to: app/services/store.py :: _write, _load, get, set_rules; app/routers/workbooks.py :: set_rules, RulesIn
- kind: explainer
- logged: v0.22.0 · 2026-10-21

Each sheet gains `rules`, one line per rule in precedence order. `PUT /api/workbooks/{id}/rules` replaces a sheet's list; lines that do not parse are dropped on load rather than failing the workbook.

### Links in the file
- refers-to: app/services/store.py :: _write, _load, get, set_links; app/routers/workbooks.py :: set_links
- kind: explainer
- logged: v0.23.0 · 2026-10-21

Each sheet gains `links`, a list of `[row, col, target]` for links held by cells; links from HYPERLINK formulas live in the formulas. `POST /api/workbooks/{id}/links` takes the `/cells` body; an empty target removes the link.

### Templates with formatting
- refers-to: app/services/templates.py :: SOURCES, extras_of; app/services/store.py :: create
- kind: explainer
- logged: v0.24.0 · 2026-10-21

A template sheet may carry `formats`, `styles`, `merges`, `rules` and `links` in the same shapes as the file; `extras_of` hands them to `create`, which loads formats and styles before the cells so typed values are read with their codes, then merges, rules and links. `formatcheck.json` is the Formatting check, generated by `tools/format_check/build.py` in the planning sidecar from the number format cases the format pages give; its page results and codes are stored with a leading apostrophe so they stay text.

### Opening and saving .xlsx
- refers-to: app/services/xlsx/reader.py :: read; writer.py :: write; styles.py :: tokens_in, apply_out, colour_in, colour_out; theme.py :: theme_in, theme_out; formulas.py :: from_file, to_file; app/services/store.py :: import_xlsx, export_xlsx; app/routers/workbooks.py :: import_file, export_xlsx
- kind: explainer
- logged: v0.25.0 · 2026-10-21

`POST /api/import?name=File.xlsx` takes the file's bytes as the body (no multipart, so no extra dependency), reads it with openpyxl (MIT) and makes a new workbook; the answer is the workbook's meta plus `notes`, one line per kind of content left out with its count. `GET /api/workbooks/{id}/export.xlsx` writes the workbook as .xlsx.

Brought in and written out: sheets and their order, values (numbers, text, TRUE and FALSE, errors), formulas, number format codes, fonts, fills, borders, alignment, indent, wrap and rotation, the workbook theme's colours and fonts, cell styles (built-in and the workbook's own), merges, links, workbook names, freeze panes, column widths, row heights, hidden rows and columns, outline levels, zoom and tab colours. Left out for now and listed in the notes: conditional formatting, data validation, comments, pictures, charts, pivot tables, what-if data tables, chart sheets, print areas and hidden names, and names scoped to one sheet. Tables come in as plain ranges.

Formulas: files write newer functions with a prefix, `_xlfn.` and for FILTER, SORT and PY `_xlfn._xlws.` (MS-XLSX 2.2.3; the list is `future.json`, generated by `tools/xlsx_future/build.py` in the planning sidecar). XMATCH is not on that page; FormCel adds it. LET and LAMBDA parameter names are written as `_xlpm.name`, which is what Excel writes; no Microsoft page found says so, so it is FormCel's reading. Prefixes are removed on the way in and added on the way out, never inside quoted text. An array formula comes in as one formula in its first cell, which spills.

Values: text is written with a leading apostrophe only when FormCel would otherwise read it as something else (`formcel_engine.reads_as_text`), and never under a format with `@`. Dates come in as serial numbers with their code. The built-in short date (format 14, which openpyxl names `mm-dd-yy`) comes in as `m/d/yyyy`, FormCel's choice for the system short date the code stands for. Formats FormCel picked up from typing (a typed date or `5.50%`) are written as codes (`auto_formats`).

Sizes: a column `width` is in characters of the default font; 7 pixels each is the rule used both ways, so 8.43 characters (stored as about 9.14) is 64 pixels. Columns without a width get the file's default width up to column Z or the last used column. Row heights are points, 0.75 to the pixel. FormCel's own default column (100 px) and row (24 px) are written as the sheet defaults.

Styles: theme colours map from the file's index order (lt1, dk1, lt2, dk2, accents) to FormCel's slots; a tint becomes a percentage. Cell styles are written as named styles (Accent 1 as Accent1) and a cell keeps its own formatting over its style; on the way in, formatting a cell shares with its named style is dropped so the cell says `cs:Name` plus what differs. The default font of the file (font 0) counts as no font setting.

On export the full calculation flag is set, so Excel recalculates on open; cached values are not written. From v0.28.0, `@x` is written as `_xlfn.SINGLE(x)` (MS-IMPLICIT: older Excel shows the operator as `_xlfn.SINGLE()`) and `A1#` as `_xlfn.ANCHORARRAY(A1)`, and both are read back the other way. ANCHORARRAY is not on the Microsoft pages read (MS-SPILLOP, MS-IMPLICIT, MS-DANONDA, MS-XLSX functions); it is the name FormCel understands Excel to write. Text kept under merged cells is not written, since a merged cell shows only the contents of its upper-left cell (MS-MERGE).

### Conditional formatting in .xlsx
- refers-to: app/services/xlsx/cf.py :: rules_in, rules_out, dxf_tokens, dxf_out; reader.py :: read; writer.py :: write; store.py :: import_xlsx
- kind: explainer
- logged: v0.26.0 · 2026-10-21

Every FormCel rule kind maps to a rule type in the file: cellIs (with its eight operators), containsText, notContainsText, beginsWith, endsWith, timePeriod, duplicateValues, uniqueValues, top10, aboveAverage, the four blank and error types, expression, colorScale, dataBar and iconSet (3 arrows, 3 traffic lights, 3 flags, 3 symbols, 4 arrows, 5 arrows). Rules are read in priority order, so FormCel's top rule is the file's priority 1, and written in FormCel's order, which openpyxl numbers 1, 2, 3. A rule over several ranges becomes one FormCel rule per range, with formula references moved by `formcel_engine.offset`. A rule's format is a differential style: in the file a solid fill's colour sits in `bgColor`, not `fgColor`.

A cellIs value is a number, a quoted text or a formula; it comes in as the number, the text, or `=formula`. Text, date and blank rules carry a formula in the file as well as their type; FormCel writes `NOT(ISERROR(SEARCH("t",A1)))` and the like for the first cell of the range, and for dates the FLOOR, ROUNDDOWN, EDATE and WEEKDAY forms. These are the forms Excel writes as FormCel understands them; no vendor page gives them, and they are not read back (FormCel reads the type).

Left out with a note: rule types FormCel does not have, icon sets FormCel does not draw, average rules with standard deviations or "or equal", and scales or bars with theme colours. Icon cut-offs that are not percents become even steps, and scale points from formulas become lowest or highest, each with a note. Excel's data bar extension (negative bar colour, axis) is not read; openpyxl drops it.

Checked: all 19 rule forms in `tools/checks/xlsxcheck.py` come back unchanged after write and read. After LibreOffice 24.2 opens and re-saves the file, 18 of 19 come back unchanged. LibreOffice drops Stop If True, so that rule comes back without it.

### CSV, TSV and text files
- refers-to: app/services/csvio.py :: decode, sniff, rows_of, guess, preview, cells, write; store.py :: import_csv, export_text; app/routers/workbooks.py :: preview_file, import_file, export_text
- kind: explainer
- logged: v0.26.0 · 2026-10-21

`POST /api/import/preview?name=&delimiter=` reads a .csv, .tsv or .txt body and answers the separator, the encoding, the row count, a guess for each column and the first 12 rows. `POST /api/import?name=&delimiter=&text=0,3` makes the workbook; the columns listed in `text` keep every value as written. Separator sniffing is ported from form.md 0.46.0 (`internal/collection/csv.go` sniffDelimiter: the most common of comma, semicolon, tab and vertical bar in the first line), with .tsv always tab. Encoding: a UTF-8 or UTF-16 byte order mark, else UTF-8, else Windows-1252, which is named in the notes.

Values are read as if typed, so numbers, dates, percents and TRUE or FALSE become values. A column is suggested as Text when any value is a digit string with a leading zero or more than 15 digits, the values a General column would change. A value starting with `=` stays text and is counted in the notes: opening a file should not run what it contains.

Export writes the sheet's values as shown, UTF-8 with a byte order mark, CRLF line ends, comma or tab. One sheet per file; the file is named after the workbook, and the sheet when its name differs.

### OpenDocument spreadsheets (.ods)
- refers-to: app/services/ods/__init__.py :: read, write, _cell, _cell_style, _cell_xml; ods/formulas.py :: from_file, to_file, range_in; ods/numfmt.py :: to_style, from_style; store.py :: import_xlsx (kind ods), export_ods
- kind: explainer
- logged: v0.27.0 · 2026-10-21

FormCel reads and writes .ods itself, with the standard library's zipfile and ElementTree; no ODF library is added. Read: sheets, values by `office:value-type` (float, percentage, currency, date, time, boolean, string), formulas, number formats from the data styles in content.xml and styles.xml, cell formatting from automatic cell styles (bold, italic, underline, strike, size, font, colours, borders, alignment, wrap, indent, rotation), merges, links in text, column widths and custom row heights, hidden rows and columns, named ranges and named expressions. Repeated rows and cells are expanded up to 1,000 copies. Left out with notes: conditional formatting, comments; frozen panes (in settings.xml) are not read.

Write: one automatic cell style per distinct style and format, data styles converted from Excel codes (numbers, percent, currency, scientific, dates and times, elapsed hours, text). Codes with sections, colours, conditions, fractions, scaling or quoted text are written in a simpler form. Formula cells carry their current result, so a reader that does not recalculate shows the right value. Errors are written as text with `calcext:value-type="error"`, as LibreOffice writes them, and read back as errors. Conditional formatting is not written to .ods yet.

Formulas: OpenFormula writes references in brackets (`[.A1:.B2]`, `[$Sheet2.A1]`, `[$'My Sheet'.$A$1]`), separates arguments with `;`, writes inline arrays as `{1;2|3;4}`, and TRUE and FALSE as `TRUE()` and `FALSE()`. The `of:` prefix needs its namespace declared; without it LibreOffice reads every formula as Err:510. Newer functions: LibreOffice 24.2, converting an .xlsx, writes CONCAT, IFS and SWITCH as `COM.MICROSOFT.` names, DAYS, IFNA and XOR as they are, and the functions it lacks with their `_xlfn.` prefix. FormCel writes every function from the MS-XLSX list as `COM.MICROSOFT.` except those three, and reads all three spellings.

Checked (`tools/checks/odscheck.py`): every template written as .ods and read back shows 23,420 of 23,438 values the same (the rest are fraction and scaled formats written in the simpler form); LibreOffice 24.2 opens the same files and, saved as .xlsx, shows 23,360 of 23,438 the same; a LibreOffice-made .ods reads back with its formulas, sheet references, array constant, name, merge, link and formats.

### Legacy .xls
- refers-to: app/services/xls.py :: read
- kind: explainer
- logged: v0.27.0 · 2026-10-21

xlrd 2.0.1 (BSD) reads .xls files: values as last saved, number formats, merges, column widths, row heights, hidden columns and rows, and frozen panes. xlrd does not give formulas as text, so formula cells come in as their values, and cell formatting and names are not read; the notes say so.

### Macros in .xlsm
- refers-to: app/services/xlsx/reader.py :: macro_parts; writer.py :: write (vba); store.py :: _write, _macros, import_xlsx, export_xlsx; app/routers/workbooks.py :: export_text (xlsm)
- kind: explainer
- logged: v0.27.0 · 2026-10-21

When an opened file has `xl/vbaProject.bin`, the macro parts openpyxl knows to keep (`xl/vba`, VML drawings, form controls, `customUI`, ActiveX, EMF media) plus `[Content_Types].xml` and `_rels/.rels` are stored in the .fcel file under `macros/`. Download as .xlsm writes them back through openpyxl's own macro path, which adds the vbaProject relationship and the macro-enabled content type. FormCel never runs, reads or changes the macro code; a project whose sheets were renamed or removed may not match its code any more.

### PDF export
- refers-to: app/services/pdf.py :: write, _sheet, family; store.py :: export_pdf; app/routers/workbooks.py :: export_text (pdf)
- kind: explainer
- logged: v0.28.0 · 2026-10-21

`GET /api/workbooks/{id}/export.pdf?sheet=N` writes one sheet, `?scope=all` every sheet, with reportlab (BSD; its chardet dependency is LGPL-2.1, used unmodified as a separate package in the engine process). Pages are US Letter portrait with margins of 0.7 inch left and right and 0.75 inch top and bottom, FormCel's choice until Phase 12 brings page setup. The used range is cut into pages down, then across; a sheet wider than a page is scaled down to fit, to no less than half size. Each cell shows its value as FormCel shows it, with bold, italic, underline, strike, size, text colour, fill, borders (dashed, dotted and double drawn as such), alignment, indent, wrap, merges, conditional formatting colours and data bars. Rows with larger or wrapped text grow to fit, as in the grid. Gridlines are not printed. Not drawn yet: rotated and vertical text (drawn level), icon sets, pictures, headers and footers.

Fonts: the PDF needs a font file to show text beyond Latin-1. FormCel does not ship one; it looks for DejaVu Sans, Liberation Sans or Arial in the usual font folders on Linux, macOS and Windows, and falls back to the PDF's built-in Helvetica, which shows Latin-1 only. All text uses that one family; a cell's own typeface is not used.

### Password-protected .xlsx
- refers-to: app/services/crypto.py :: locked, unlock, lock; app/routers/workbooks.py :: import_file, export_locked
- kind: explainer
- logged: v0.28.0 · 2026-10-21

msoffcrypto-tool 5.4.2 (MIT, with cryptography and olefile) opens and makes password-protected Office files. An opened file that is an encrypted package and has no `x-formcel-password` header gets 401; a wrong password gets 403. The password travels in a header on the local connection, never in the address, and is not stored. `POST /api/workbooks/{id}/export.xlsx` with `{"password": ...}` answers the workbook encrypted with that password (Agile encryption, as msoffcrypto writes it). Encrypted .xls files open through the same path.

### Conditional formatting in .ods, ARRAYFORMULA in files
- refers-to: app/services/ods/cf.py :: rules_in, rules_out; ods/__init__.py :: read (cf_styles), write (cf_style, named_styles); xlsx/formulas.py :: unwrap_arrayformula
- kind: explainer
- logged: v0.29.0 · 2026-10-21

ODF 1.3 has no conditional formatting of this kind; LibreOffice keeps it in its `calcext:conditional-formats` extension, and FormCel reads and writes the same elements, as LibreOffice 24.2 writes them when it converts an .xlsx: `calcext:condition` with values such as `>5`, `between(a,b)`, `contains-text("t")`, `duplicate`, `top-percent(10)`, `above-average`, `is-error` and `formula-is(...)`; `calcext:date-is`; `calcext:color-scale`; `calcext:data-bar`; `calcext:icon-set`. A condition's format is a named cell style in styles.xml; FormCel writes one `FormCel_Rule_N` style per distinct format. Blank and not-blank rules are written as `formula-is(LEN(TRIM(A1))=0)` and the like, as LibreOffice writes them. The extension has no Stop If True and no reversed icons, and ODF has no theme, so those come back off and theme colours come back as fixed colours.

Checked (`tools/checks/odscf.py`): of 19 rule forms, 16 come back unchanged through FormCel's own .ods, 15 after LibreOffice reads FormCel's .ods and saves .xlsx, and 15 when FormCel reads a LibreOffice-made .ods.

ARRAYFORMULA is a FormCel function now (GS-ARRAYFORMULA); Excel and LibreOffice do not have it, so .xlsx and .ods files get the formula inside it, in parentheses, which dynamic-array spreadsheets compute the same way.

### The exit check tool
- refers-to: planning sidecar `tools/checks/corpus.py`
- kind: explainer
- logged: v0.29.0 · 2026-10-21

`python corpus.py FOLDER REPORT.md` (from backend/, venv active) opens every .xlsx and .xlsm in a folder as FormCel does, saves each again, reads the copy back and writes a report of import notes and every difference per file. Opening the copies in Excel and noting any repair prompt is the half of the Phase 4 exit it cannot do. Rehearsed on 36 .xlsx files written by LibreOffice 24.2 from the templates: 35 came back with no differences; the other has a LAMBDA name LibreOffice had already garbled, which FormCel leaves out with a note. LibreOffice reopens all 36 copies.

### Filters in files
- refers-to: app/services/xlsx/autofilter.py :: filter_in, filter_out, filtered_rows, _cond_in; app/services/store.py :: set_filter, _write, import_xlsx; app/routers/workbooks.py :: PUT /api/workbooks/{id}/filter; app/services/pdf.py; app/services/ods/__init__.py
- kind: explainer
- logged: v0.31.0 · 2026-10-21

The .fcel file keeps each sheet's filter as its engine text under `filter`; GET /api/workbooks/{id} returns them as `filters`, and PUT /api/workbooks/{id}/filter stores a new one sent by the window.

In .xlsx (MS-XLSX autoFilter) the filter is the sheet's autoFilter ref with a filterColumn per criterion: filters (values, blank), customFilters (and), top10, dynamicFilter aboveAverage and belowAverage, and colorFilter with a differential style holding the colour (cellColor 0 for text colour). Begins with, ends with and contains are written as equal or notEqual with `*` around the text, as Excel writes them, and read back the same way. Rows the filter hides are written hidden; on reading, hidden rows inside a filter that has criteria become the filter's rows and the rest stay hidden by hand. Date group filters, icon filters and saved sort states are left out with a note.

PDF leaves out rows a filter hides, as it does hand-hidden rows, and .ods writes them hidden. A filter in an .ods file is left out with a note; .ods files written by FormCel carry no filter.

### Data validation in files
- refers-to: app/services/xlsx/validation.py :: validations_in, validations_out, _list_in, _serial; app/services/store.py :: set_validations, _write, import_xlsx; app/routers/workbooks.py :: PUT /api/workbooks/{id}/validations; app/services/ods/__init__.py
- kind: explainer
- logged: v0.32.0 · 2026-10-21

The .fcel file keeps each sheet's rules under `validations`; GET returns them as `validations` and PUT /api/workbooks/{id}/validations stores the window's. In .xlsx each rule is a dataValidation: type whole, decimal, list, date, time, textLength or custom, the operator, formula1 and formula2, allowBlank, showInputMessage with promptTitle and prompt, showErrorMessage with errorStyle (stop, warning, information), errorTitle and error. A list of typed items is written as one quoted string (`"Low,Average,High"`) and a range as its reference. showDropDown is written only for lists and means the opposite of its name: 1 hides the arrow. Dates and times typed as text are written as serial numbers, so they come back as numbers. A rule with several ranges in its sqref becomes one FormCel rule per range. Rules in .ods files are left out with a note.

### Tables in files
- refers-to: app/services/xlsx/tables.py :: tables_in, tables_out, parse, ref_of; app/services/xlsx/writer.py; app/services/xlsx/reader.py; app/services/xlsx/autofilter.py :: filter_in af; app/services/ods/__init__.py; app/services/store.py :: set_tables; PUT /api/workbooks/{id}/tables
- kind: explainer
- logged: v0.33.0 · 2026-10-21

Tables are workbook-wide in the .fcel file (`tables`, the engine's lines) and PUT /api/workbooks/{id}/tables stores the window's. In .xlsx each table is a table part: displayName and ref, headerRowCount, totalsRowCount, tableStyleInfo with its four stripes and column options, one tableColumn per column with calculatedColumnFormula and, in the total row, totalsRowLabel or a custom totalsRowFormula. Formulas with structured references are written in the long qualified form (`Table1[[#This Row],[Qty]]`) from the engine's `file_formula`. A sheet filter over the table's header and data rows is written as the table's own autoFilter, since a sheet autoFilter on the same range is not valid; on reading, a table's autoFilter becomes the sheet filter when the sheet has none. Tables without a header row and table styles FormCel does not draw come in with a note. LibreOffice 24.2 opens a written table and computes `SUBTOTAL(109,Table1[Total])` and the calculated column. .ods has no tables here: formulas with structured references are written with plain absolute references (`plain_formula`).

### Floating objects in the .fcel and xlsx charts
- refers-to: backend/app/services/store.py :: Book.objects, set_objects; backend/app/services/xlsx/drawings.py :: objects_out, objects_in
- kind: explainer
- logged: v0.34.0 · 2026-10-21

Each sheet entry in workbook.json carries `objects`, a list of chart, picture, shape and text box records (position in sheet pixels, chart spec, picture as a data URL); `GET` and `PUT /workbooks/{id}/objects` read and replace them, and deleting or moving a sheet moves them with it. xlsx export writes column, bar, stacked, line, area, pie, doughnut, scatter, bubble, combo (bar plus line on a secondary axis) and radar charts with openpyxl.chart, anchored from the pixel position using the sheet's column widths and row heights, plus pictures; other chart types, shapes and text boxes are not written. xlsx import reads those chart kinds back (data range is the box around the series, title and category references) and pictures; a combo comes back as its bar part, and other kinds are counted in the import notes.

### Notes, comments, history, versions, publishing and the live channel
- refers-to: app/services/collab.py :: Versions, Hub, render_sheet, log_edit, changes; app/routers/collab.py; app/services/store.py :: edit, collab_edit, set_protection, restore_version, publish_sheet, published; app/services/xlsx/protect.py :: notes_in, notes_out, sheet_in, sheet_out, book_in, book_out
- kind: explainer
- logged: v0.34.0 · 2026-10-21

The .fcel keeps `collab` (notes by `sheet:row:col`, comment threads, the edit log, the shares) and `protection` (the engine's lines per sheet and for the workbook). Notes are one text per cell with author and time; a thread has an anchor cell, messages, a status (open or resolved) and an assignee. An @name in a message is matched against the people the workbook has seen (authors, assignees, windows now open) and the box under the message can assign the thread to the first person named (MS-COMMENTS, G-COMMENTS; FormCel's reading is that people are local names, not accounts). Rows and columns inserted or deleted move the notes and threads, and sheet moves and deletes remap them.

Every edit sent to POST /cells is checked by the engine with the user name in `x-formcel-user` and refused with 403 and the engine's message, then logged with time, user, sheet, cell, before and after; GET /history filters by sheet and rectangle (MS-SHOWCHANGES, G-HISTORY). Versions are copies of the .fcel under `Versions/<id>/`, made after a save at most once every five minutes and on demand; a version can be named, previewed (the typed inputs of a sheet) and restored, and a restore first keeps the current file as `Before restore` and then records the restored file as a new version (MS-VERSIONS). The newest 200 versions are kept.

Publish and Share by link both make a token for a sheet and the engine serves `/published/<token>` as a read-only HTML table with the shown values and bold, italic, underline, colours and alignment; `?embed=1` drops the heading for an iframe, and revoking makes the token answer 404 (G-PUBLISH, G-SHARE). The page is served by this computer's engine, so a link reaches other machines only if they can reach it. Presence and edits go over a server-sent events stream `/api/workbooks/{id}/events` with a POST for the cursor; other windows on the same workbook get the edit, the cursor, and collab, protection and share changes. This is limited to one engine process, so it is partial real-time co-editing.

In .xlsx, notes are written and read as cell comments (openpyxl), sheet protection as `sheetProtection` with each action's flag inverted as the file format does and the legacy password hash, cell Locked and Hidden as cell protection, workbook structure as `lockStructure`, and Mark as final as the `_MarkAsFinal` custom property. openpyxl has no protected ranges, so named per-person ranges and comment threads stay in the .fcel and are not written to .xlsx.

### Page setup, PDF layout and web page export
- refers-to: app/services/page.py :: clean, to_xlsx, from_xlsx, code_text; app/services/pdf.py :: _sheet, _pages; app/services/html.py :: write; app/services/xlsx/reader.py; app/services/xlsx/writer.py; PATCH /api/workbooks/{id}/sheets/{n}
- kind: explainer
- logged: v0.34.0 · 2026-10-21

Page setup is saved in each sheet's `view` in the .fcel under `page`: orient, paper (Letter, Legal, A4, A3, Tabloid), margins (normal 0.75/0.7, wide 1, narrow 0.25 side margins, or custom, six numbers in inches: top, right, bottom, left, header, footer), area, titleRows, titleCols, scale (none, fit-cols, fit-sheet, custom with pct), grid, heads, hf (header and footer left, center and right with the codes &P &N &D &A &F), rowBreaks and colBreaks (the 0-based index of the row or column that starts a new page). The window saves it with the existing view PATCH, which merges one level, so the grid's own view saves never overwrite it. In .xlsx it maps to page_setup (orientation, paperSize 1, 3, 5, 8, 9, fitToWidth and fitToHeight with fitToPage, scale), page_margins, print_options gridLines and headings, print_area, print_title_rows and print_title_cols, oddHeader and oddFooter, and row_breaks and col_breaks; the reader fills `page` back only when something differs from the defaults. pdf.py takes page size, margins, scale and area from it, repeats title rows and columns on every page that does not already show them, starts a page at each manual break, draws gridlines and row and column headings, and prints header and footer text with &P, &N, &D, &A and &F filled in; pages run down first, then across, and numbering restarts for each sheet (FormCel's reading). Scale none keeps the earlier behaviour of shrinking a wide sheet down to 50 percent, since that is what exports did before. Fit to one page uses the row heights before wrapped text grows them, so a sheet with much wrapped text can run a little over. The web page export (`html.py`, GET export.html with sheet or scope=all) writes one table per sheet with widths, hidden rows and columns left out, merges as rowspan and colspan, and bold, italic, underline, strike, size, text and fill colour, alignment and borders as inline CSS; it has a title, a language and a sheet list when there are several sheets. Sources: MS-MARGINS, MS-HEADFOOT (pages fetched; they name the controls and codes but give no numbers, so the margin presets and scaling rules are FormCel's reading of Excel).

### Locale, accessibility checker and the engine lock
- refers-to: app/services/store.py :: ENGINE, BookLock, neutral, set_locale, accessibility; app/services/a11y.py :: check, contrast; PUT /api/workbooks/{id}/locale; GET /api/workbooks/{id}/accessibility; app/config.py :: WINDOW_DIR; app/main.py
- kind: explainer
- logged: v0.34.0 · 2026-10-21

The engine's locale is process-wide, so `Book.lock` is now a context manager that takes one global re-entrant lock and sets the book's locale on entry; creating and importing run under en-US. This serialises engine work across books, which is fine for one person on one machine. The .fcel carries `locale`; the file's cell text is written and read in that locale, and changing the locale rewrites the file with the new text (values are numbers inside the engine, so nothing is lost). The accessibility endpoint follows Microsoft's checker categories: errors (missing alt text for objects listed in a sheet's `view.objects`, each `{id, kind, name, alt}`; no object type exists yet, so the list is empty until images or charts arrive), warnings (merged cells, text colour under 4.5 to 1 contrast on its fill, table headers that are blank or default named Column1), tips (default sheet names). FormCel tables always have a header row, so the rule for a table with no header row cannot fire. Severity per rule is FormCel's reading of MS-A11Y. FORMCEL_WINDOW_DIR, when set, makes the engine process serve the built window at /, which the desktop shell uses.

### Data connections, scripts in files, REST API and the model endpoint
- refers-to: app/services/webdata.py :: fetch, tables_of, lists_of, xpath, import_*; app/services/hostcalls.py :: resolve, split_key; app/services/pquery.py :: run, step, sqlite_table; app/services/scheduler.py :: refresh, due, tick; app/services/aiclient.py :: update, turn, assist, cell_answer; app/services/ranges.py; app/routers/automation.py :: /api/host/resolve, /api/queries/run, /api/web/tables, /api/settings/*, /api/ai/assist, /api/extensions, /api/v1/*; app/services/store.py :: Book.auto, _write, _automation, set_automation
- kind: explainer
- logged: v0.34.0 · 2026-10-21

Fetching happens only here. `POST /api/host/resolve` takes the keys the engine is waiting on and returns an encoded answer and a note for each. Pages are fetched with urllib (http and https only, 15 seconds, 10 MB) and cached in memory for five minutes; `fresh` skips the cache. IMPORTHTML reads tables and lists with html.parser; IMPORTXML and FILTERXML run a small XPath subset (child and descendant steps, names, `*`, `@attr`, `text()`, `[n]`, `[@a='v']`, `[contains(@a,'v')]`, `[child='v']`) over a tree built from the page, since no XML library with full XPath is installed. IMPORTRANGE takes a FormCel workbook id instead of a URL (GS-IMPORTRANGE says URL; FormCel's reading) and reads the range from the open engine copy of that workbook. =[Book2.fcel]Sheet1!A1 is not parsed; IMPORTRANGE is the way to reference another file. There is no IMPORTFEED.

Queries (Power Query like) run in `pquery.py`: a source (CSV, JSON, a web table, a sheet range of a workbook, a SQLite SELECT) becomes a table and the steps run in order: use first row as headers (columns whose values all read as numbers become numbers, as Power Query's automatic type change does), remove or keep columns, rename, filter rows, change type, sort, group by with count, sum, average, min and max, remove duplicates, top rows. The SQLite file is opened read only with `PRAGMA query_only` and only a single SELECT or WITH statement runs. A saved query has a target sheet and cell; refreshing writes the result and blanks the rest of the previous result. `scheduler.py` wakes every 15 seconds, and a query with `every` minutes is refreshed in the engine process while it runs; the window refreshes the same queries itself while a workbook is open, so a workbook shows fresh data either way.

Scripts, queries, buttons and settings are saved in the .fcel zip: `automation.json` and one `scripts/ID.ts` per script. `PUT /api/workbooks/{id}/automation` stores them and `GET /api/workbooks/{id}` returns them as `automation`. Scripts only run in the window (a Web Worker), so there are no server side scripts and no server side triggers; time triggers run in the window while a workbook is open.

The model endpoint and the API token live in `settings.json` in the data folder, written with mode 0600, never in a workbook; GET /api/settings/ai answers without the key. `aiclient.py` speaks OpenAI compatible chat completions and the Anthropic Messages API with two tools, read_range and propose_cells; proposals come back to the window and nothing is written until the user applies them. =AI(prompt, range) sends the prompt and the range as tab separated text and answers #N/A with a note when no endpoint is set or it fails. FormCel bundles no model. REST: `/api/v1/workbooks`, `/api/v1/workbooks/{id}/sheets`, and GET and PUT `/api/v1/workbooks/{id}/sheets/{sheet}/values?range=A1:C5` (sheet by name or index; `formulas=true` returns formulas). With a token set every v1 call needs `Authorization: Bearer TOKEN`; the routes the window uses stay open on 127.0.0.1. The OpenAPI page is at /api/docs and /api/openapi.json.
### PivotTables in files
- refers-to: app/services/store.py :: set_pivots, _write, _load, get; app/routers/workbooks.py :: set_pivots; PUT /api/workbooks/{id}/pivots
- kind: explainer
- logged: v0.34.0 · 2026-10-21

PivotTable definitions are workbook-wide in the .fcel file (`pivots`, the engine's lines, one per PivotTable) and PUT /api/workbooks/{id}/pivots stores the window's. The cells a PivotTable drew are ordinary cells, with the formatting the engine gave them, so they are saved by the usual cell routes. In .xlsx the PivotTable is written as plain values with that formatting (bold header band, bold totals, percent formats); no pivot cache or pivot table part is written, so Excel shows the numbers but not a PivotTable. Importing an .xlsx with PivotTables brings their cells in as plain values the same way. This is the first step: a real pivotCacheDefinition and pivotTableDefinition part is not written.
### What-if definitions in the .fcel
- refers-to: backend/app/services/store.py :: Book.whatif, set_whatif; backend/app/routers/workbooks.py :: set_whatif
- kind: explainer
- logged: v0.34.0 · 2026-10-21

Data tables, scenarios and the saved Solver model are lines of text the engine writes and reads; the backend keeps them as `whatif` in `workbook.json` and returns them from the workbook read, without interpreting them. `PUT /api/workbooks/{id}/whatif` replaces the list. The Python engine does not need them, so xlsx export leaves them out: data table results go out as the plain numbers they are, and Scenario Manager and Solver models have no xlsx part written by FormCel. FORECAST.ETS and its siblings are written with the `_xlfn.` prefix already listed in future.json.
### Watch list in the .fcel file
- refers-to: app/services/store.py :: Book.watches, set_watches, _write, _load, get; app/routers/workbooks.py :: WatchIn; PUT /api/workbooks/{id}/watches
- kind: explainer
- logged: v0.34.0 · 2026-10-21

The Watch Window's cells are kept in `workbook.json` under `watches`, a list of [sheet, row, col] triples (zero based). GET returns them as `watches` and PUT /api/workbooks/{id}/watches stores the window's list. Entries that are not three numbers long are dropped when the file is read. .xlsx and .ods files do not carry the list.
### Personal templates, hidden sheets and checkbox cells in files
- refers-to: app/services/store.py :: save_template, personal_templates, create_from_personal, app/routers/workbooks.py :: save_as_template, app/services/xlsx/writer.py, reader.py
- kind: explainer
- logged: v0.34.0 · 2026-10-21

Save as template (MS-SAVETPL) writes the workbook's `.fcel` into `Templates/` beside `Workbooks/`, with the chosen name and description inside; `GET /api/templates` lists them first, in a Personal category, and creating a workbook from an id that starts with `my-` copies the saved file under a new id. Filter views, slicers and the hidden flag are kept in each sheet's `view`, which the sheet PATCH already merges, so they are saved in the `.fcel` with no new route. A hidden sheet is written as `sheet_state = hidden` in .xlsx unless every sheet is hidden, and a sheet that is not visible in an .xlsx comes in as hidden (MS-HIDESHEET). Checkbox validation cells are not written as data validation in .xlsx; their TRUE and FALSE values are written as booleans.

## v0.35.0 entries

### The .xlsx writer's passes
- refers-to: app/services/xlsx/writer.py :: write; calcio.py, pivots.py, props.py, review.py, chartex.py, overlay.py
- kind: explainer
- logged: v0.35.0 · 2026-10-21

openpyxl cannot write several parts Excel uses, so after `wb.save` the package goes through post-processing passes in a fixed order: calcio.finish (cm attributes on dynamic array anchors, metadata.xml, ignoredErrors), pivots.finish (x14 pivotShowAs for the newer Show Values As choices), props.patch_app (docProps app.xml), review.finish (threaded comments, persons, protectedRanges), chartex.inject (cx: chart parts in mc:AlternateContent) and overlay.finish (xdr:sp shapes and text boxes, descr alt text, x14 sparkline groups). Each pass reads the zip it is given and keeps every part it does not own. The reader mirrors them: calcio.scan, chartex scan (imported as scan_charts), overlay.Package, review.threads_in and ranges_in, pivots_in, whatif_in, read_props. Sheet-scoped names come in as `'Sheet'!Name`, except the solver_ names, which whatif_in reads.

### Pivots, scenarios and data tables in .xlsx
- refers-to: app/services/xlsx/pivots.py, whatif.py; app/services/store.py :: import_xlsx, export_xlsx
- kind: explainer
- logged: v0.35.0 · 2026-10-21

Each engine pivot gets its own cache (definition and records, shared items only for text and axis fields) and a pivotTable part with refreshOnLoad. Date groups follow Excel's model: the finest unit on the original field with par to the next unit, coarser units as databaseField=0 cache fields. Data tables are written as dataTable formulas on the first interior cell, scenarios as worksheet scenarios, the Solver model as solver_ names; whatif_in reverses all three and reads the cached first cell of each table from a data-only load. The what-if state lives in Book.whatif lines.

### Calculation state, arrays and external links
- refers-to: app/services/calcstate.py, xlsx/calcio.py, xlsx/arrays.py, xlsx/extlinks.py, services/extbooks.py, routers/workbooks.py :: calc_command
- kind: explainer
- logged: v0.35.0 · 2026-10-21

calcstate.save and restore carry the engine settings text, the CSE array areas and the external cache in workbook.json. POST /calc accepts only the verbs that change state from the window (WINDOW_VERBS) so the engine process mirrors the window. calcPr, refMode and iteration settings round-trip in .xlsx. Sheet XML is scanned with regular expressions, not an XML parser, so hostile files cannot expand entities. External references resolve through hostcalls to extbooks, which finds a library workbook by title or id.

### Sharing on the LAN, notifications, chat and offline
- refers-to: app/services/sharing.py, routers/share.py, services/share_page.html, services/collab.py, services/store.py :: edit, record_access
- kind: explainer
- logged: v0.35.0 · 2026-10-21

The LAN listener is a second uvicorn server on a thread, started only by PUT /api/lan, serving only the token routes; the window's engine process stays on 127.0.0.1 (FORMCEL_LAN_PORT, default 8200). `grant(token, need)` is the single permission gate for view, comment and edit links. Guest edits go through store.edit, so protection, history, notifications and the live event stream apply unchanged. Notifications, watched ranges, chat, access log and chips are kept in the collab block of the .fcel; the access log flushes at most every 15 seconds. share_page.html is served outside the window and keeps its own z-index properties. Threaded comments carry uuid5 ids so a re-export is stable; protected-range people are kept in custom document properties because Excel's descriptor needs Windows account ids.

### Legacy .xls formulas and styles
- refers-to: app/services/xlsformula.py, xlsstyle.py
- kind: explainer
- logged: v0.35.0 · 2026-10-21

FORMULA and SHRFMLA records are decompiled with xlrd's own decompiler from the Workbook stream (sheet substreams found by BOUNDSHEET offsets); formulas it cannot decode stay as values and are counted in the import notes. xf records map to FormCel style tokens through book.colour_map.

### Queries, databases, OCR, Python cells, custom functions, extensions
- refers-to: app/services/pqx.py, ocr.py, pysand.py, jsfn.py, extpkg.py, offline_ai.py, scheduler.py, routers/automation_x.py
- kind: explainer
- logged: v0.35.0 · 2026-10-21

pqx.py extends Power Query (split, merge, fill, replace, pivot, unpivot, custom column, merge and append queries, Excel and folder sources); the custom column language is translated to a Python expression and walked against an AST whitelist, never eval'd. Database sources use read-only sessions and allow a single SELECT; psycopg (LGPL) is imported lazily, server side only. ocr.py runs an installed tesseract with TSV output and rebuilds columns from word positions. pysand.py runs PY cells in `python -I -S` with CPU, memory, file and process limits and AST checks, only when the owner turned Python cells on. jsfn.py runs window-compiled @customfunction scripts in a node vm context. extpkg.py installs manifest packages from a folder or zip with traversal and size checks. offline_ai.py gives rule-based cleaning and chart or pivot plans when no model endpoint is set. automation_x.py is included into the existing routers so main.py is unchanged.

### Charts, shapes and accessibility in .xlsx
- refers-to: app/services/xlsx/chartex.py, chartstyle.py, drawings.py, overlay.py, services/a11y.py
- kind: explainer
- logged: v0.35.0 · 2026-10-21

chartex.py writes histogram, box and whisker, waterfall, funnel, treemap, sunburst and region map as cx: parts with the 2014 chartEx relationship and content type; FormCel-only kinds (gauge, scorecard, org, timeline) travel as a base64 JSON tag in the frame title with a column chart fallback. The chartex XML follows the published schema but has not been opened in Excel yet. chartstyle.py maps colours, axis formats, log scale, gridlines, label formats, fills, trendlines and error bars. A chart range that is a defined name is resolved before writing. a11y.check reads the real object lists and returns fix data.

### Document properties and sheet copies
- refers-to: app/services/xlsx/props.py, store.py :: properties, set_properties, copy_sheet
- kind: explainer
- logged: v0.35.0 · 2026-10-21

docProps core is written through openpyxl and app.xml patched after save. Copying a sheet goes through the store so names collide into "Sheet (2)" style names.

## v0.36.0 entries

### More .xlsx passes and parts
- refers-to: app/services/xlsx/slicers.py, chartsheets.py, prints.py, pivotchart.py, richdata.py, shapexml.py, overlay.py, writer.py, reader.py
- kind: explainer
- logged: v0.36.0 · 2026-10-22

The writer's passes keep their order (calcio, pivots, properties, review, chartex, overlay); new parts hang off them: slicer caches and slicers with the x14 and x15 extensions, chart sheets, print areas and titles from page setup, pivot chart sources and drop-zone options (pivotchart.attach and mark when the chart part is made, finish after the zip), in-cell pictures as Excel rich values (rdrichvalue, structure, types, richValueRel, metadata merged with the dynamic array metadata, vm on the cell; only empty cells take one). shapexml.py is the single builder and parser for shapes: angles in 60000ths of a degree, widths in EMU, DrawingML dash names, connectors as cxnSp; a button is a roundRect named Button with its macro. The reader unbinds pivot charts before slicers are read.

### OpenDocument filters and validation, legacy .xls records
- refers-to: app/services/ods/filters.py, ods/valid.py, services/xlsrecords.py
- kind: explainer
- logged: v0.36.0 · 2026-10-22

.ods filters are table:database-range with table:filter (multi-value filters as filter-set-item children, the form LibreOffice writes; no data-type on conditions, which LibreOffice reads as empty) and filtered rows hidden with visibility filter; filter kinds with no ODS form are written as the rows they show and noted. Validations are table:content-validations with content-validation-name on cells (capped at 200,000 cells). .xls conditional formats, validations, array and table formulas and simple charts are parsed from BIFF8 records beside the 0.35.0 formula reader.

### Paste and PDF import, spelling
- refers-to: app/services/tabular.py, spell.py, routers/spell.py; app/dictionaries/
- kind: explainer
- logged: v0.36.0 · 2026-10-22

Pasted HTML tables honour colspan and rowspan; PDF tables come from pdfplumber word positions (lines by y, cells split at gaps over 0.7 of the text height, columns from merged x intervals), keeping leading zeros as text. Spelling expands the hunspell en_US affixes (about 166,788 forms) and keeps a per-user dictionary at DATA_DIR/user-dictionary.txt; it lives in the engine process because the word list is data.

### Queries, databases, schedules, OCR, marketplace, REST
- refers-to: app/services/mtext.py, qgraph.py, qparams.py, qtable.py, ossched.py, extmarket.py, ocrprep.py, ocrtable.py, routers/restapi.py, restmodels.py
- kind: explainer
- logged: v0.36.0 · 2026-10-22

Queries round-trip as M-like text (steps with no Power Query equivalent as FormCel.Step records). Refresh order follows the query dependency graph. Parameters fill {{name}} tokens, and in SQL they are bound as driver parameters for @name after a quote and comment aware scan, so values are never pasted into statements; one read statement only. A loaded table is resized to the result on every refresh through the engine's own table line, headers first. The OS schedule switch writes a systemd user timer, a launchd agent or a Task Scheduler entry running `python -m app.refresh_cli`, which exits when the engine process is already up. The marketplace requires a SHA-256 per package and checks Ed25519 signatures against a pinned key. REST resources map onto the engine's wire lines so the API and the window write identical data. OCR removes ruling lines, places tesseract words in rows, cuts columns at empty projection gaps or ruling lines, and merges headings that straddle cuts.

### Apps Script, Python cells, add-in metadata, offline assistant
- refers-to: app/services/gas_runner.js, gasrun.py, gastriggers.py, pyrun_child.py, pyxl.py, extpkg.py, hostcalls.py :: py_order, memo; offline_ai.py; extbooks.py
- kind: explainer
- logged: v0.36.0 · 2026-10-22

Apps Script runs in a node child of the engine process with its state in the automation block; triggers tick every 15 seconds in the scheduler, also with no window open. Python cells run in a separate process (pyrun_child with xl() from pyxl) with resource limits and no network, ordered by sheet position. Add-in manifests give function metadata for tips and Insert Function. With no model endpoint set, AI() and the assistant answer a fixed set of requests by rule (sentiment, extraction, summaries, totals, templates) and say so; the cleaner leaves real dates alone. External references read files on disk (path folder, data folder, working directory) through pqx.file_table before falling back to the library by name; a missing source gives #REF! so cached values stay.

### Round three: query tables, IMAGE rich values, Python order, streaming functions
- refers-to: app/services/xlsx/qtables.py, imagefn.py, richdata.py; services/pyorder.py, jsfn.py
- kind: explainer
- logged: v0.36.0 · 2026-10-22

Loaded queries are written to .xlsx as tables of type queryTable with queryTable parts and connections.xml; the query steps are not stored there, so Excel shows the data but cannot re-run the query. Cells whose engine value is the IMAGE marker are written as cached rich values (a local image for data URIs, a web image otherwise) with the _xlfn.IMAGE formula kept. Earlier =PY cells run first in the same namespace so a later cell sees their names. The node runner for custom functions has timers, waits for the first result up to 3 seconds and then exits, so streaming functions return a value in the engine process.

## v0.37.0 entries

### Packaged engine, print preview, settings and secrets
- refers-to: engine_main.py, routers/printpreview.py, routers/settings_app.py, services/appsettings.py, services/secrets.py
- kind: explainer
- logged: v0.37.0 · 2026-10-22

engine_main.py is not named formcel_engine.py because that name would shadow the extension module; it binds a free port and sets config.PORT and FORMCEL_PORT once started, since the OS scheduler reads them. Print preview renders page N of the PDF export with pypdfium2 (now pinned in requirements.txt). Keys and tokens go to keyring when a system store exists, else to the settings file as before. Web functions, GOOGLEFINANCE and STOCKHISTORY return #N/A with a note when Preferences, Trust Center blocks external content.

### VBA project container
- refers-to: services/vba/mlz.py, cfb.py, project.py, service.py; routers/vba.py
- kind: explainer
- logged: v0.37.0 · 2026-10-22

The dir stream's project information and references are kept verbatim on rewrite so references to Office, Excel, MSForms or other libraries survive; a new project writes stdole, Excel and Office references (Excel resolves them by GUID). Modules are written at MODULEOFFSET 0 with a version-independent _VBA_PROJECT and no performance cache, so Excel recompiles from source. A raw chunk is used only when a compressed 4096-byte chunk would not fit. Sheet code names are kept in macros/fc/codenames.json. The compound file writer handles up to 109 FAT sectors (about 7 MB) and raises a clear error beyond that. UserForm designer storage is preserved but not editable; signature streams are neither read nor written.

### Data Model and data types in files
- refers-to: services/xlsx/datamodel.py, services/xlsx/datatypes.py, services/xlsx/writer.py, services/quotes/*, routers/quotes.py
- kind: explainer
- logged: v0.37.0 · 2026-10-22

The model is stored as lines in the .fcel document. In .xlsx, CUBE formulas get cached values, connections.xml gains ThisWorkbookDataModel and the definition goes into a customXml item; Excel sees formulas and values but not a refreshable model. Writer finishing order is now calc, pivots, app, review and objects, slicers, queries, model, data types, chart sheets. Data type cells are written as display text and plain formulas with a formcel/datatypes.json part that, since 0.40.0, lists the records once and each cell's record id (Excel's richData is not written); field formulas use _xlfn.FIELDVALUE. Quote providers (Stooq, Alpha Vantage, Finnhub) need the user's key and ECB rates are free; settings live under "quotes" in settings.json and keys never enter a workbook.

## v0.37.1 entries

### Installer proves the engine loads; desktop requirements
- refers-to: oc_install, oc_install.bat, requirements_macos.txt, requirements_desktop.txt, requirements_desktop_macos.txt
- kind: explainer
- logged: v0.37.1 · 2026-10-22

oc_install reinstalls the engine module every run (--force-reinstall --no-deps, so a broken wheel from an earlier toolchain never survives) and imports it at once; if the import fails it prints the error and stops, rather than letting ./formcel start a server that dies at import with the window showing an empty Home. requirements_macos.txt must carry every pin in requirements.txt; 0.37.0 missed pypdfium2 and keyring there. PyInstaller for the desktop build lives in requirements_desktop*.txt, installed by setup/install_desktop or build_app.bat only.

## v0.38.0 entries

### Document templates
- refers-to: services/templates.py (doc_of, doc_sheet, visuals), services/store.py (create_from_doc), templates/gallery_*.json, routers/tplthumb.py
- kind: explainer
- logged: v0.38.0 · 2026-10-22

A template entry may carry "doc", a whole workbook document in the .fcel format; create writes it as a new workbook and opens it through the normal loader, so charts, sparklines, tables, validations, views and formats arrive exactly as authored and stay tied to their ranges. gallery_*.json files load after the four older sources and replace entries with the same id (the 14 Data & charts templates replace their formmd.json rows this way). They are generated data, made by building each workbook for real and exporting it with the sidecar's tools/templates/to_template.py; the sidecar's check_templates.py creates every template and fails on any error value or empty chart series (76 templates, 225 charts, 135 sparklines, 0 failing at release). The thumb endpoint builds a template in an engine and returns chart specs with their ranges as raw matrices.

### Range values are numbers
- refers-to: services/ranges.py (grid, DATE_LIKE)
- kind: explainer
- logged: v0.38.0 · 2026-10-22

grid(..., "typed") used to parse the displayed text, so a number with a currency or percent format came back as text. It now takes numbers from the engine's raw_values and keeps the displayed text only for cells whose display looks like a date or time (a digit, a separator / - :, a digit; or a month name), which is what Apps Script, Python cells and Power Query expected before.

### Fonts on the engine process
- refers-to: services/sysfonts.py, routers/fonts.py, services/pdf_fonts.py, services/pdf.py
- kind: explainer
- logged: v0.38.0 · 2026-10-22

GET /api/fonts scans the operating system's font folders (fc-list on Linux when present) and reads family names from the name tables of TTF, OTF and TTC files with a small reader, cached; no new dependency. PDF export embeds a used font when its file is found, else a bundled face converted from WOFF

## v0.40.0 entries

### Records in the .fcel and in .xlsx
- refers-to: services/records.py, services/store.py (_write, _build, get, set_chips, set_records, copy_sheet), routers/workbooks.py (cellchips, records), services/xlsx/datatypes.py, xlsx/reader.py, xlsx/writer.py
- kind: decision
- logged: v0.40.0 · 2026-10-23

workbook.json gains a top-level "records" list (id, kind, entity, provider, at, fields as name, tag, value), format version 2, and each sheet's "chips" now carry the id. Records load before sheets, so cells resolve at once; a file whose chips still carry whole records loads through the engine's conversion and is written in the new form on the next save. POST /api/workbooks/{id}/records and the records field of cellchips take the window's changes as id, kind and v1 text. copy_sheet carries the records its chips use. The .xlsx part formcel/datatypes.json is version 2: records once, and per cell sheet, ref, kind, label and record id; the reader still takes version 1 cells whose value is the whole record. Display text, FIELDVALUE formulas and the hyperlink handling did not change. Not checked in another spreadsheet application. to TTF, else falls back to Helvetica and names the missing fonts in the X-FormCel-Note header, which the File view shows.

## v0.40.2 entries

### local_guard.py, main.py, config.window_origins · only this computer's own window and agents reach the engine
- refers-to: local_guard.py (LocalGuard, new); main.py (the middleware); config.py (WEB_PORT, PREVIEW_PORT, window_origins)
- kind: fix
- logged: v0.40.2 · 2026-10-25

The family stabilization plan's Phase 3a (`FAMILY_DEV_PLAN.md` v0.4.2, formai_dev sidecar), ledger FB-030. The engine had no CORS, Host or Origin check of any kind. Two ways in, both reproduced on the engine before the change: a foreign page's plain POST of a `text/plain` body to `/api/import?name=x.csv` (the route reads the raw body whatever its type, and such a POST needs no preflight) planted a workbook in the person's library; and a DNS-rebinding page (a hostile name that resolves to 127.0.0.1, so its requests carry that name as Host and count as same-origin to the browser) read `/api/workbooks` and could have called every route, the VBA and server-script runners included. JSON routes alone were not open to a plain cross-site POST: FastAPI answers 422 to a `text/plain` body.

LocalGuard (pure ASGI, the same design as formpdf 0.56.3's) refuses a request whose Host is not 127.0.0.1, localhost or ::1, and, when an Origin is present, one that is neither in `config.window_origins()` (the dev window on WEB_PORT, the preview on 5299, each as localhost and 127.0.0.1, and the two Tauri origins; `FORMCEL_WINDOW_ORIGINS` replaces the list) nor exactly the engine's own origin, compared on parsed scheme, host and port. The desktop window loads from `http://127.0.0.1:<port>/` with a port chosen at launch, so "own origin" follows the request's Host. The dev proxy (`changeOrigin: true`) sends Host 127.0.0.1:8199 and the page's own Origin, which is on the list. Requests with no Origin (the CLI and agents) pass once the Host is local. Refusals answer 403 with a JSON detail, websockets close 4403. The LAN share listener (`services/sharing.py`, off by default) is its own app and is not covered here; it is ledger FB-008.

Checked on the engine: the planted import, a `localhost.evil.com` Origin, a `null` Origin and two rebinding forms answer 403; the engine's own origin, `localhost:5199`, `localhost:5299`, `tauri://localhost` and no Origin answer 200; an import from the window's own origin answers 201. The built window served by the engine (the desktop path) in Chromium at 1440 by 900, 4x CPU, 150 ms latency and about 1.6 Mbps, hard reload, three runs: layout shift 0, no page or console error, 72 requests answered, none refused; `engine/formcel.wasm` answered 404 because the WebAssembly engine was not built in this workspace (`engine/build_wasm`), which is not the guard.

## v0.40.3 entries

### local_guard.py · LocalGuard refuses cross-site requests that carry no Origin
- refers-to: local_guard.py (LocalGuard._permitted)
- kind: fix
- logged: v0.40.3 · 2026-10-25

The family agent-stack standard, rule G4 (`AGENT_STACK_STANDARD.md` v0.2.0, owner decision D4, ledger FB-035, formai_dev sidecar; the design of formpdf 0.56.4). The entry above let a request with no Origin through once its Host was local, so a web page could still make the engine answer a GET by pointing an `<img>` or a link at `http://127.0.0.1:<port>/...`: browsers send no Origin on those, and any GET route with a side effect would run.

Browsers label every request with `Sec-Fetch-Site`, and only a page on another site gets `cross-site`. So a request with no Origin is now refused when that header says `cross-site` (trimmed, case-insensitive). A request that carries an Origin is still decided by the Origin rule alone, and `same-site` is kept on purpose: a dev window on `localhost:5199` loading straight from `localhost:8199` is same-site, and no outside page can be same-site with localhost. The CLI and agents send neither header and pass as before.

Checked against the running engine: no Origin with `cross-site` 403; `same-site`, `same-origin`, `none`, no header at all, and `cross-site` with the allowed dev Origin 200; foreign Host and an `evil.example` Origin still 403. In Chromium, a page served from `http://127.0.0.2:9901` with an `<img>` and a clicked link pointing at `/api/health` got 403 for both, shown in the engine log. The built window served by the engine (FORMCEL_WINDOW_DIR) in Chromium at 4x CPU, 150 ms latency and about 1.6 Mbps, two shift runs and one throttle run: layout shift 0, no errors, 0 refusals in 81 requests. This time the WebAssembly engine was built into a scratch target and placed in the served window, so `engine/formcel.wasm` answered 200. The engine has no MCP surface.

## v0.40.4 entries

### gasrun.locked_down, gas_runner.js, jsfn.RUNNER, vbarun.spawn · scripts run with no file, process or network reach
- refers-to: services/gasrun.py (locked_down, _PERMISSION, OLD_NODE, run); services/gas_runner.js (after createContext); services/jsfn.py (call, RUNNER); services/vbarun.py (spawn)
- kind: fix
- logged: v0.40.4 · 2026-10-26

Family ledger FB-043 (S0), found by the FAMILY_TEST_PLAN suite. The Apps Script runner and the JavaScript cell-function runner put the script in a Node `vm` context whose globals (Logger, SpreadsheetApp, CustomFunctions, console) are objects of the runner's own realm. `vm` is not a security boundary: `Logger.constructor.constructor("return process")()` reaches the host `Function`, which `codeGeneration: { strings: false }` does not cover (that option binds only the context's own realm), and from `process` the script had `mainModule.require` and `getBuiltinModule`: it read and wrote any file the person can, opened sockets, and could start programs. An `onOpen` function runs when the window opens the workbook (`/server-scripts/open`), with no macro-security check for Apps Script, so opening a workbook that carries a script was enough.

Now every Node runner starts with the permission model (`--permission`, or `--experimental-permission` on Node 20 and early 22; `locked_down` asks the runtime once which it takes, and a Node with neither refuses to run scripts with `OLD_NODE` rather than run them open). The only path it may read is the runner file itself (none for `-e`); file reads and writes, child processes, workers, native addons and `process.binding` are refused by Node. The permission model does not cover the network or signals, so before any script code runs the runners delete `fetch`, `WebSocket`, `EventSource` and the `-e` scope's `require`, `module` and `exports` from the global object and set `process.mainModule`, `process.getBuiltinModule` and `process.kill` to undefined; the runners captured `fs` and `vm` before that and use nothing else. `UrlFetchApp` still works: it asks the engine over stdout (`rpc fetch`), which applies its own address checks. The VBA runner interprets VBA (no `Open`, `Shell`, `Kill` or `CreateObject` reach the system; `Dir` and `Environ` return nothing) and gets the same flags as a second wall. Still open, for the owner: whether an Apps Script `onOpen` from a workbook made elsewhere should ask first, as VBA's macro security does.

### backend/tests · the family suite for formcel
- refers-to: tests/conftest.py (the family block), test_f1_guard.py, test_f4_versions.py, test_f9_release_profiles.py (templates), test_f5_boot.py, test_formulas.py, test_files.py, test_native_format.py, test_script_runners.py
- kind: decision
- logged: v0.40.4 · 2026-10-26

FAMILY_TEST_PLAN v0.3.0 P1: F1, F5, F6, formulas, the xlsx round trip and the script runners. The engine has no websocket and no MCP, so the template's websocket case skips and F2 and F3 are not in formcel's P1; F5 is formcel's own (no `engine.json`; health reports the engine module and its data folder). The suite needs the `formcel_engine` module built first (`pip install ../engine/crates/formcel-py`), as CI's backend job already does.

The formula set runs on `formcel_engine.Workbook` directly with answers known from the 1900 date system and the common error rules: date serials and the 1900 leap day, rounding half away from zero, error propagation and recovery, circular and self references (an error, never a hang), spill and a blocked spill, a 200-cell chain, lookups and cross-sheet references. The xlsx round trip writes a workbook with openpyxl, imports it, exports it and reads it again with openpyxl: values, formulas, number formats, merged cells and sheet order; results are checked in the engine, because openpyxl writes no cached results and the export sets `fullCalcOnLoad` so any calculating reader recomputes. The native format is read back by a fresh `Store` from the same folder and as the exported `.fcel` zip. The script runner tests check the configuration the FB-043 fix depends on (the permission flag on every runner launch, only the runner file readable, a Node without it refusing to run scripts, the runner text clearing network reach before script code) and that ordinary scripts still work and endless ones stop at their limit.

### setup/freeze_backend, setup/freeze_backend.bat · no console window for the Windows engine
- refers-to: ../setup/freeze_backend (the Windows branch, `ext=.exe`), ../setup/freeze_backend.bat (`WINDOWED`), engine_main.py (the missing streams)
- kind: decision
- logged: v0.47.0 · 2026-11-20

The owner's decision D3: a Windows engine is packaged with no console window in every app, as FormWeb's is. Both freeze scripts now give PyInstaller `--noconsole` on Windows unless `FORMCEL_ENGINE_WINDOWED=0`. The shell already starts the engine with no window and reads its key line and address from pipes, which a windowed engine still has. When the engine is started with no streams at all (from Explorer, or the `--selfcheck` step of the `.bat`), `engine_main.py` replaces each missing stream with the null device before anything prints, so `--selfcheck` still runs and its exit code still decides the build; its words are not seen there. Checked with `bash -n` and by reading the `.bat`; no Windows build has shown it.

This entry was first written to `setup/HASHOUT_LOG.md`. The scripts job of CI runs `bash -n` on every file in `setup/` that is not `.bat` or `.py`, so a markdown file there fails it; the entry lives here beside the other `setup/freeze_backend` entries instead, and `setup/` holds scripts only.

## v0.51.0 entries

### services/providers.py, services/aiclient.py, routers/automation.py · the provider setting (contract C2)
- kind: feat
- logged: v0.51.0 · 2026-12-15

FormCel already had one model endpoint (`ai` in settings.json: kind, url, model, and the key `ai` in the password store). It becomes `providers` in C2's shape: the nine presets and any number of own entries, `active` naming one. `load()` moves an old `ai` setting into `custom-1` ("My provider") on first read, keeps its API style as `api: anthropic` when it was Anthropic Messages, moves its key to `provider:custom-1` and drops `ai`. The assistant counts as configured only when the active entry has an address and a model; until then `NotConfigured` keeps the offline planner, as before. `wire()` picks the endpoint: Anthropic and own Anthropic-style entries use Messages; OpenCode uses `/responses` for `gpt-` ids, the Anthropic endpoint for ids the live model list marks as messages, and chat completions otherwise; every other preset uses chat completions. A stored OpenCode address of `https://opencode.ai/zen/v1` is kept, since it still answers. Keys go only to https addresses or this computer. Routes: `GET`/`PUT /api/settings/providers` (window key, as every `/api/` route) and `POST /api/settings/providers/models`. `/api/settings/ai` is gone; the window was its only caller.

### form_secrets.py, services/keys.py · keys through the family's shared store (C5 key storage rule)
- kind: feat
- logged: v0.51.0 · 2026-12-15

`app/form_secrets.py` is the family's shared store, copied unchanged from the sprint's shared folder; `services/secrets.py` and its home-made fallback are gone. Order: the system keychain through keyring (service `formcel`, the same names as before: `api`, `provider:<id>`), and only when no keychain answers, `secrets.sealed` in the data folder (AES-GCM from cryptography, now pinned in `requirements.txt`, mode 0600) with its key in `secrets.key` under the user config folder (`~/.config/formcel`, `~/Library/Application Support/formcel-keys`, `%APPDATA%\formcel-keys`), never beside the ciphertext. On Android the shell passes the Keystore-unwrapped data key to `formcel_android.start` as bytes, in the process; nothing goes through `os.environ`, so no terminal or agent child inherits it, and no key file is written. `keys.start()` runs once at engine start (the lifespan on a computer, `formcel_android.start` on Android): it configures the store and seals every plain key an older FormCel left in settings.json (`api_token`, `ai.key`, `provider_keys`) with `migrate_plain`, removing the plain copy only after that returns. A key that cannot be moved, or an `enc:v1:` value from a 0.51 test build, stays where it is and is reported when read (`SecretsError`), never treated as absent and never deleted except when the person replaces that same key. Provider settings show the sentence on the provider, the REST token panel shows it, and the REST API answers 401 with it. `services/seal.py` asks `form_secrets._keychain()` for the keychain.

### services/agent_programs.py, services/claude_code.py, routers/terminal.py, routers/mcp.py · OpenCode, Ollama, Grok Build (C3)
- kind: feat
- logged: v0.51.0 · 2026-12-15

OpenCode and Ollama are registered with the shared finder through `agent_lookup.register` (the finder file stays the family's copy and keeps its hash); Grok's title becomes Grok Build there and in `PROGRAMS`. An OpenCode tab gets `OPENCODE_CONFIG` pointing at a private file in `agent-tabs/opencode` that names `formcel_tab` as a remote MCP server whose header is `{env:FORMCEL_INAPP_TOKEN}`, so the token is never written; the file goes when the tab closes. An Ollama tab runs `ollama run` with the Ollama provider's model, else the first local model, else `ollama list`; it needs no MCP entry. When no `ollama` program is found, the status adds a note if a server answers at the Ollama provider's address (2 second probe). The test expectations that pin the program list and Grok's title (`tests/test_agent_programs.py`, `tests/test_dock_module.py`) were updated in the same commit.

### formcel_android.py, routers/android.py, config.py · the engine on Android (C5)
- kind: feat
- logged: v0.51.0 · 2026-12-15

As FormPDF: the shell calls `formcel_android.start(home, secretsKey)`, which sets the environment before `app` is imported (data in `files/FormCel`, `FORMCEL_PLATFORM=android`, the window from `formcel_dist`, the notices from `FORMCEL_NOTICES`), starts uvicorn in a thread with the asyncio loop, h11 and wsproto, and returns the address and the window key. `config.ANDROID` and `not_on_android()` give the one sentence used where Android cannot start a program: the terminal (`terminal._spawn`) and `=PY` cells (`pysand`). VBA, Apps Script and OCR already say their program is missing. `/api/android/inbox/[name]` gives a shared file to the window once and removes it; `/api/android/outbox` writes a download under `Exports/Android` for the shell's save sheet. Both answer 404 off Android. Checked here by starting `formcel_android.start` on Linux.
