# Releasing

FormCel builds nothing for release in its own repository. formcompiler (nodemode-dev/formcompiler) builds, signs and drafts every release from its entry for FormCel, and its pipeline feeds the download index at formai.tools. This repository's job is to land a version bump on main with CI green.

## The release flow

1. **The work.** Work branches land on main through pull requests, each merged with a merge commit, never squashed ([[Development-Workflow]], `.docs/BRANCHING.md`).
2. **The release commit.** The last commit of a series is `chore(release): X.Y.Z`. It changes every version site at once (below) and adds the release's section to `CHANGELOG.md`.
3. **The pull request.** The owner's `fpush` signs the commits, opens the pull request and merges it with a merge commit when CI passes.
4. **The build.** The owner runs `formai-build`. It offers FormCel when the version on main is new and, once confirmed, creates or moves the branch `compile_vX.Y.Z` to main's head and starts formcompiler's release. Nobody creates or pushes a `compile_v*` branch by hand.
5. **The gate and the builds.** formcompiler waits for `ci.yml` to pass on that exact commit and reads the version from `src-tauri/tauri.conf.json`. It builds macOS (Apple silicon and Intel), Linux x64 (deb and AppImage, through `./build_app`) and Windows x64 (`build_app.bat`), and the experimental Android extra (`setup/build_android "$FORMCOMPILER_VERSION"`, see [[Android]]). A failed experimental extra does not block the release.
6. **Publish.** formcompiler's release workflow opens a draft release `vX.Y.Z` on this repository (nodemode-dev/formcel), with the installers and the APK when the Android extra succeeded; the owner reviews and publishes it. The README's release links point at formcompiler's releases page instead; the download links on formai.tools are the ones to give people. macOS builds are signed with the Apple identity and Windows builds with a certificate, both held in formcompiler.

## Version sites

The v0.52.1 release commit (`git show --stat 4b4e420`) changed these, and `CLAUDE.md` lists the same set:

| File | What changes |
| --- | --- |
| `src-tauri/tauri.conf.json` | `version` (formcompiler and the Android build read it here) |
| `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` | The `formcel-desktop` package |
| `engine/Cargo.toml`, `engine/Cargo.lock` | `[workspace.package]` version and the three `formcel-` packages |
| `frontend/package.json`, `frontend/package-lock.json` | `version` (both fields of the lockfile) |
| `frontend/src/version.ts` | The window's version |
| `backend/app/version.py` | The engine's version |
| `backend/requirements_android.txt` | The `formcel-engine==` pin |
| `README.md` | The version badge and the `Status: Live - vX.Y.Z` badge |
| `CHANGELOG.md` | The newest section |
| `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md` | The `Current build version` line |
| `demo/assets/demo.js`, `demo/assets/engine.js` | Rebuilt with `npm run demo` in `frontend/` |

`backend/tests/test_f4_versions.py` checks the sites in `VERSION_SITES` (`backend/tests/conftest.py`). The lockfiles, the badges, the log lines and the demo bundle are not in that list; check them by hand.

## The CHANGELOG

Newest first, a `## X.Y.Z · YYYY-MM-DD` heading, a one-line summary, then Added, Changed and Fixed, written for the people who use the app. Say what was not checked (for example, that a release was not run on Windows), as the recent sections do.

## Related

[[Development-Workflow]] · [[Android]] · [[Desktop]]
