# FormCel for Android

FormCel on Android tablets, Samsung DeX, Chromebooks and other large-screen Android devices, and on phones. It is the same window and the same engine as the desktop app: the workbook, the ribbon, the menus and the calculation engine are the ones a computer runs.

## How it works

| Part | What it is |
| --- | --- |
| Engine | `backend/` unchanged, run inside the app by Chaquopy (Python 3.13). `backend/formcel_android.py` starts it on `127.0.0.1` at a free port, in a thread of the app's own process. |
| Calculation engine | `engine/crates/formcel-py`, FormCel's Rust engine, built for `aarch64-linux-android` as a Python module by `setup/android_wheels.py`. The window's own copy is the same Rust built to WebAssembly. |
| Window | `frontend/dist`, served by the engine and shown in an Android WebView. |
| Window key | The engine hands its key to the app, which gives it only to pages from the engine's own address (a document-start script limited to that origin), as the desktop shell does. |
| Keys | Provider keys and the REST token are kept AES-GCM encrypted in `secrets.sealed` in the data folder by the family's shared store (`backend/app/form_secrets.py`). The data key is made on first start, wrapped by a key in the Android Keystore (the shared `SecretKey.kt`), and handed to the engine in the process, never through an environment variable. If it cannot be unwrapped, the engine does not start and the app says why; nothing is replaced. |
| Files in | VIEW and SEND accept only `content:` addresses, copied into the inbox up to 1 GiB. || Shell | `app/src/main/java/ai/nodemode/formcel/`: `MainActivity` (the WebView, opening and saving files, the Termux bridge), `Engine` (starts Python once per process), `Files`, `SecretKey`, and the family's shared `Termux` and `EngineProvider`. |
| Packages | `backend/requirements_android.txt`. Pillow, cryptography, cffi, numpy and pandas come from Chaquopy's repository, pypdfium2 from PyPI, pydantic-core and formcel-engine are built by `setup/android_wheels.py`, the rest are pure Python. |

The engine's data lives in the app's private storage (`files/FormCel`), with the same folders as `~/FormCel` on a computer.

## What Android adds

- Open a spreadsheet from Files, Drive, a mail attachment or any app: FormCel is offered for `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv` and `.tsv`, and Share to FormCel works too. The file is copied into `files/FormCel/Inbox` and opened as a workbook.
- Save As, Export and every download go through Android's own save sheet, so a file can go to the device, an SD card or any cloud provider the device has.
- The window knows its form factor: before its first script runs, the app sets `window.__FORM_PLATFORM__ = {os: "android", form, keyboard}`, where form is `desktop` (at least 1024 dp wide with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when that changes. The menu row shows on every form factor, touch-sized on tablets and phones and scrolling sideways when it does not fit.
- The agent dock has three tabs: Assistant (the model provider FormCel's assistant uses), Ollama (a server reached by its address, checked from the tab) and Termux agents.
- Other Form apps signed with the same key find the engine through `EngineProvider` (authority `ai.nodemode.formcel.engine`).

## Agents through Termux

Claude Code, Codex, OpenCode and Grok Build run on the device inside [Termux](https://termux.dev). The Termux agents tab checks that Termux is installed, asks for Termux's Run commands permission, asks Termux which of `claude`, `codex`, `opencode` and `grok` it has and lists only those, and shows the two setup steps when Termux does not answer. Ollama is reached by its address as a provider. Cursor and Antigravity have no Android build and never appear.

## What stays on the desktop

Terminals inside FormCel, Python in cells (`=PY`), VBA and Apps Script macros (they need Node), OCR (Tesseract), PostgreSQL queries (libpq) and scheduled refresh while FormCel is closed need programs or services Android does not give an app. They say so where they are used.

## Build

```bash
setup/build_android 0.51.0
```

It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` and `wasm32-unknown-unknown` targets; it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/formcel-<version>-android-arm64.apk`, signed with the family's release key when `FORMAI_ANDROID_KEYSTORE` (a path), `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set (`FORMCEL_ANDROID_*` work as fallbacks), and with Android's debug key otherwise.

## Requirements

Android 14 (API 34) or newer on 64-bit Arm (`arm64-v8a`), and an Android System WebView recent enough to run start-of-document scripts.
