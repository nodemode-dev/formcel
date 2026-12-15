---
name: android-providers-menus
description: FormCel for Android, the assistant's model providers, and the titlebar and menus on each system. Use when changing the Android shell, the engine's Android entry, the files that go in and out on Android, the provider setting or its keys, the agent dock's Assistant and Termux tabs, the Linux and Windows titlebar, the Linux desktop-titlebar setting or the macOS global menu.
---

# android-providers-menus

## Android

| File | What it does |
| --- | --- |
| `android/` | Kotlin shell from FormPDF: `MainActivity` (WebView, files in and out, Termux bridge), `Engine` (Chaquopy, once per process), `Files`, `SecretKey`, and the family's shared `Termux.kt` and `EngineProvider.kt`, changed only on their package line. `minSdk 34`, `arm64-v8a`, application id `ai.nodemode.formcel` |
| `backend/formcel_android.py` | starts the engine in a thread on `127.0.0.1` at a free port, data in `files/FormCel`, `FORMCEL_PLATFORM=android` |
| `backend/requirements_android.txt` | pinned packages for Chaquopy; `formcel-engine` and `pydantic-core` are built by `setup/android_wheels.py` |
| `backend/app/routers/android.py` | `/api/android/inbox/[name]` hands a shared file to the window once; `/api/android/outbox` places a download where `FormcelAndroid.save` can copy it to the person's chosen place. Both answer 404 off Android |
| `backend/app/config.py` | `ANDROID` and `not_on_android(what)`: the one sentence a feature uses when Android cannot run it (terminal, `=PY`) |
| `frontend/src/ui/android.ts` | reads `window.__FORM_PLATFORM__`, sets `data-platform`, `data-form` and `data-keys` on the root, opens shared files through the drop path, turns `a[download]` clicks into the save sheet |
| `frontend/src/ui/termux.ts` | the Termux agents tab; it lists only agents Termux reports |
| `frontend/src/ui/dock-ollama.ts` | the Android dock's Ollama tab: the Ollama provider's address, checked through its model list |
| `setup/build_android [version]` | builds `release-dist/formcel-[version]-android-arm64.apk` |

The menu row shows on every Android form factor and scrolls sideways when it does not fit (`styles/android.css`). Never add a program to the APK without shipping it in `jniLibs` as the contract says.

## Providers (contract C2)

- `backend/app/services/providers.py` holds the nine presets, your own entries, the migration of the old `ai` setting, the per-model endpoint for OpenCode (`gpt-` ids use `/responses`, models whose list entry says messages use the Anthropic endpoint, the rest `/chat/completions`) and the model list.
- `backend/app/services/aiclient.py` talks to whichever wire `providers.wire` chose. Routes: `GET` and `PUT /api/settings/providers`, `POST /api/settings/providers/models`.
- Keys go through `backend/app/services/secrets.py`: the system password store when there is one, otherwise AES-GCM sealed in the settings file with the key from `FORMCEL_SECRETS_KEY` (Android Keystore; without it the Android engine does not start) or, on a computer, `secrets.key` in the user's config folder, never beside the ciphertext. A plain legacy value is sealed on first read; one that no longer decrypts raises `secrets.Unreadable` with a sentence the window shows. A key is never written to a workbook or a log, and is sent only to the chosen address (https, or this computer).
- `frontend/src/ui/providers.ts` is the one editor, shown in Options and in the Assistant pane; lists update in place.

## Titlebar and menus (contract C4)

- `src-tauri/src/titlebar.rs` decides decorations before the window is built and injects `window.__FORMCEL_TITLEBAR` (`own`, `desktop` or `mac`); `titlebar_set` writes `titlebar.json` in the app config folder (Linux only).
- `frontend/src/ui/titlebar.ts` draws minimise, maximise or restore, close and the eight resize edges in `own` mode; `view.desktop-title-bar` is the Linux setting.
- macOS: `frontend/src/ui/native-menu.ts` builds the global menu from `excelMenus()` and the in-window menu bar never shows (`has-native-menus` is set before first paint).
- One command list (`registerCommand`) feeds the menus, shortcuts, the palette, MCP and Android's menu row.
