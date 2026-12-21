# Agents and MCP

Outside agents drive FormCel through the same command catalogue the menus use. The engine serves MCP at `/mcp` (HTTP) and `./formcel mcp` bridges it to stdio. The terminal dock inside the window runs Claude Code, Chat, and the agent programs you have installed. Nothing an outside agent asks for runs without the person's Allow in the window.

## Layout

| Path | What lives there |
| --- | --- |
| `backend/app/routers/mcp.py` | The MCP server: `TOOLS`, the consent question, path refusal, the blocked and busy answers |
| `backend/app/agent_key.py` | The per-run agent key in `mcp-agent.key` in the data folder |
| `backend/app/services/agents.py` | The in-app token for the dock's own tabs (`x-formcel-inapp`) |
| `backend/app/services/agent_programs.py`, `backend/app/services/agent_lookup.py` | Finding, starting and installing Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama |
| `backend/app/services/claude_code.py`, `backend/app/routers/claude_code.py` | Claude Code tabs and Chat |
| `frontend/src/ui/outside-agents.ts`, `frontend/src/ui/agents-allow.ts` | The question in the window and the Trust Center switches |
| `frontend/src/dock/`, `frontend/src/ui/dock-mount.ts`, `frontend/src/ui/dock-assistant.ts`, `frontend/src/ui/dock-ollama.ts` | The terminal dock, its Assistant tab and the Android Ollama tab |
| `setup/mcp_stdio.py` | `./formcel mcp`, the stdio bridge |
| `setup/catalogue.py` | `./formcel cli` |
| `setup/agents.py` | `./formcel agents sync`, `check`, `install` |
| `setup/mcpb.py`, `setup/mcpb/` | The Claude Desktop extension (`./formcel mcpb check`, `build DIR`) |
| `.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, `.claude-plugin/plugin.json` | Project configs for Claude Code, Codex, Cursor and the Claude plugin |
| `.claude/skills/formcel-driving/`, `.claude/skills/formcel-harness/` | The skills (using FormCel, and changing its code), mirrored to `.agents/skills/` |
| `agents/manifest.json` | What FormCel offers agents, written by `./formcel agents sync` |

## The tools and transports

| Tool | Reads or changes | What it does |
| --- | --- | --- |
| `list_commands` | Reads | The open window's commands, filterable |
| `describe_command` | Reads | One command's description, parameters and keys |
| `run_command` | Waits for the person | Runs a command in the open window after Allow once |

The command is `run mcp` in every Form app (`mcp` and `--mcp` do the same). In the installed app the program is the engine: `formcel-engine run mcp`. It asks the running app; with no app open it still answers `initialize` and the tool list by itself, and a tool call opens the app. `run mcp --check` prints one JSON line with the version, the number of tools and the transports.

Transports: stdio (`./formcel run mcp`, which reads the agent key from the data folder and finds the desktop app's engine too) and HTTP (`/mcp` on the engine, protocol versions 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05). A window must be open: with none, the tools say "No FormCel window is open".

## Connecting each client

| Client | How |
| --- | --- |
| Claude Code | In this repository `.mcp.json` is already wired. For your account: `./formcel agents install claude` (runs `claude mcp add --scope user` and copies the skills to `~/.claude/skills`) |
| Codex | `.codex/config.toml` in the repository; `./formcel agents install codex` writes `~/.codex/config.toml` (or under `CODEX_HOME`) |
| Cursor | `.cursor/mcp.json` in the repository; `./formcel agents install cursor` writes `~/.cursor/mcp.json` |
| Antigravity | `./formcel agents install antigravity` adds FormCel to `~/.gemini/config/mcp_config.json`, with a backup first, leaving any `formcel` entry it did not write |
| OpenCode | `./formcel agents install opencode` writes the OpenCode config under `~/.config/opencode/` |
| Grok Build | `agents install` does not register Grok Build. A Grok Build tab in the dock gets FormCel's tools over HTTP through its own `.mcp.json` in the agent-tabs folder (grok) inside the data folder, removed when the tab closes. Outside the dock, point Grok Build at `./formcel mcp` as a stdio server by hand |
| Claude Desktop | `./formcel mcpb build DIR` writes `formcel.mcpb` into DIR to install as an extension |

`./formcel agents install` with no client does the first five; `--dry-run` prints what it would change.

## The dock

The dock (Window, Terminal, Mod+J) sits at the bottom or in a right column. It opens shell tabs, Claude Code tabs, a Chat tab, an Assistant tab (which model provider FormCel's assistant uses), and Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama tabs when those programs are on this computer. A missing program gets an Install button (and Window, Install Agent Program), which runs its maker's installer in a dock tab with the command shown. A Claude Code tab gets this engine's `/mcp` as server `formcel_tab` with an in-app token, so it is not asked the outside-agent question. On Android the dock has the Assistant, Ollama and Termux agents tabs only ([[Android]]).

## The contract

1. `run_command` from an outside agent always asks: Deny or Allow once, with the command and every argument shown. Allow outside agents (Preferences, Trust Center) never skips that question.
2. Block all agents refuses every agent's `run_command`, the dock's own tabs and Chat included. Only the window can change the switch (`PUT /api/agents/allowed` needs the window key).
3. Commands take no paths from agents, and `terminal-toggle`, `terminal-new`, `claude-code` and `claude-chat` are refused to every agent.
4. After changing `TOOLS`, the skills or the dock, run `./formcel agents sync`; CI's `./formcel agents check` fails when `agents/manifest.json` or the `.agents/skills` mirror is stale. Edit only `.claude/skills`.
5. Take any tool or skill count from `agents/manifest.json`, never from memory.

## Gotchas

- `./formcel cli run` goes through `/mcp`, so it is asked like any outside agent and needs the window open.
- At most four questions wait at a time; a fifth call is told to wait.
- Arguments too long to show the person in full are refused, not truncated.

## Related

[[Engine-Process]] · [[Manual-Assistant-and-Agents]]
