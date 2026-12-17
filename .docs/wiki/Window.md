# Window

The window is the vanilla TypeScript and Vite app in `frontend/`. It draws the grid, the ribbon, the menu bar, the formula bar, the sheet tabs, the status bar, Home, the File view, dialogs and side panels, and it runs the WebAssembly engine in a Web Worker. It uses no UI framework and no icon library: icons are inline `currentColor` SVG, and every colour and size is a token.

## Layout

| Path | What lives there |
| --- | --- |
| `frontend/src/main.ts`, `frontend/src/app.ts` | Start-up and the app controller: the open workbook, autosave, downloads, and most of the command catalogue (`cmd(...)` registrations) |
| `frontend/src/engine/index.ts`, `frontend/src/engine/worker.ts`, `frontend/src/engine/protocol.ts` | The only door to the WebAssembly engine, the worker that runs it, the message types |
| `frontend/src/grid/` | The canvas grid: drawing, selection, fill handle, paste, tables, smart chips, fonts |
| `frontend/src/ui/commands.ts` | The command registry: id, title, description, keys, declared params and paths |
| `frontend/src/ui/menudefs.ts`, `frontend/src/ui/menubar.ts`, `frontend/src/ui/native-menu.ts` | The menu bar (File, Edit, View, Insert, Format, Data, Formulas, Review, Window, Help); the macOS system menu bar |
| `frontend/src/ui/ribbon-tabs.ts`, `frontend/src/ui/ribbon.ts`, `frontend/src/ui/ribbon-host.ts`, `frontend/src/ui/ribbon-customize.ts` | The ribbon tabs and groups, contextual tabs, Customize Ribbon |
| `frontend/src/ui/qat.ts`, `frontend/src/ui/key-tips.ts` | The Quick Access Toolbar and key tips |
| `frontend/src/ui/titlebar.ts` | FormCel's own titlebar on Linux and Windows |
| `frontend/src/ui/home.ts`, `frontend/src/ui/backstage.ts`, `frontend/src/ui/tplgallery.ts` | Home (Start, Recent, Templates, Trash), the File view, the template gallery |
| `frontend/src/ui/settings.ts`, `frontend/src/ui/prefs.ts` | Preferences and the stored preference values |
| `frontend/src/ui/a11y.ts` | Accessibility preferences, the keyboard shortcuts list and your own shortcuts |
| `frontend/src/ui/pivot.ts`, `frontend/src/ui/whatif.ts`, `frontend/src/ui/datatools.ts`, `frontend/src/ui/datamodel.ts` | PivotTable fields, what-if tools, data tools, the Data Model window |
| `frontend/src/charts/` | Charts, sparklines, maps, shapes, pictures, PivotCharts |
| `frontend/src/automation/` | Scripts, Python cells and handlers, the bridge that runs commands for agents, data connections |
| `frontend/src/vba/`, `frontend/src/vbalang/` | The Visual Basic Editor and the VBA language support |
| `frontend/src/forms/` | Data forms over a SQLite table |
| `frontend/src/dock/` | The shared terminal dock module (never edited here) |
| `frontend/src/ui/android.ts`, `frontend/src/ui/termux.ts`, `frontend/src/ui/responsive.ts` | Android bridge, Termux agents, form-factor layouts |
| `frontend/src/ui/window-key.ts` | Taking the window key from the shell, or claiming it with the `#claim=` code |
| `frontend/src/styles/` | Stylesheets; `tokens.css` holds the tokens and `z-layers.css` every z-index |
| `frontend/tests/window/` | The Playwright window smoke test CI runs |
| `frontend/vite.config.ts`, `frontend/vite.demo.config.ts`, `frontend/vite.vba.config.ts` | The window build, the offline demos, the VBA bundle |
| `frontend/HASHOUT_LOG.md` | The reasons behind the window code |

## How it works

`registerCommand` adds a command to one map; a duplicate id throws. The ribbon, the menu bar, the Quick Access Toolbar, the right-click menus and shortcut keys all run commands by id, so a label in two places runs the same code. The catalogue is mirrored to the engine (`PUT /api/commands`) so agents and the CLI see the same list. A command declares `params` it reads and which of them are `paths`; a run that arrives over the bridge from an agent is refused if it carries an undeclared or path parameter.

The grid patches the cells that changed rather than redrawing the page. Preferences are kept in browser storage; in the desktop app the shell restores them before the first frame (v0.52.0), because the engine's port, and so the page's origin, changes every start.

## The contract

1. No DOM re-renders, flashes or layout jumps. Patch the node that changed and reserve space before content arrives.
2. Every z-index is a token from `frontend/src/styles/z-layers.css`; colours and sizes come from `frontend/src/styles/tokens.css`.
3. No icon libraries and no emoji: icons are inline SVG in `frontend/src/ui/icons.ts` and `frontend/src/ui/rb-icons.ts`.
4. A new action is a command first, then placed on the ribbon, menu or toolbar by id. Commands that open terminals or Claude Code are window-only and refused to agents.
5. The window talks to the worker only through `frontend/src/engine/index.ts`, and to the engine process only with the window key.
6. `frontend/src/dock/` is the family's module, copied whole; `./formcel agents check` compares it with its `MANIFEST.json`. FormCel's changes go in `frontend/src/dock-adapter.ts` and `frontend/src/ui/dock-mount.ts`.

## Gotchas

- macOS shows the menus in the system menu bar only (v0.51.0); the in-window menu row exists on Linux, Windows, the browser and Android.
- The browser keeps some shortcuts for itself; check a new shortcut in a browser as well as in the desktop app.
- `npm run build` runs `tsc --noEmit` first, so a type error fails the build.

## Related

[[Architecture]] · [[Calculation-Engine]] · [[Desktop]] · [[Manual-Workspace]]
