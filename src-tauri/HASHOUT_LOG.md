# src-tauri HASHOUT log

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
