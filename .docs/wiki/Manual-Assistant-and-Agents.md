# Manual: The Assistant and Agents

FormCel's own Assistant, the `=AI()` function, the terminal dock with Claude Code and other agent programs, and letting outside agents work in your workbook. Back to [[User-Manual]].

## The Assistant

**Review > Assistant** (or Automate > Assistant, Review tab > Insights) opens the Assistant pane. Ask about the selection and get formulas, tables and filled columns as proposals that you apply yourself; nothing changes until you do.

It uses the model provider chosen in Preferences, Assistant and Services (or Provider settings in the pane): OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or an OpenAI-compatible or Anthropic-style provider of your own. List models reads the provider's own list. Keys stay in your system's password store, or encrypted in FormCel's folder where there is none, never in a workbook. With no provider chosen the Assistant works offline with fixed rules.

**`=AI(...)`** in a cell asks the same provider.

## The terminal dock

**Window > Terminal** (Ctrl+J) opens the dock at the bottom of the window or in a column at the right; it remembers its side and size. Its tabs:

| Tab | What it is |
| --- | --- |
| Shell | A terminal in your shell (Window > New Terminal adds another) |
| Claude Code | Your own Claude Code, with FormCel's tools attached (Window > Claude Code) |
| Chat | Chat with Claude about the workbook (Window > Chat with Claude) |
| Assistant | Which model provider the Assistant uses, with a link to its settings |
| Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama | Shown when the program is on this computer. Codex, OpenCode, Grok Build, Cursor and Antigravity tabs get FormCel's tools; an Ollama tab runs the model chosen for the Ollama provider |

A program that is not installed gets an **Install** button; **Window > Install Agent Program** lists Install Claude Code, Install Codex, Install OpenCode, Install Grok Build, Install Cursor, Install Antigravity and Install Ollama. Each runs its maker's installer in a dock tab with the command shown, then opens the program.

The first time the dock opens, a short guide walks through it. Keys typed in the dock stay in the dock.

## Outside agents

Agents outside FormCel (Claude Code in a project folder, Codex, Cursor, Antigravity, OpenCode, Grok Build, Claude Desktop) can list FormCel's commands and ask to run them in your open window. Every command an outside agent wants to run asks you first in the window, showing the agent, the command and every argument, with **Deny** or **Allow once**.

Preferences, Trust Center, Outside agents:
- **Allow outside agents** lets them list and read commands without asking. Running a command still asks every time.
- **Block all agents** refuses every agent, the dock's own tabs included.

Only you, at the window, can change these. Agents cannot open terminals or Claude Code tabs, and cannot pass file or folder paths to commands.

For developers: connecting each client is on [[Agents-and-MCP]].

## On Android

The dock has three tabs on Android: Assistant, Ollama (a server reached by its address, checked from the tab) and Termux agents (Claude Code, Codex, OpenCode and Grok Build inside Termux). See [[Manual-Android-and-Touch]].

## Related

[[Manual-Settings]] · [[Manual-Macros-and-Scripts]]
