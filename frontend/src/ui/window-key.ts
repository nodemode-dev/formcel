const HEADER = 'X-Formcel-Window-Key';
const STORE = 'formcel-window-key';
const CLAIM_STORE = 'formcel-window-claim';

let key = '';

function remembered(): string {
  try { return sessionStorage.getItem(STORE) ?? ''; } catch { return ''; }
}

function remember(value: string): void {
  try { sessionStorage.setItem(STORE, value); } catch { return; }
}

async function stillWorks(): Promise<boolean> {
  try {
    const res = await fetch('/api/window/check', { method: 'POST', headers: { [HEADER]: key } });
    return res.ok;
  } catch { return false; }
}

function claimCode(): string {
  const found = /(?:^#|&)claim=([A-Za-z0-9_-]{16,})/.exec(location.hash);
  if (found) {
    const rest = location.hash.replace(/(?:^#|&)claim=[A-Za-z0-9_-]+/, '').replace(/^&/, '');
    history.replaceState(history.state, '', location.pathname + location.search + (rest ? `#${rest}` : ''));
    return found[1];
  }
  try { return sessionStorage.getItem(CLAIM_STORE) ?? ''; } catch { return ''; }
}

function forgetClaim(): void {
  try { sessionStorage.removeItem(CLAIM_STORE); } catch { return; }
}

async function claimKey(): Promise<void> {
  const code = claimCode();
  forgetClaim();
  if (!code) return;
  try {
    const res = await fetch('/api/window/key', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code }) });
    const body = res.ok ? await res.json() as { key?: unknown } : {};
    if (typeof body.key === 'string' && body.key) { key = body.key; remember(key); }
  } catch { key = ''; }
}

export async function loadWindowKey(): Promise<void> {
  const holder = window as unknown as { __FORMCEL_WINDOW_KEY?: unknown };
  const given = holder.__FORMCEL_WINDOW_KEY;
  delete holder.__FORMCEL_WINDOW_KEY;
  if (typeof given === 'string' && given) { key = given; forgetClaim(); return; }
  key = remembered();
  if (key && await stillWorks()) { claimCode(); forgetClaim(); return; }
  key = '';
  await claimKey();
}

export const windowKey = (): string => key;

export const keyHeaders = (): Record<string, string> => (key ? { [HEADER]: key } : {});

export async function signedUrl(path: string, query = ''): Promise<string> {
  const res = await fetch('/api/window/ticket', { method: 'POST', headers: { 'Content-Type': 'application/json', ...keyHeaders() }, body: JSON.stringify({ path, query: new URLSearchParams(query).toString() }) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const t = await res.json() as { param: string; ticket: string };
  const q = new URLSearchParams(query);
  q.set(t.param, t.ticket);
  return `${path}?${q.toString()}`;
}

export function presentKey(ws: WebSocket): WebSocket {
  ws.addEventListener('open', () => ws.send(JSON.stringify({ type: 'key', key })), { once: true });
  return ws;
}
