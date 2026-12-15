---
name: formcel-driving
description: Work in FormCel, the spreadsheet app open on this computer, through its MCP server (list_commands, describe_command, run_command) or its command line (./formcel cli). Use whenever the person wants something done in the open FormCel window, for example save or open a workbook, change the ribbon, sort or filter, insert a chart, run a ribbon or menu action, or asks what FormCel can do, and formcel tools are available or FormCel is mentioned. Routes terminal and connection questions to the terminal sub-skill. Not for changing FormCel's own source code (use formcel-harness).
---

# formcel-driving

FormCel is a spreadsheet app. Its engine runs on `127.0.0.1:8199` and its window on `localhost:5199` (or in the desktop app). Every action in the window (ribbon buttons, menus, the Quick Access Toolbar, Preferences) is a command with an id, and the window mirrors its catalogue to the engine. The MCP server, named `formcel`, hands a command to the open window and returns the window's answer, so each change happens in front of the person.

## Tools

| Tool | What it does |
| --- | --- |
| `list_commands` | The catalogue: `id`, `title` and `description` of each command; `text` keeps only commands whose id, title or description hold every word |
| `describe_command` | One command: its title, what it does, whether it changes the workbook (`changes`) and its keys |
| `run_command` | Runs one command by `id` in the open window and returns the window's answer or its error |

Command ids are dotted, for example `ribbon.collapse`, `ribbon.customize`, `qat.customize` and `app.settings`. Always find an id with `list_commands` first; never guess one.

Commands that take params get them in `run_command`'s `params` (on the command line as `key=value`). Forms, databases and handlers:

| Command | Params | What it does |
| --- | --- | --- |
| `data.dbQuery` | `path`, `sql`, `params` | One SELECT on a SQLite file; answers columns and rows |
| `data.dbExec` | `path`, `sql`, `params` | One INSERT, UPDATE or DELETE; refused until the person allows that database for this workbook |
| `data.dbAllowWrite` | `path` | Asks the person in the window to allow saving to that database; an agent cannot answer for them |
| `form.new`, `form.open`, `form.list`, `form.delete` | `id` or `name` | Data forms over a SQLite table |
| `python.run` | `name` | Runs a Python handler of the workbook and writes the cells it puts; needs Python cells on |
| `python.panel` | | Opens the Python tab |
| `view.dashboard` | | Turns dashboard view on or off for the sheet |
| `report.run` | `template`, `sql`, `out` | Has FormTxt write a list report of the workbook database |

FormCel's own assistant (`assistant.panel`) and `=AI()` answer through the model provider the person chose in Options, Assistant and Services: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio or one of their own. Keys are the person's; never ask for one or try to set it. On Android the same commands run in FormCel for Android, where the terminal and `=PY` cells are not available; agents there run inside Termux.

A workbook asks the person before its formulas read local files or web pages; until they answer, those cells show `#N/A`. Do not try to answer that question or the database question yourself.

## How to work

1. `list_commands` with a word from the person's request (`text: "sort"`).
2. `describe_command` on the best match. If `changes` is true, the command edits the workbook; say what you are about to do.
3. `run_command`. The answer is the window's own: an error names what to fix (a command that cannot run now, an unknown id).
4. After a change, tell the person what happened in the window in one sentence.

## Rules

- The terminal, Claude Code and chat commands (`terminal-toggle`, `terminal-new`, `claude-code`, `claude-chat`) are the person's own and are refused to every agent. Do not retry them; tell the person where to find them in the window.
- Outside agents need the person's consent. Every `run_command` from an outside agent asks in the FormCel window, showing the command and every param, with Deny or Allow once (there is no always for commands); nobody answering refuses after 90 seconds, and a no holds for two minutes. Allow outside agents in Preferences, Trust Center does not skip this question. Commands take only the params they declare (`describe_command` lists them) and never a file or folder path: database commands use the workbook's own database. Only the FormCel window can change that switch: no tool, command or request of yours turns it on, so ask the person and do not look for another way. If the saved permission was changed outside FormCel, it counts as off, FormCel asks again, and Preferences says so. The Claude Code that the window's own terminal dock starts is never asked.
- Reading the catalogue (`list_commands`, `describe_command`) needs no window; running a command does.
- FormCel's calculation rules live in its engine. Do not compute a workbook's values yourself when a command or the window can show them.

## From a shell

The same catalogue answers on the command line while the engine runs. `list` and `describe` only read; `run` needs the open window and counts as an outside agent, so each one asks the person in the window like any other:

```
./formcel cli list sort
./formcel cli describe ribbon.collapse
./formcel cli run ribbon.collapse
```

## Sub-skills

Each sub-skill is `sub-skills/[name]/SUB-SKILL.md` next to this file.

| The person wants | Load |
| --- | --- |
| A terminal or Claude Code inside FormCel, to start or reconnect FormCel, or the tools do not answer | `terminal` |
