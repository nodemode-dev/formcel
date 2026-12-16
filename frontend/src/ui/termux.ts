import { esc, setText } from '../automation/dom';
import { ask, bridge } from './android';

export const TERMUX_LABEL = 'Termux agents';

const TX = {
  lead: 'Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. Each one Termux has gets a Start button here and opens in a Termux session.',
  checking: 'Asking Termux which agents it has.',
  none: 'Termux answered, and none of Claude Code, Codex, OpenCode or Grok Build is installed in it. Install one inside Termux (for example pkg install nodejs, then npm install -g @anthropic-ai/claude-code), then Check again.',
  noTermux: 'Termux is not installed. Install it from F-Droid or GitHub, then come back.',
  noBridge: 'This window is not inside FormCel for Android.',
  allow: 'Allow running commands in Termux',
  again: 'Check again',
};

interface Agent { id: string; program: string; label: string }
interface State { installed: boolean; permitted: boolean; answered: boolean; agents: Agent[]; steps: string[]; note: string }

function syncList<T>(parent: HTMLElement, items: T[], key: (item: T) => string, make: (item: T) => HTMLElement): void {
  const have = new Map([...parent.children].map((n) => [(n as HTMLElement).dataset.key ?? '', n as HTMLElement]));
  let at = parent.firstElementChild;
  const keep = new Set<string>();
  for (const item of items) {
    const k = key(item);
    keep.add(k);
    let node = have.get(k);
    if (!node) {
      node = make(item);
      node.dataset.key = k;
    }
    if (node === at) at = at.nextElementSibling;
    else parent.insertBefore(node, at);
  }
  for (const [k, node] of have) if (!keep.has(k)) node.remove();
}

export function mountTermux(host: HTMLElement): void {
  host.innerHTML = `
    <div class="fc-dock-pane">
      <p class="fc-note">${esc(TX.lead)}</p>
      <p class="fc-note fc-dock-pane-said" role="status"></p>
      <ol class="fc-termux-steps" hidden></ol>
      <div class="fc-row-actions"><button type="button" class="fc-btn" data-a="allow" hidden>${esc(TX.allow)}</button><button type="button" class="fc-btn" data-a="again">${esc(TX.again)}</button></div>
      <div class="fc-row-actions fc-termux-agents"></div>
    </div>`;
  const said = host.querySelector<HTMLElement>('.fc-dock-pane-said')!;
  const steps = host.querySelector<HTMLOListElement>('.fc-termux-steps')!;
  const allow = host.querySelector<HTMLButtonElement>('[data-a="allow"]')!;
  const again = host.querySelector<HTMLButtonElement>('[data-a="again"]')!;
  const list = host.querySelector<HTMLElement>('.fc-termux-agents')!;
  const b = bridge();

  const paint = (st: State | null): void => {
    if (!st) {
      setText(said, b ? TX.checking : TX.noBridge);
      return;
    }
    setText(said, !st.installed ? TX.noTermux : st.note || (st.answered && !st.agents.length ? TX.none : ''));
    steps.hidden = !st.installed || !st.steps.length;
    syncList(steps, st.steps, (s) => s, (s) => {
      const li = document.createElement('li');
      li.textContent = s;
      return li;
    });
    allow.hidden = !st.installed || st.permitted;
    syncList(list, st.agents, (a) => a.id, (a) => {
      const go = document.createElement('button');
      go.type = 'button';
      go.className = 'fc-btn fc-btn-primary';
      go.textContent = `Start ${a.label}`;
      go.addEventListener('click', () => {
        if (b) void ask((t) => b.termuxStart(t, a.id), 20000).then((ok) => setText(said, ok ? `${a.label} opened in Termux.` : `Termux did not start ${a.label}.`));
      });
      return go;
    });
  };

  const probe = (): void => {
    paint(null);
    if (!b) return;
    void ask((t) => b.termuxProbe(t), 20000).then((text) => {
      try {
        paint(JSON.parse(text) as State);
      } catch {
        paint({ installed: true, permitted: true, answered: false, agents: [], steps: [], note: 'Termux did not answer the check.' });
      }
    });
  };
  allow.addEventListener('click', () => {
    if (b) void ask((t) => b.termuxAllow(t)).then(probe);
  });
  again.addEventListener('click', probe);
  probe();
}
