# Troubleshooting

Known failure modes, from the CHANGELOG and the HASHOUT logs, each with its fix.

## Starting

| Symptom | Cause and fix |
| --- | --- |
| The desktop app shows a small window saying the engine could not start | The sentence names the cause (engine missing, stopped, no address within 90 seconds, another FormCel engine holds the data folder). Its last log lines are in formcel-engine.log in the Logs folder of the data folder (`~/FormCel` unless `FORMCEL_DATA_DIR` moves it) |
| "FormCel is already running" on the data folder | Only one FormCel works on a data folder at a time (v0.46.0). Close the other one, or start with another `FORMCEL_DATA_DIR` |
| The browser window cannot change anything after `./formcel` | Open the exact address `./formcel` printed, with its `#claim=` code. Started without a terminal, no claim code is printed; use the app |
| Linux AppImage crashed at start on Wayland | Fixed in v0.50.0: it uses the system's Wayland libraries. `FORMCEL_BUNDLED_WAYLAND=1` keeps the AppImage's own copies |
| Windows: an update stopped with a file-in-use error on `formcel-engine.exe` | Fixed in v0.50.0: the installer stops the engine first (`src-tauri/windows/hooks.nsh`) |
| Settings went back to the default at every start of the desktop app | Fixed in v0.52.0 (issue #21): the shell keeps them, because the engine's port and so the page's origin change each start |

## Agents

| Symptom | Cause and fix |
| --- | --- |
| "No FormCel window is open" | `run_command` runs in the window; open FormCel first |
| "Agents are blocked in FormCel's Preferences, Trust Center" | Block all agents is on; only the person at the window can turn it off |
| An agent's call asks every time | By design: `run_command` from an outside agent always asks, Allow once only |
| A program is not found when FormCel is started from the Dock, Finder or Start menu | FormCel looks in Homebrew, npm and version-manager folders (v0.45.0 onward) and says where it looked; install it or use the Install button in the dock |
| An Antigravity tab says its settings file is not valid JSON | FormCel leaves the file alone; fix or remove it by hand |
| `./formcel agents check` fails in CI | Run `./formcel agents sync` and commit `.agents/skills` and `agents/manifest.json` |

## Building

| Symptom | Cause and fix |
| --- | --- |
| Android build: pip finds no matching `formcel-engine` | The pin in `backend/requirements_android.txt` was left behind the workspace version (v0.52.0). It is a version site; move it with every release |
| Android build: the Chaquopy runtime download gets 429 | Fixed in v0.52.1: a second source and a pinned hash in `setup/android_wheels.py` |
| `npm audit` fails in CI | Move the flagged package to a fixed release in the same minor where one exists, as the Vite 8.3.8 change after v0.52.1 did (GHSA-p4f5-76q4-ffq7) |
| The window shows old engine behaviour after a Rust change | Rebuild both builds: `engine/build_wasm` and `pip install ../engine/crates/formcel-py` from `backend/` |
| `python setup/notices.py --check` reports packages that do not ship | Run it in a clean venv with only `backend/requirements.txt`; system packages count otherwise |
| macOS notary refused the app | Fixed in v0.44.0: the engine carries its Python library once, as a plain file |

## Files and data

| Symptom | Cause and fix |
| --- | --- |
| A chart, picture, comment or PivotTable is missing after opening a file | Not every format carries them; FormCel lists what it left out on open. Keep the `.fcel` as the working copy |
| A formula that reads files or the web shows a question or an error | The workbook must be allowed to read files and web pages; answer the question, or change it in Preferences, Trust Center, External content |
| A scheduled query stopped refreshing | Since v0.48.1, scheduled and on-open refresh read files and the web only in a workbook you allowed; one unreadable query no longer stops the others |
| Python cells do nothing on Windows or Android | Python cells and handlers run on Linux and macOS only |

## Related

[[Getting-Started]] · [[Development-Workflow]] · [[Android]]
