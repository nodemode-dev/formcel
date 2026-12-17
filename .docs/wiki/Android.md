# Android

FormCel for Android (since v0.51.0) is the same window and engine as the desktop app, inside one Android app. Chaquopy runs the engine process (`backend/`, unchanged) in a thread of the app's own process on 127.0.0.1 at a free port, with FormCel's Rust engine built as a Python module for Android. An Android WebView shows the window. It targets Android 14 (API 34) or later on 64-bit Arm (`arm64-v8a`). It is **in testing**: the APK builds in formcompiler's experimental Android job again since v0.52.1, and the CHANGELOG for v0.51.0 says the app was not built or run on a device in that release's checks. No maintainer has run it on a physical device.

## Layout

| Path | What lives there |
| --- | --- |
| `android/settings.gradle.kts`, `android/build.gradle.kts`, `android/app/build.gradle.kts` | One app module; minSdk 34, targetSdk 35, arm64-v8a only, signing, Chaquopy |
| `android/app/src/main/AndroidManifest.xml` | One activity, spreadsheet VIEW and SEND filters (content addresses only), `EngineProvider`, loopback-only cleartext |
| `android/app/src/main/java/ai/nodemode/formcel/MainActivity.kt` | The WebView, opening files, saving through ACTION_CREATE_DOCUMENT, the form factor, the Termux bridge |
| `android/app/src/main/java/ai/nodemode/formcel/Engine.kt` | Starts Python once per process |
| `android/app/src/main/java/ai/nodemode/formcel/Files.kt` | Copying shared files into the inbox, at most 1 GiB |
| `android/app/src/main/java/ai/nodemode/formcel/SecretKey.kt` | The family's shared Keystore-wrapped data key |
| `android/app/src/main/java/ai/nodemode/formcel/Termux.kt`, `android/app/src/main/java/ai/nodemode/formcel/EngineProvider.kt` | The family's shared Termux bridge and engine provider |
| `backend/formcel_android.py` | The engine's Android entry: `start(home, secretsKey)` |
| `backend/requirements_android.txt` | The engine's Android packages, with the `formcel-engine==` pin that moves with every release |
| `setup/build_android` | Builds the APK |
| `setup/android_wheels.py` | Builds `formcel-engine` and pydantic-core for `aarch64-linux-android`, fetches the Chaquopy runtime with a second source and a pinned SHA-256 |
| `setup/notices_android.py` | Third-party notices for what the APK carries |
| `frontend/src/ui/android.ts`, `frontend/src/ui/termux.ts`, `frontend/src/styles/android.css` | The window's Android side |
| `android/README.md`, `android/HASHOUT_LOG.md` | How the shell works and why |

## How the APK is built

`setup/build_android [VERSION]` (VERSION defaults to `src-tauri/tauri.conf.json`) checks for Java 17, the Android SDK, `python3.13`, npm and cargo, installs NDK 28.2 unless `NDK_HOME` names one, builds the WebAssembly engine and the window, builds the Android wheels, stages them in the staged folder under android (never committed) and runs Gradle. The result is `release-dist/formcel-<version>-android-arm64.apk`. It is signed with the family's release key when `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with Android's debug key otherwise.

In a release, formcompiler's entry for FormCel (apps/formcel.json in the formcompiler repository) has an `android` extra marked experimental that runs `setup/build_android "$FORMCOMPILER_VERSION"` on ubuntu-24.04 and attaches `release-dist/*.apk`. A failed experimental extra does not block the desktop release.

## What works and what does not

| Works (by the code) | Stays on the desktop |
| --- | --- |
| The workbook, ribbon, menus and calculation engine | Terminals inside FormCel |
| Opening `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv`, `.tsv` from Files or Share (copied to the app's FormCel/Inbox folder) | Python cells and handlers |
| Save As, Export and every download through ACTION_CREATE_DOCUMENT | VBA and Apps Script macros (they need Node) |
| Model providers for the Assistant and `=AI()` | OCR (Tesseract) |
| Claude Code, Codex, OpenCode and Grok Build inside Termux | PostgreSQL queries (libpq) |
| Ollama reached by its address | Scheduled refresh while FormCel is closed |
| Desktop, tablet and phone layouts | Cursor and Antigravity (no Android build) |

**Saving.** Workbooks autosave into the app's private storage (files/FormCel, the same folders as `~/FormCel`). Everything that leaves the app goes through Android's create-document sheet: the window hands the file to `Bridge.save` in `MainActivity.kt`, which sends ACTION_CREATE_DOCUMENT with the file name and type, and writes the file to the place the person picks (device, SD card or any cloud provider).

**Termux.** The Termux agents tab checks that Termux is installed, asks for its Run commands permission, asks which of `claude`, `codex`, `opencode` and `grok` it has, lists only those, and shows the two setup steps when Termux does not answer.

**Form factor.** Before the first script runs the app sets `window.__FORM_PLATFORM__` to `{os: "android", form, keyboard}`, where form is `desktop` (at least 1024 dp with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when it changes.

## The contract

1. Intents take `content:` addresses only, and the inbox copy stops at 1 GiB.
2. The secrets key is unwrapped from the Android Keystore and handed to the engine in process, never through an environment variable; if it cannot be unwrapped the engine does not start and the app says why.
3. Every save leaves the app through ACTION_CREATE_DOCUMENT; nothing writes to shared storage directly.
4. The `formcel-engine==` pin in `backend/requirements_android.txt` moves with every release (it is a version site); a stale pin stops the build, as it did for v0.52.0.

## Gotchas

- Chaquopy's build Python must match the app's, so the build needs `python3.13` on PATH.
- Maven Central can answer the Chaquopy runtime download with 429 when many apps build at once; `setup/android_wheels.py` falls back to Google's mirror and checks the hash.
- Only devices whose Android System WebView runs start-of-document scripts can show the window.

## Related

[[Architecture]] · [[Manual-Android-and-Touch]] · [[Releasing]]
