# src-tauri HASHOUT log

### src/main.rs, open_files.rs, win_job.rs, desktop_entry.rs · review fixes
- logged: v0.53.2 · 2026-12-25

tauri-plugin-single-instance 2.5.5 hands a second start's files to the running window; the failure window is focused if it is the only one. The Windows job allows a child to break away only when started that way. Quitting on unix sends SIGTERM and waits 3 s before SIGKILL. The menu entry's off choice is written only after its files were deleted.

### src/close_guard.rs, engine_watch.rs, ask.rs · closing and a stopped engine
- logged: v0.53.2 · 2026-12-25

A close of the main window waits for the page to save; a page that does not answer within 4 s gets the system's own question, and every later close asks again. A page that never loaded closes at once. The Mac menu's Quit and Cmd+Q take the same path; Quit from the Dock, logout and a crash cannot be held. The shell looks once a second for an engine that has ended. rfd 0.16.1 shows both questions; 0.18 moved the whole lock file forward.

### src/win_job.rs, src/engine_start.rs, src/main.rs · the shell side of starting and stopping on Windows
- refers-to: src/win_job.rs (hold, end), src/engine_start.rs (ADDRESS_WAIT, heard, Tail, sentence, page_script, engine_log), src/main.rs (spawn_engine, kill_engine, engine_failed, show_failure, failure_close), build.rs, capabilities/failure.json, Cargo.toml, Cargo.lock
- kind: decision
- logged: v0.47.0 · 2026-11-20

FormCel starts its engine with the standard library's process start, so this follows FormTools: `win_job::hold(&child)` right after the start puts the engine in a job object that ends it with the shell however the shell ends; `kill_engine` ends the job first on Windows. The engine gets the shell's process id in `FORMCEL_PARENT_PID`, the variable the engine already watches. The wait for the address is 90 seconds (the owner's D1, was 30), then 10 seconds for the window key.

A failed start (engine missing, not started, stopped, a wait that ran out, the window not opened) is shown in a window of FormCel's own, the owner's D4: no dialog crate. The page is `frontend/public/failure.html`, bundled with the app, never served by the engine. The shell hands it the sentence, the engine's last 12 lines (the key line never), the exit code and the log's path as data in an initialization script, so the text is in the page before its first paint; the window is made hidden in the theme's background colour and shown when the page has loaded (or after 2 seconds), then the loading window closes and the engine is ended. Its Close button, Escape and the window's own close end the app with exit code 1. If the window cannot be made, the text goes to standard error and the app exits. The splash's five second failure line is gone.

`windows-sys` 0.61.2 is the version already in the lock; the one line in the app's own entry was added by hand and proved with `cargo update --workspace` on the old lock in a scratch folder (diff empty).

### windows/hooks.nsh, tauri.conf.json · the installer stops the engine before it replaces files
- refers-to: windows/hooks.nsh (NSIS_HOOK_PREINSTALL, NSIS_HOOK_PREUNINSTALL), tauri.conf.json (bundle.windows.nsis.installerHooks)
- kind: decision
- logged: v0.50.0 · 2026-12-11

An update installed while FormCel ran, or while an engine outlived its window, stopped with a file-in-use error on `formcel-engine.exe` (the `externalBin` sidecar, installed without its target triple). Both hooks run `"$SYSDIR\taskkill.exe" /F /T /IM formcel-engine.exe` (the full path, so a `taskkill` elsewhere on PATH is never run), drop its exit code with `Pop $0` (none running is not an error) and wait 800 ms for Windows to let go of the file. Same as formpdf. The MSI build has no hook; it is not changed.

### src/system_wayland.rs, src/main.rs · the AppImage uses the system's Wayland libraries
- refers-to: src/system_wayland.rs (use_system_wayland), src/main.rs (main)
- kind: decision
- logged: v0.50.0 · 2026-12-11

Copied from the family's file (FormVis 2.10.1) with the variable and the message named for FormCel: `FORMCEL_BUNDLED_WAYLAND=1` keeps the AppImage's own copies, and a failed restart says `formcel: ...` on stderr and goes on. It is the first call in `main()` on Linux, before `reveal::mark_launch`, because it may start the program once more with the system's libwayland files in `LD_PRELOAD`; FormCel has no subcommand that must run before it. It does nothing outside an AppImage, so the deb is not affected.

### src/desktop_entry.rs, src/main.rs · the AppImage adds itself to the applications menu
- refers-to: src/desktop_entry.rs, src/main.rs (DESKTOP, desktop_entry_status, desktop_entry_set, main), build.rs (APP_COMMANDS), capabilities/default.json, Cargo.toml, Cargo.lock
- kind: decision
- logged: v0.50.0 · 2026-12-11

Copied whole from the family's file. `DESKTOP` names the entry `ai.nodemode.formcel` (the bundle identifier, so the icon and the deb's own entry share a name), FormCel, the catalogue summary from FormCompiler's `apps/formcel.json` and `Office;Spreadsheet;`. `setup` calls `desktop_entry::sync` first on Linux, after `use_system_wayland` has restarted the program when it had to; outside an AppImage the answer is `none` and nothing is written. The state is managed only on Linux; on macOS and Windows the two commands answer `{ "outcome": "none", "appimage": false, "enabled": false, "path": "" }`, so the window code is the same everywhere. Both commands are in `APP_COMMANDS` and allowed for the main window, whose page comes from the engine's 127.0.0.1 origin. The derive needs `serde` as a direct dependency; it was already in the lock through Tauri, so the lock only lists it under `formcel-desktop` (seen with `cargo check`, then `cargo check --locked`).

### src/ui_scale.rs, src/main.rs · interface size as the window's page zoom
- refers-to: src/ui_scale.rs, src/main.rs (open_main, invoke_handler), build.rs (APP_COMMANDS), capabilities/default.json
- kind: decision
- logged: v0.50.0 · 2026-12-11

Copied whole from the family's file: the scale lives in `ui-scale.json` in the app's config folder (50 to 200%), and `apply` sets the web view's zoom. FormCel's main window is built in `open_main` with its own `on_page_load` (the traffic lights); `ui_scale::apply` is called first in that handler for every load event, so a reload gets the saved scale too. The window is concealed until the page says `app_ready` (reveal.rs), so it never shows at the wrong size. The engine runs on a new port every start, so the page's own storage does not carry the scale between starts in the desktop app; the file here does. `ui_scale_get` and `ui_scale_set` are registered, listed in `APP_COMMANDS` and allowed with `core:webview:allow-set-webview-zoom` for the main window.

## v0.51.0 entries

### src/titlebar.rs, src/main.rs :: open_main · FormCel's own titlebar (C4)
- kind: feat
- logged: v0.51.0 · 2026-12-15

The main window is built with `decorations(titlebar::decorated())`: off on Linux and Windows, on on macOS (overlay titlebar, traffic lights) and on Linux when `titlebar.json` in the app config folder says `{"desktop":true}`. Deciding before the window exists avoids a decorated window flashing and then losing its frame. `window.__FORMCEL_TITLEBAR` tells the page which mode it is in. `titlebar_set` writes the file and calls `set_decorations` live (Linux only). Capabilities: `core:window:allow-start-resize-dragging` for the resize edges, `allow-titlebar-get` and `allow-titlebar-set`; `allow-set-decorations` is no longer needed by the page. `cargo check --locked` passes on Linux; the macOS and Windows builds were not run here.

### src/window_store.rs, src/main.rs :: open_main · the window's settings survive a restart (issue #21)
- refers-to: src/window_store.rs (script, window_store_set, FILE, MAX_BYTES), src/main.rs (open_main, invoke_handler), build.rs (APP_COMMANDS), capabilities/default.json
- kind: fix
- logged: v0.52.0 · 2026-12-15

Issue #21: the theme, and every other setting the window keeps, went back to the default at each start. The shell starts the engine with `FORMCEL_PORT=0`, so the engine takes a free port and the window is `http://127.0.0.1:<port>`. Browser storage belongs to an origin, and the origin includes the port, so each start gave the window a new, empty `localStorage`. The interface size had met this before and is kept by the shell (`ui_scale.rs`); the theme, the ribbon, the quick access toolbar, the status bar, the number formats and the rest were still in `localStorage` alone.

`window_store::script` is the main window's first initialization script. On the engine's origin it writes the saved entries (`window-store.json` in the app's config folder, strings only) into `localStorage` before any page script runs, so the theme is right on the first frame and nothing flashes. Then it wraps `Storage.prototype.setItem`, `removeItem` and `clear` for that one storage: any change schedules, 250 ms later, a copy of every entry to `window_store_set`, which writes the file (a temporary file, then a rename, so a crash never leaves half a file). `pagehide` and a hidden window send a pending copy at once. A fixed port was not used: the free port is what lets two engines, or another program on that port, never collide. The copy is limited to 8 MB. Resetting the settings in Preferences removes the keys, and the copy follows.

### src/open_files.rs, src/main.rs, src/desktop_entry.rs, tauri.conf.json · files open from the desktop (issue #21)
- refers-to: src/open_files.rs (Opened, from_args, hand, opened_take, opened_read, KINDS, MAX_BYTES), src/main.rs (manage, invoke_handler, app.run RunEvent::Opened, DESKTOP.mime_types), src/desktop_entry.rs (Spec.mime_types, contents), tauri.conf.json (bundle.fileAssociations), build.rs, capabilities/default.json
- kind: feat
- logged: v0.52.0 · 2026-12-15

Issue #21 asked to set FormCel as the default app and open a file by double-clicking it. `bundle.fileAssociations` registers `.fcel` (FormCel's own, rank Owner) and `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv` and `.tsv` (rank Alternate, so FormCel is offered in Open With and can be made the default, but does not take them over at install). The Windows installers and the deb and rpm write the registrations; the AppImage writes its own menu entry, which now carries a `MimeType=` line with the same types. `.txt`, `.html` and `.pdf` open in FormCel but are not registered, because FormCel should not be offered for every text file or PDF.

Windows and Linux start the program with the file as an argument (`%U` in the AppImage entry gives a `file://` address, decoded here); macOS sends `RunEvent::Opened`. Either way the path waits in `Opened` until the window asks with `opened_take`, which also marks it as given. `opened_read` returns the bytes of a given path once, as a raw IPC response (an `ArrayBuffer` in the page, no base64), and refuses any path the desktop did not hand over, so the page cannot use it to read other files. Files over 512 MB are refused before they are read, so one huge file cannot fill the window's memory; smaller ones meet the same limits a dropped file meets. A file opened on macOS while FormCel runs is announced to the page with `window.__formcelOpenDesktop()` and the window is brought forward. A second double-click on Windows or Linux starts a second FormCel with its own engine, as a second start from the menu does today.
