import { agentActing } from '../automation/actor';
import { registerCommand } from './commands';
import { setDockKeeps } from './dock-keys';
import { Dock, type DockKind } from '../dock/dock';
import { api } from '../automation/dom';
import { DOCK_KEY, formcelDock } from '../dock-adapter';
import { DockTour } from '../dock-tour';

const INSTALLS =[['claude', 'Claude Code'], ['codex', 'Codex'], ['opencode', 'OpenCode'], ['grok', 'Grok Build'], ['cursor', 'Cursor'], ['antigravity', 'Antigravity'], ['ollama', 'Ollama']] as const;

function person(run: () => void | Promise<void>): () => void | Promise<void> {
  return () => {
    if (agentActing()) throw new Error('The terminal dock, Claude Code and Chat open only for the person at the window.');
    return run();
  };
}

let tourAgain = (): Promise<boolean> => Promise.resolve(false);

export function showDockTourAgain(): Promise<boolean> { return tourAgain(); }

export function mountDock(app: HTMLElement, titlebar: HTMLElement): Dock<'antigravity' | 'grok' | 'opencode' | 'ollama'> {
  const tour = new DockTour(DOCK_KEY, {
    load: async () => (await api<{ dock_tour_seen?: unknown }>('GET', '/api/settings/app')).dock_tour_seen === true,
    save: async (seen) => { await api('PUT', '/api/settings/app', { dock_tour_seen: seen }); },
  });
  const dock = new Dock(formcelDock(() => !document.querySelector('.fc-modal:not([hidden])') && tour.first()));
  tourAgain = async () => {
    await tour.set(false);
    if (!dock.isOpen()) return false;
    window.setTimeout(() => { void dock.guide(); });
    return true;
  };
  setDockKeeps((event) => dock.keeps(event));
  const cmd = (id: string, title: string, description: string, run: () => void | Promise<void>, extra: { keys?: string; checked?: () => boolean } = {}) =>
    registerCommand({ id, title, description, changes: false, run: person(run), ...extra });
  cmd('terminal-toggle', 'Terminal', 'Show or hide the terminal dock at the foot or the right side of the window. Programs in it keep running while it is hidden.', () => dock.toggle(), { keys: 'Mod+J', checked: () => dock.isOpen() });
  cmd('terminal-new', 'New Terminal', 'Open a new shell tab in the terminal dock.', () => dock.newTerminal());
  cmd('claude-code', 'Claude Code', 'Open Claude Code in a terminal tab with FormCel\'s tools attached, or hide the dock while it is showing.', () => dock.toggleKind('claude'), { checked: () => dock.isShowing('claude') });
  cmd('claude-chat', 'Chat with Claude', 'Open the Chat tab to ask Claude about your workbook; the conversation can continue in a Claude Code tab.', () => dock.toggleKind('chat'), { checked: () => dock.isShowing('chat') });
  for (const [kind, name] of INSTALLS) {
    cmd(`terminal-install-${kind}`, `Install ${name}`, `Run the maker's install command for ${name} on this computer in a new terminal tab, where the command shows. When it ends, the dock opens ${name} if it is now there.`, async () => { await dock.install(kind); });
  }
  const lit: [DockKind, HTMLElement | null][] = [['claude', titlebar.querySelector('.fc-tb-claude')], ['chat', titlebar.querySelector('.fc-tb-chat')], ['shell', titlebar.querySelector('.fc-tb-terminal')]];
  for (const [kind, button] of lit) button?.addEventListener('click', () => void dock.toggleKind(kind));
  dock.onTab = () => {
    for (const [kind, button] of lit) {
      const on = String(dock.isShowing(kind));
      if (button && button.getAttribute('aria-pressed') !== on) button.setAttribute('aria-pressed', on);
    }
  };
  dock.mount(app);
  return dock;
}
