# Desktop

The desktop app is a Tauri 2 shell in `src-tauri/` around the same window the browser shows. It starts a frozen copy of the engine process as a sidecar (`formcel-engine`), waits for its address, opens the window on it with the window key, and stops the engine when the app ends. It also draws FormCel's own titlebar on Linux and Windows, restores the window's settings before the first frame, and opens files handed to it by the system.

## Layout

| Path | What lives there |
| --- | --- |
| `src-tauri/tauri.conf.json` | Product name, version, identifier `ai.nodemode.formcel`, the sidecar (`externalBin`), file associations, bundles |
| `src-tauri/tauri.macos.conf.json`, `src-tauri/entitlements.plist` | macOS overrides and entitlements |
| `src-tauri/src/main.rs` | Start-up, `open_main`, spawning and stopping the engine, the command handlers |
| `src-tauri/src/engine_start.rs`, `src-tauri/src/packaged.rs` | Waiting for the engine's address, the failure sentence, finding the sidecar |
| `src-tauri/src/win_job.rs` | Windows job object, so the engine ends with the shell however it ends |
| `src-tauri/src/titlebar.rs`, `src-tauri/src/traffic_lights.rs` | Own titlebar on Linux and Windows; the macOS traffic lights |
| `src-tauri/src/window_store.rs` | Keeps the window's settings in the app config folder and writes them into the page before it runs (issue #21) |
| `src-tauri/src/open_files.rs` | Files opened from the desktop: arguments on Windows and Linux, `RunEvent::Opened` on macOS |
| `src-tauri/src/desktop_entry.rs` | The AppImage adds itself to the applications menu |
| `src-tauri/src/system_wayland.rs` | The AppImage uses the system's Wayland libraries (`FORMCEL_BUNDLED_WAYLAND=1` keeps its own) |
| `src-tauri/src/ui_scale.rs` | Interface size as the web view's zoom, 50 to 200% |
| `src-tauri/src/system_fonts.rs`, `src-tauri/src/text_edit.rs`, `src-tauri/src/reveal.rs` | Installed fonts, macOS edit keys in text fields, showing the window when ready |
| `src-tauri/windows/hooks.nsh` | Installer hooks that stop a running engine before files are replaced |
| `src-tauri/capabilities/` | Tauri permissions for the main window and the failure window |
| `frontend/public/failure.html` | The page shown when the engine could not start |
| `build_app`, `build_app.bat`, `setup/freeze_backend`, `setup/build_frontend`, `setup/install_desktop` | The local desktop build |
| `src-tauri/HASHOUT_LOG.md` | The reasons behind the shell code |

## How it works

1. The shell starts `formcel-engine` with `FORMCEL_PORT=0`, so the engine takes a free port and reports it. On Windows the engine goes into a job object right away.
2. The shell waits up to 90 seconds for the address on a first start. If the engine stops, is missing, or another FormCel engine holds the data folder, the shell opens `frontend/public/failure.html` in a window of its own with one sentence on what went wrong and the engine log's last lines.
3. The main window opens on `http://127.0.0.1:<port>`. Its first initialization script writes the saved settings into the page's storage, so the theme and the ribbon are right on the first frame even though the origin changed.
4. Windows and Linux start FormCel with a file as an argument; macOS sends an Opened event. The path waits until the window asks for it, then opens like a dropped file.
5. On exit the shell stops the engine; an engine left running from an earlier start is stopped and replaced at the next start.

## The contract

1. The shell never serves content itself; the window comes from the engine.
2. The titlebar choice is made before the window exists, so no decorated window flashes.
3. Anything the window remembers across starts goes through `window_store.rs`; the engine's port is not stable.
4. New Tauri commands are listed in `build.rs` and allowed in `src-tauri/capabilities/default.json`.
5. The shell has no download handler: exports land where the web view puts downloads.

## Gotchas

- macOS: menus are only in the system menu bar. Windows and Linux: FormCel's own titlebar; on Linux, View, Use the Desktop's Titlebar switches to the desktop's.
- The installers register `.fcel` with rank Owner and the spreadsheet types with rank Alternate, so FormCel is offered in Open With without taking over those files.
- The CHANGELOG notes for v0.51.0 say the new titlebar was checked on no Linux or Windows desktop and the menu bar on no Mac.

## Related

[[Architecture]] · [[Getting-Started]] · [[Releasing]]
