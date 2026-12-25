# Development Workflow

How changes to FormCel are made, checked and merged. The branch model and tags are in `.docs/BRANCHING.md`; releases are on [[Releasing]].

## Conventions

- **Read first.** `README.md`, then the HASHOUT log of the side you touch: `frontend/HASHOUT_LOG.md`, `backend/HASHOUT_LOG.md`, `engine/HASHOUT_LOG.md`, `src-tauri/HASHOUT_LOG.md`, `android/HASHOUT_LOG.md`.
- **No comments in code.** The reasons live in the HASHOUT logs, anchored by file and symbol, with the version and a date in US Eastern time. Older files still carry some comments; leave them unless the edit touches them.
- **Surgical edits.** One region per edit, by hand. No scripted edits, patches or codemods.
- **No flashes.** No DOM re-renders or layout jumps in the window; every z-index is a token from `frontend/src/styles/z-layers.css`.
- **No emoji, no icon libraries, no em dash in markdown.** Icons are inline `currentColor` SVG. The sparkle icon is banned app-wide; CI checks it.
- **Versions with dots.** `v0.52.1` in tags, file names and prose. The version sites are on [[Releasing]].
- **Commits.** Conventional Commits (`feat`, `fix`, `docs`, `chore`, `style`), the version in the summary where there is one. nodemode-ai's own work is committed as `nodemode-ai <mackin@nodemode.ai>`; a contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and nobody else's commits are re-authored, re-signed, squashed or rebased. The last commit of a release is `chore(release): X.Y.Z`.
- **Calculation rules** go in `engine/crates/formcel-core` only ([[Calculation-Engine]]).
- **Agent kit.** Edit only `.claude/skills`; run `./formcel agents sync` after changing skills, MCP tools or the dock, so `.agents/skills` and `agents/manifest.json` follow.
- **Tests.** Tests live in `backend/tests/` and `frontend/tests/window/` and run in CI. Write only tests the family test plan names; do not add others.

## Pull requests

Branch from main (`feat/<topic>`, `fix/<topic>`, `docs/<topic>`, `chore/<topic>`), keep the branch short-lived, and open a pull request into main. Pull requests merge with a merge commit through the owner's `fpush`, never squashed. Packaging and releases belong to formcompiler, not to this repository. Code owners are in `.github/CODEOWNERS`.

## What CI checks

`.github/workflows/ci.yml` runs on pushes to main and `compile_v*` branches, on every pull request, and by hand. A newer push to a pull request cancels its older run; runs on main and `compile_v*` are never cancelled, because formcompiler releases a commit only when this workflow passed on that exact commit.

| Job | What it runs |
| --- | --- |
| `frontend` | `npm ci`, `npm audit`, `npm run typecheck`, `npm run build` |
| `backend` | Installs `backend/requirements.txt`, builds `formcel-py`, byte-compiles `backend/app`, boots the engine and probes `/api/health` |
| `test` | `python -m pytest tests` in `backend/` (guard, formulas, files, script runners, agents, versions) and `python setup/notices.py --check` |
| `window` | `engine/build_wasm`, builds the window, installs Playwright and runs `frontend/tests/window` |
| `scripts` | `bash -n` on every shell script, `./formcel agents check`, `./formcel mcpb check`, no em dash or emoji in tracked markdown, no sparkle icon |

A second workflow, `.github/workflows/wiki.yml`, publishes `.docs/wiki` to the GitHub wiki after a merge to main.

## Local checks before a pull request

```sh
cd frontend && npm run typecheck && npm run build
cd backend && python -m pytest tests      # after building formcel-py into the venv
./formcel agents check
./formcel mcpb check
```

## Related

[[Releasing]] · [[Troubleshooting]] · `.docs/BRANCHING.md`
