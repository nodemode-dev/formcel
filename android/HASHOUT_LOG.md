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

## 3. The secrets key (FormSecretKey.load)

`SecretKey.kt` is the family's shared file, unchanged but for the package line. Before Python starts, `Engine` calls `FormSecretKey.load(context, "formcel-secrets")`: a random 32-byte data key wrapped by an AES-GCM key that never leaves the Android Keystore, the wrapped blob in `noBackupFilesDir/formcel-secrets.wrapped`. The bytes go to `formcel_android.start` in the process (never an environment variable) and are zeroed in Kotlin right after; the engine hands them to `form_secrets.configure`, which seals provider keys and the REST token in `files/FormCel/secrets.sealed`. If the Keystore or the blob cannot be used, `SecretKeyError` stops the start and the app shows its message as it is; nothing is ever made anew over an existing key.

## 3a. Intents take content only

The VIEW filter has only the `content` scheme. `MainActivity.take` and `Files.bringIn` refuse any other scheme in VIEW data or SEND `EXTRA_STREAM`, and the copy into the inbox stops at 1 GiB, removing the partial file.
## 4. Form factor (MainActivity.formFactor, platformScript)

As FormPDF, plus `keyboard` (a hardware keyboard is attached and not hidden), which the window uses for its shortcut hints. Changes are pushed with a fresh document-start script and a `form-platform` event, never a reload.

## 5. Termux and the engine provider

`Termux.kt` and `EngineProvider.kt` are the family's files from `/home/claude/sprint/shared`, unchanged but for the package line, as `CHANGES.md` says: no permission element, `EngineProvider.clear()` when the engine stops or fails, `Termux.probe` answering on the main thread.

## 6. The Chaquopy runtime has a second source and a pinned hash · _v0.52.1, logged 2026-12-16 (setup/android_wheels.py TARGET_URLS, TARGET_SHA256, target)

kind: fix

The first suite release built every Android app at once, and Maven Central answered the shared download of Chaquopy's arm64-v8a runtime with 429 Too Many Requests in several apps' builds. `target()` now tries Maven Central and then Google's mirror of it, which serves the same file, and accepts the zip only when its SHA-256 matches the pin for CHAQUOPY_PYTHON 3.13.16-0, so a second source cannot bring in a different runtime.

## 7. The Android engine pin moves with the release · _v0.52.1, logged 2026-12-16 (backend/requirements_android.txt formcel-engine; backend/tests/conftest.py VERSION_SITES; CLAUDE.md)

kind: fix

`setup/android_wheels.py` builds `formcel-engine` from `engine/crates/formcel-py` at the workspace version and pip then installs the pinned version from that folder. The 0.52.0 release moved the workspace but not the pin, which still read 0.51.0, so pip found no match and the APK was not built. The pin is now one of the version sites, so `test_f4_versions.py` fails when a release leaves it behind.
