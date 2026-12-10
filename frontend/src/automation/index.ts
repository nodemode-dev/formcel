import type { Changed } from '../engine';
import { a1 } from '../grid/a1';
import type { Grid } from '../grid/grid';
import { registerCommand, runCommand } from '../ui/commands';
import { icon } from '../ui/icons';
import { api, el } from './dom';
import { HostCalls } from './hostCalls';
import { blankAuto, type Auto, type Env, type Script } from './model';
import { ScriptRunner, type RunResult, type ScriptHost } from './scripts';
import { AssistantTab } from './tabAssistant';
import { DataTab } from './tabData';
import { Db } from './db';
import { PythonTab } from './tabPython';
import { DataForms } from '../forms/dataForm';
import { runHandler, type PyRun } from './pyHandlers';
import { engine } from '../engine';
import { parseRef } from '../grid/a1';
import { MoreTab } from './tabMore';
import { ScriptsTab } from './tabScripts';
import { PyCellEditor } from './pyCell';
import { ServerTab } from './tabServer';
import { setCustomFunctions } from '../ui/autocomplete';
import { metaOf, suggestion, type FnMeta } from './customMeta';
import { isAppsScript } from './scriptCheck';
import { strip } from './tsStrip';
import { setVbaRuntime } from '../vbalang/bridge';
import { macroAllowed } from '../vbalang/types';
import { askExternal } from './external';
import { VbaService } from '../vbalang/service';

export interface AppHooks {
  grid: Grid;
  book(): number;
  id(): string;
  sheets(): string[];
  title(): string;
  status(text: string, error?: boolean): void;
  addSheet(name: string): Promise<number>;
  renameSheet?(index: number, name: string): Promise<void>;
  deleteSheet?(index: number): Promise<void>;
  showSheet?(index: number): void;
  script: ScriptHost;
}

function compiled(s: Script): Script {
  if (!/@customfunction/.test(s.code) && !isAppsScript(s.code)) {
    const rest = { ...s };
    delete rest.js;
    return rest;
  }
  try {
    return { ...s, js: strip(s.code) };
  } catch {
    return s;
  }
}

const TABS: [string, string][] = [['scripts', 'Scripts'], ['python', 'Python'], ['server', 'Triggers'], ['assistant', 'Assistant'], ['data', 'Data'], ['more', 'More']];

export class Automation {
  private readonly auto: Auto = blankAuto();
  private readonly panel: HTMLElement;
  private readonly layer: HTMLElement;
  private readonly runner: ScriptRunner;
  private readonly calls: HostCalls;
  private readonly vba: VbaService;
  private readonly scripts: ScriptsTab;
  private readonly assistant: AssistantTab;
  private readonly data: DataTab;
  private readonly more: MoreTab;
  private readonly server: ServerTab;
  private readonly py: PyCellEditor;
  readonly db: Db;
  private readonly python: PythonTab;
  readonly forms: DataForms;
  private readonly panes: Record<string, HTMLElement>;
  private saveTimer = 0;
  private editTimer = 0;
  private drainTimer = 0;
  private readTimer = 0;
  private customTimer = 0;
  private fns = new Map<string, [Script, string]>();
  private quiet = false;
  private openId = '';
  private drag: { id: string; dx: number; dy: number; moved: boolean } | null = null;

  constructor(private readonly h: AppHooks) {
    this.runner = new ScriptRunner({
      book: () => h.book(),
      sheets: () => h.sheets(),
      title: () => h.title(),
      grid: h.grid,
      addSheet: (n) => h.addSheet(n),
      renameSheet: h.renameSheet,
      deleteSheet: h.deleteSheet,
      showSheet: h.showSheet,
      log: (l, t) => this.scripts.log(l, t),
      host: h.script,
    });
    this.vba = new VbaService({ runner: this.runner, book: () => h.book(), workbook: () => h.id(), sheets: () => h.sheets(), status: (t, e) => h.status(t, e) });
    setVbaRuntime(this.vba);
    this.calls = new HostCalls({
      book: () => h.book(),
      workbook: () => h.id(),
      patch: (c) => h.grid.patch(c),
      custom: async (name, args, stream) => {
        const f = this.fns.get(name.toUpperCase());
        if (!f) return this.vba.call(name, args);
        if (!(await macroAllowed('function', h.id()))) throw Object.assign(new Error('Macros are disabled.'), { excelCode: '#NAME?' });
        return this.runner.call(f[0].code, f[1], args, stream);
      },
      cancel: () => this.runner.cancelStreams(),
      note: (t) => h.status(t.slice(0, 140), true),
      askExternal: () => void askExternal(h.id()).then((on) => { if (on) void this.calls.drain(true, true); }),
    });
    const env: Env = {
      auto: this.auto,
      grid: h.grid,
      runner: this.runner,
      calls: this.calls,
      changed: () => this.persist(),
      book: () => h.book(),
      id: () => h.id(),
      sheets: () => h.sheets(),
      selection: () => h.grid.selection(),
      status: (t, e) => h.status(t, e),
      addSheet: (n) => h.addSheet(n),
      runScript: (id, ev) => this.runScript(id, ev),
      customChanged: () => this.customSoon(),
    };
    this.scripts = new ScriptsTab(env);
    this.assistant = new AssistantTab(env);
    this.data = new DataTab(env);
    this.more = new MoreTab(env, () => this.scripts.reload());
    this.server = new ServerTab(env);
    this.python = new PythonTab(env);
    this.forms = new DataForms({ id: () => h.id(), setting: (k) => this.setting(k), setSetting: (k, v) => this.setSetting(k, v), status: (t, e) => h.status(t, e) });
    this.db = new Db({ id: () => h.id(), setting: (k) => this.setting(k), setSetting: (k, v) => this.setSetting(k, v), saveNow: () => this.saveNow() });
    this.py = new PyCellEditor({ grid: h.grid, book: () => h.book(), sheets: () => h.sheets(), status: (t, e) => h.status(t, e), drain: () => this.calls.drain(false, true) });
    this.panel = el('section', 'fc-auto');
    this.panel.hidden = true;
    this.panel.setAttribute('aria-label', 'Automation');
    this.panel.innerHTML = `<header class="fc-auto-head"><div class="fc-auto-tabs" role="tablist">${TABS.map(([k, l]) => `<button type="button" class="fc-auto-tab" role="tab" data-tab="${k}">${l}</button>`).join('')}</div><button type="button" class="fc-tool" data-act="close" title="Close" aria-label="Close">${icon('close')}</button></header><div class="fc-auto-body"></div>`;
    const body = this.panel.querySelector<HTMLElement>('.fc-auto-body')!;
    this.panes = { scripts: this.scripts.root, python: this.python.root, assistant: this.assistant.root, data: this.data.root, server: this.server.root, more: this.more.root };
    for (const p of Object.values(this.panes)) {
      p.hidden = true;
      body.appendChild(p);
    }
    this.panel.addEventListener('click', (e) => {
      const t = (e.target as HTMLElement).closest<HTMLElement>('[data-tab],[data-act]');
      if (!t) return;
      if (t.dataset.tab) this.show(t.dataset.tab);
      else if (t.dataset.act === 'close') this.panel.hidden = true;
    });
    this.layer = el('div', 'fc-btnlayer');
    const root = document.getElementById('overlay-root')!;
    root.appendChild(this.panel);
    root.appendChild(this.py.root);
    root.appendChild(this.layer);
    this.layer.addEventListener('pointerdown', (e) => this.btnDown(e));
    this.layer.addEventListener('contextmenu', (e) => this.btnMenu(e));
    document.addEventListener('pointermove', (e) => this.btnMove(e));
    document.addEventListener('pointerup', () => this.btnUp());
    document.addEventListener('fc-buttons', () => this.paintButtons());
    window.addEventListener('resize', () => this.placeButtons());
    this.commands();
  }

  private commands(): void {
    const cmd = (id: string, title: string, description: string, run: () => void | Promise<void>) => registerCommand({ id, title, description, changes: false, run });
    cmd('automate.panel', 'Scripts', 'Open the script editor: write TypeScript against the FormCel workbook API, run it, record actions, add buttons and triggers.', () => this.show('scripts'));
    cmd('assistant.panel', 'Assistant', 'Open the assistant: ask about the selection, get formulas, tables and filled columns as proposals you apply yourself. It needs a model endpoint you set.', () => this.show('assistant'));
    cmd('data.panel', 'Data connections', 'Import web tables, build and refresh queries from CSV, JSON, web tables, sheets and SQLite files.', () => this.show('data'));
    registerCommand({ id: 'data.dbQuery', params: ['sql', 'params', 'path'], paths: ['path'], title: 'Query the database', description: 'Run one SELECT on a SQLite file and return its columns and rows. Params: sql, params (named @values), path (defaults to the workbook database).', changes: false, run: (p) => this.db.query(p) });
    registerCommand({ id: 'data.dbExec', params: ['sql', 'params', 'path'], paths: ['path'], title: 'Save to the database', description: 'Run one INSERT, UPDATE or DELETE on a SQLite file this workbook may save to. Params: sql, params (named @values), path (defaults to the workbook database).', changes: true, run: (p) => this.db.exec(p) });
    registerCommand({ id: 'data.dbAllowWrite', params: ['path'], paths: ['path'], title: 'Allow saving to a database', description: 'Ask the person, once per database, to let this workbook save to a SQLite file. Params: path (full path; defaults to the workbook database).', changes: true, run: (p) => this.db.allow(p) });
    cmd('automate.record', 'Record actions', 'Start recording cell edits, formats and sorts into a script.', () => {
      this.show('scripts');
      (this.panes.scripts.querySelector('[data-a="record"]') as HTMLButtonElement).click();
    });
    cmd('python.panel', 'Python handlers', 'Open the Python tab: write handlers that buttons and data forms run, with db.query, db.execute and put.', () => this.show('python'));
    registerCommand({ id: 'python.run', params: ['name'], title: 'Run a Python handler', description: 'Run a Python handler of this workbook and write the cells it puts. Params: name.', changes: true, run: async (p) => {
      const r = await this.runPy(typeof p?.name === 'string' ? p.name : '', { type: 'command' });
      for (const [ref, v] of r.writes) await this.write(ref, v);
      return r;
    } });
    registerCommand({ id: 'report.run', params: ['template', 'sql', 'out', 'overwrite'], paths: ['out'], title: 'Run a report', description: 'Print a list report through FormTxt from the workbook database: FormTxt merges the rows into a document and writes a PDF. Params: template (FormTxt document id), sql, out (file to write), overwrite (true to replace a file that already exists; default false). FormTxt must be open.', changes: false, run: async (p) => {
      const template = typeof p?.template === 'string' ? p.template.trim() : '';
      if (!template) throw new Error('Name the FormTxt document with template=<id>.');
      const r = await api<{ file?: string | null; records?: number }>('POST', `/api/workbooks/${this.h.id()}/report`, { template, sql: typeof p?.sql === 'string' ? p.sql : '', ...(typeof p?.out === 'string' && p.out ? { out: p.out, overwrite: p.overwrite === true } : {}) });
      this.h.status(r.file ? `Report written to ${r.file}` : `Report made from ${r.records ?? 0} records`);
      return r;
    } });
    registerCommand({ id: 'python.cell', title: 'Python cell', description: 'Edit the active cell as Python: write code with xl() to read ranges and pandas to shape them, and a DataFrame result spills with its headers.', changes: true, keys: 'Ctrl+Alt+Shift+P', run: () => this.py.open() });
    cmd('automate.run', 'Run script', 'Run the script shown in the script editor.', () => void this.scripts.runCurrent());
    cmd('data.refresh', 'Refresh all data', 'Fetch web functions and run every saved query again.', async () => {
      await this.calls.drain(true, true);
      for (const q of this.auto.queries) await this.data.refresh(q.id);
      await runCommand('datatypes.refresh-all');
    });
  }

  show(tab: string): void {
    for (const [k, p] of Object.entries(this.panes)) p.hidden = k !== tab;
    for (const b of this.panel.querySelectorAll<HTMLElement>('[data-tab]')) b.setAttribute('aria-selected', String(b.dataset.tab === tab));
    this.panel.hidden = false;
    if (tab === 'assistant') void this.assistant.load();
    if (tab === 'more') void this.more.load();
    if (tab === 'server') void this.server.load();
    if (tab === 'data') this.data.reload();
    if (tab === 'python') this.python.reload();
  }

  async runPy(name: string, event: Record<string, unknown> = {}): Promise<PyRun> {
    if (!name) throw new Error('Name a Python handler with name=handler1.');
    await this.saveNow();
    return runHandler(this.h.id(), name, event);
  }

  async write(ref: string, value: unknown): Promise<void> {
    const b = parseRef(String(ref).toUpperCase());
    if (!b) throw new Error(`${ref} is not a cell such as B2.`);
    const c = await engine().apply(this.h.book(), [[b.r0, b.c0, value === null || value === undefined ? '' : String(value)]], this.h.grid.sheetIndex);
    await this.h.grid.commitEdits(c);
  }

  opened(id: string, raw: Partial<Auto> | undefined): void {
    this.openId = id;
    Object.assign(this.auto, blankAuto(), raw ?? {});
    this.calls.reset();
    this.fns = new Map();
    this.scripts.reload();
    this.data.reload();
    this.data.start();
    this.more.paintButtons();
    this.paintButtons();
    this.layer.hidden = false;
    void this.calls.drain();
    this.customSoon();
    void this.vba.open().then(() => this.customSoon());
    window.setTimeout(() => {
      this.server.opened();
      for (const s of this.auto.scripts) if (s.triggers?.open) void this.runScript(s.id, { type: 'open' });
      this.data.openOnOpen();
    }, 600);
  }

  closed(): void {
    this.openId = '';
    this.panel.hidden = true;
    this.layer.hidden = true;
    this.scripts.stopTimers();
    this.server.stop();
    this.data.stop();
    this.runner.stop();
  }

  drain(fresh = false, all = false): Promise<void> {
    return this.calls.drain(fresh, all);
  }

  edited(changes: Changed[]): void {
    window.clearTimeout(this.drainTimer);
    this.drainTimer = window.setTimeout(() => void this.calls.drain(), 80);
    window.clearTimeout(this.readTimer);
    this.readTimer = window.setTimeout(() => void this.calls.drain(false, false, true), 1300);
    this.vbaChanged(changes);
    if (this.quiet || !this.auto.scripts.some((s) => s.triggers?.edit)) return;
    const [s, r, c] = changes[0] ?? [0, 0, 0];
    window.clearTimeout(this.editTimer);
    this.editTimer = window.setTimeout(() => {
      for (const sc of this.auto.scripts) if (sc.triggers?.edit) void this.runScript(sc.id, { type: 'edit', sheet: this.h.sheets()[s] ?? '', address: a1(r, c) });
    }, 700);
  }

  private vbaTimer = 0;

  private vbaChanged(changes: Changed[]): void {
    if (this.vba.busy || !this.vba.hasProject() || !changes.length) return;
    window.clearTimeout(this.vbaTimer);
    this.vbaTimer = window.setTimeout(() => {
      const sheet = changes[0][0];
      const mine = changes.filter((c) => c[0] === sheet);
      const rows = mine.map((c) => c[1]);
      const cols = mine.map((c) => c[2]);
      const name = this.h.sheets()[sheet];
      if (!name) return;
      void this.vba.fire({ name: 'Change', sheet: name, target: { sheet: name, r0: Math.min(...rows), c0: Math.min(...cols), r1: Math.max(...rows), c1: Math.max(...cols) } });
    }, 250);
  }

  scriptList(): { id: string; name: string }[] {
    return this.auto.scripts.map((s) => ({ id: s.id, name: s.name }));
  }

  setting<T>(key: string): T | undefined {
    return this.auto.settings[key] as T | undefined;
  }

  setSetting(key: string, value: unknown): void {
    this.auto.settings[key] = value;
    this.persist();
  }

  runForObject(id: string, name: string): void {
    this.h.status(`Running ${name}`);
    void this.runScript(id, { type: 'button' }).then((r) => {
      if (r.ok) this.h.status(`${name} finished`);
      this.h.grid.focus();
    });
  }

  private async runScript(id: string, event?: unknown): Promise<RunResult> {
    const s = this.auto.scripts.find((x) => x.id === id);
    if (!s) return { ok: false, error: 'That script no longer exists.' };
    if (isAppsScript(s.code)) return this.runOnEngine(s);
    this.quiet = true;
    try {
      const r = await this.runner.run(s.code, event);
      if (!r.ok) {
        this.scripts.log('error', r.error ?? 'The script failed.');
        this.h.status(`${s.name}: ${r.error ?? 'failed'}`.slice(0, 140), true);
      }
      return r;
    } finally {
      window.setTimeout(() => {
        this.quiet = false;
      }, 900);
      void this.calls.drain();
    }
  }

  private async runOnEngine(s: Script): Promise<RunResult> {
    const names = [...s.code.matchAll(/(?:^|\n)\s*function\s+([A-Za-z_$][\w$]*)\s*\(/g)].map((m) => m[1]);
    const fn = names.includes('main') ? 'main' : names.find((n) => !/^on(Open|Edit|Change|Install)$/.test(n)) ?? names[0];
    if (!fn) return { ok: false, error: 'Write a function to run.' };
    await this.saveNow();
    try {
      const r = await api<{ ok: boolean; error: string; logs: string[]; toasts: { message: string }[]; alerts: string[]; result: unknown }>('POST', `/api/workbooks/${this.openId}/server-scripts/run`, { fn, args: [] });
      for (const l of r.logs) this.scripts.log('log', l);
      for (const t of r.toasts) this.h.status(t.message);
      for (const a of r.alerts) this.h.status(a);
      if (!r.ok) {
        this.scripts.log('error', r.error);
        this.h.status(`${s.name}: ${r.error}`.slice(0, 140), true);
      }
      return { ok: r.ok, error: r.error, result: r.result ?? undefined };
    } catch (err) {
      return { ok: false, error: err instanceof Error ? err.message : String(err) };
    }
  }

  private customSoon(): void {
    window.clearTimeout(this.customTimer);
    this.customTimer = window.setTimeout(async () => {
      await this.scripts.customNames();
      const raw = new Map<string, [Script, string]>();
      for (const s of this.auto.scripts) for (const n of await this.runner.scan(s.code)) raw.set(n.toUpperCase(), [s, n]);
      this.fns = raw;
      const metas: FnMeta[] = [];
      for (const s of this.auto.scripts) {
        const docs = metaOf(s.code);
        for (const m of [...docs, ...(s.meta ?? []).filter((x) => !docs.some((d) => d.name.toUpperCase() === x.name.toUpperCase()))]) if (raw.has(m.name.toUpperCase())) metas.push(m);
      }
      const known = new Set(metas.map((m) => m.name.toUpperCase()));
      const plain = [...raw.values()].filter(([, n]) => !known.has(n.toUpperCase())).map(([, n]): FnMeta => ({ name: n, description: '', helpUrl: '', parameters: [], options: { stream: false, volatile: false, cancelable: false, requiresAddress: false }, result: { dimensionality: 'scalar' } }));
      setCustomFunctions([...metas, ...plain].map((m) => suggestion(m)));
      this.calls.setTraits(metas.filter((m) => m.options.stream).map((m) => m.name), metas.filter((m) => m.options.volatile).map((m) => m.name));
      const vbaFns = (await this.vba.functions()).filter((n) => !raw.has(n.toUpperCase()));
      setCustomFunctions([...metas, ...plain, ...vbaFns.map((n): FnMeta => ({ name: n, description: 'VBA function', helpUrl: '', parameters: [], options: { stream: false, volatile: false, cancelable: false, requiresAddress: false }, result: { dimensionality: 'scalar' } }))].map((m) => suggestion(m)));
      await this.calls.setCustom([...raw.keys(), ...vbaFns.map((n) => n.toUpperCase())]);
    }, 300);
  }

  private async saveNow(): Promise<void> {
    window.clearTimeout(this.saveTimer);
    const id = this.openId;
    if (!id) return;
    const { queries, buttons, settings } = this.auto;
    const scripts = this.auto.scripts.map((s) => compiled(s));
    await api('PUT', `/api/workbooks/${id}/automation`, { scripts, queries, buttons, settings }).catch((err: unknown) => this.h.status(err instanceof Error ? err.message : 'Scripts were not saved', true));
  }

  private persist(): void {
    window.clearTimeout(this.saveTimer);
    this.saveTimer = window.setTimeout(() => void this.saveNow(), 700);
  }

  private paintButtons(): void {
    const want = this.auto.buttons;
    const have = [...this.layer.children] as HTMLElement[];
    for (const b of want) {
      let node = have.find((n) => n.dataset.id === b.id);
      if (!node) {
        node = el('button', 'fc-btn fc-auto-button');
        node.setAttribute('type', 'button');
        node.dataset.id = b.id;
        this.layer.appendChild(node);
      }
      if (node.textContent !== b.label) node.textContent = b.label;
    }
    for (const n of have) if (!want.some((b) => b.id === n.dataset.id)) n.remove();
    this.placeButtons();
  }

  private placeButtons(): void {
    const r = this.h.grid.el.getBoundingClientRect();
    for (const n of this.layer.children as HTMLCollectionOf<HTMLElement>) {
      const b = this.auto.buttons.find((x) => x.id === n.dataset.id);
      if (!b) continue;
      n.style.left = `${Math.round(r.left + b.x)}px`;
      n.style.top = `${Math.round(r.top + b.y)}px`;
    }
  }

  private btnDown(e: PointerEvent): void {
    const n = (e.target as HTMLElement).closest<HTMLElement>('[data-id]');
    if (!n || e.button !== 0) return;
    const b = this.auto.buttons.find((x) => x.id === n.dataset.id);
    if (!b) return;
    const g = this.h.grid.el.getBoundingClientRect();
    this.drag = { id: b.id, dx: e.clientX - (g.left + b.x), dy: e.clientY - (g.top + b.y), moved: false };
  }

  private btnMove(e: PointerEvent): void {
    const d = this.drag;
    if (!d) return;
    const b = this.auto.buttons.find((x) => x.id === d.id);
    if (!b) return;
    const g = this.h.grid.el.getBoundingClientRect();
    const x = e.clientX - g.left - d.dx;
    const y = e.clientY - g.top - d.dy;
    if (!d.moved && Math.abs(x - b.x) + Math.abs(y - b.y) < 5) return;
    d.moved = true;
    b.x = Math.max(0, Math.min(g.width - 40, Math.round(x)));
    b.y = Math.max(0, Math.min(g.height - 24, Math.round(y)));
    this.placeButtons();
  }

  private btnUp(): void {
    const d = this.drag;
    this.drag = null;
    if (!d) return;
    if (d.moved) this.persist();
    else {
      const b = this.auto.buttons.find((x) => x.id === d.id);
      if (b) void this.runScript(b.script, { type: 'button' }).then(() => this.h.grid.focus());
    }
  }

  private btnMenu(e: MouseEvent): void {
    const n = (e.target as HTMLElement).closest<HTMLElement>('[data-id]');
    if (!n) return;
    e.preventDefault();
    this.show('more');
  }
}
