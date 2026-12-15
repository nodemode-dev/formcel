# android HASHOUT_LOG

Living log for FormCel's Android shell, _v0.51.0. The Kotlin carries no comments; the reasons live here, anchored by file and symbol. Times are US Eastern.

## Org navi map

```
settings.gradle.kts, build.gradle.kts   one app module; AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0, Gradle 8.14.3
app/build.gradle.kts                    version from src-tauri/tauri.conf.json or -PformcelVersion, arm64-v8a, minSdk 34, signing, chaquopy
app/src/main/AndroidManifest.xml        one activity, spreadsheet VIEW and SEND filters, EngineProvider, loopback-only cleartext
app/src/main/java/ai/nodemode/formcel/  FormcelApp, Engine, MainActivity, Files, SecretKey, Termux (shared), EngineProvider (shared)
staged/                                 written by setup/build_android, never committed
```

## 1. FormPDF's shell, FormCel's names · _v0.51.0, logged 2026-12-15

kind: feat · contract C5

The layout, versions and signing are FormPDF's. What differs: the package and application id (`ai.nodemode.formcel`, formcompiler's `catalog.identifier`), the Python entry (`formcel_android.start(home, secretsKey)`), the file types, and no FileProvider or print adapter (FormCel prints to PDF and saves it, it does not print from the device). FormCel ships no program of its own in `jniLibs`, so `extractNativeLibs` and legacy packaging are left at their defaults.

## 2. Files in and out (MainActivity.take, Files.bringIn, Bridge.save)

A content URI from VIEW or SEND is copied into `files/FormCel/Inbox` under a safe name that keeps a known ending (or gets one from the MIME type), then the window is told the name through `window.__formcelOpen`. The window fetches it from the engine's `/api/android/inbox/<name>` (window key required, the file is removed once read) and opens it through the same import path a dropped file takes, so the CSV wizard and the password question work unchanged. A blob download in a WebView goes nowhere, so the window posts the bytes to `/api/android/outbox`, which writes them under `Exports/Android`, and `Bridge.save` copies that file to the place the person picks in `ACTION_CREATE_DOCUMENT`, then deletes it. `Files.inside` only lets the bridge read files under `Exports`.

## 3. The secrets key (SecretKey.hex)

Android has no keyring backend for Python, and the contract (C5 clarification) rules out a key kept only in memory. A random 32-byte data key is made once, wrapped with an AES-GCM key that never leaves the Android Keystore, and kept wrapped in the app's private preferences. Each start unwraps it and passes it as hex to the engine (`FORMCEL_SECRETS_KEY`), which seals provider keys and the REST token with it (`backend/app/services/secrets.py`). If the Keystore fails, `SecretKey.Unavailable` stops the engine start and the app shows that sentence; the engine itself also refuses to start without a 64-character key, and on Android it never writes a key file of its own.

## 4. Form factor (MainActivity.formFactor, platformScript)

As FormPDF, plus `keyboard` (a hardware keyboard is attached and not hidden), which the window uses for its shortcut hints. Changes are pushed with a fresh document-start script and a `form-platform` event, never a reload.

## 5. Termux and the engine provider

`Termux.kt` and `EngineProvider.kt` are the family's files from `/home/claude/sprint/shared`, unchanged but for the package line, as `CHANGES.md` says: no permission element, `EngineProvider.clear()` when the engine stops or fails, `Termux.probe` answering on the main thread.
