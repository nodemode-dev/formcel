# Getting Started

How to get FormCel: the released desktop app, the Android APK, or the source run in a browser or built into a desktop app on your own machine.

## Download the app

Released builds come from formcompiler, not from this repository. The download links are on formai.tools:

| Platform | Where |
| --- | --- |
| macOS (Apple silicon and Intel) | https://formai.tools/get/formcel/macos |
| Windows x64 | https://formai.tools/get/formcel/windows |
| Linux x64 (deb and AppImage) | https://formai.tools/get/formcel/linux |
| Every release | https://github.com/nodemode-dev/formcel/releases (formcompiler's release workflow opens each draft `vX.Y.Z` on the app's own repository; the README's release links still point at formcompiler's releases page) |

The installers register `.fcel` as FormCel's own file type and offer FormCel for `.xlsx`, `.xlsm`, `.xls`, `.ods`, `.csv` and `.tsv` files (v0.52.0).

## The Android APK

formcompiler's experimental Android job builds `formcel-<version>-android-arm64.apk` and attaches it to the release when the job succeeds. It needs Android 14 (API 34) or later on 64-bit Arm (`arm64-v8a`). Download the APK on the device, allow installs from that source when Android asks, and open it. The Android app is in testing and has not been run on a physical device by the maintainers; see [[Android]] for what works there.

## Run from source

**Requires:** Python 3.12 or later, Node 20.19 or later, and Rust (rustup) with the `wasm32-unknown-unknown` target for the window's engine.

### macOS and Linux

```sh
git clone git@github.com:nodemode-dev/formcel.git
cd formcel
./formcel_oc_install    # engine venv, Rust engine for Python, npm packages, Rust engine for the window
./formcel               # engine on 127.0.0.1:8199, window at http://localhost:5199
```

`./formcel` prints the window address with a one-time claim code (`#claim=...`). Open that address: the claim code is how the browser window gets its window key ([[Engine-Process]]). Started without a terminal, it prints no claim code and tells you to open the app instead.

### Windows

```bat
formcel_oc_install.bat
formcel.bat
```

Python cells and Python handlers do not run on Windows ([[Scripts-and-Macros]]).

### The dispatcher

`./formcel help` lists every subcommand:

| Command | What it does |
| --- | --- |
| `./formcel` or `./formcel boot` | Engine (8199) and window (5199) together |
| `./formcel run mcp [--where]` | FormCel over MCP's stdio transport (`mcp` does the same; `run mcp --check` says whether it answers) |
| `./formcel agents sync`, `check`, `install [--dry-run] [client]` | The agent kit ([[Agents-and-MCP]]) |
| `./formcel cli list [text]`, `describe ID`, `run ID [key=value ...]` | The open window's commands from a shell |
| `./formcel mcpb check`, `build DIR` | The Claude Desktop extension manifest |

### Ports and folders

| Variable | Default | What |
| --- | --- | --- |
| `FORMCEL_PORT` | 8199 | The engine, on 127.0.0.1 only |
| `FORMCEL_WEB_PORT` | 5199 | The Vite window in development |
| `FORMCEL_LAN_PORT` | 8200 | Sharing on the local network, when turned on |
| `FORMCEL_DATA_DIR` | `~/FormCel` | The data folder: Workbooks, Templates, Media, Exports, Trash and Logs |

### After a change

| Changed | Run |
| --- | --- |
| Rust in `engine/` | `engine/build_wasm` (the window's engine), and from `backend/` with the venv active `pip install ../engine/crates/formcel-py` (the Python engine) |
| TypeScript | `cd frontend && npm run typecheck` |
| Skills or MCP tools | `./formcel agents sync` then `./formcel agents check` |

## Build the desktop app locally

```sh
./build_app            # macOS and Linux
./build_app --open     # and open it when done
```

On Windows run `build_app.bat`. Options: `--no-install` (macOS: leave the app where it was built instead of copying it to Applications), `--install` (Linux: install the built `.deb` with apt), `--open`, `--clean` (rebuild the Rust side and the frozen engine from nothing). The frozen engine comes from `setup/freeze_backend` (`setup/freeze_backend.bat` on Windows) and the window from `setup/build_frontend`. Heavy builds on shared machines should run under a lock, as the release builds in formcompiler do.

## Build the Android APK locally

```sh
setup/build_android 0.52.1
```

It needs Java 17 or later, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` and `wasm32-unknown-unknown` targets; it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/formcel-<version>-android-arm64.apk`, debug-signed unless the `FORMAI_ANDROID_*` signing variables are set. Details on [[Android]].

## Next

[[Architecture]] · [[Development-Workflow]] · [[User-Manual]]
