import { keyHeaders } from './window-key';

export type FormFactor = 'desktop' | 'tablet' | 'phone';

interface Platform {
  os?: string;
  form?: string;
  keyboard?: boolean;
}

interface Bridge {
  save(token: string, path: string, name: string, mime: string): void;
  termuxProbe(token: string): void;
  termuxAllow(token: string): void;
  termuxStart(token: string, id: string): void;
}

type Win = Window & {
  __FORM_PLATFORM__?: Platform;
  FormcelAndroid?: Bridge;
  __formcelAndroidDone?: (token: string, text: string) => void;
  __formcelOpen?: (names: string[]) => void;
};

const WAIT_MS = 120000;
const waiting = new Map<string, (text: string) => void>();
let serial = 0;

const platform = (): Platform | undefined => (window as Win).__FORM_PLATFORM__;

export const onAndroid = (): boolean => platform()?.os === 'android';

export function formFactor(): FormFactor {
  const form = platform()?.form;
  return form === 'desktop' || form === 'tablet' ? form : 'phone';
}

export const bridge = (): Bridge | undefined => (window as Win).FormcelAndroid;

export function ask(send: (token: string) => void, wait = WAIT_MS): Promise<string> {
  const token = `t${++serial}`;
  return new Promise((done) => {
    const timer = window.setTimeout(() => {
      waiting.delete(token);
      done('');
    }, wait);
    waiting.set(token, (text) => {
      window.clearTimeout(timer);
      done(text);
    });
    send(token);
  });
}

function paint(): void {
  const root = document.documentElement;
  const form = formFactor();
  if (root.getAttribute('data-platform') !== 'android') root.setAttribute('data-platform', 'android');
  if (root.getAttribute('data-form') !== form) root.setAttribute('data-form', form);
  root.toggleAttribute('data-keys', platform()?.keyboard === true);
}

async function bringIn(name: string): Promise<void> {
  const r = await fetch(`/api/android/inbox/${encodeURIComponent(name)}`, { headers: keyHeaders() }).catch(() => null);
  if (!r || !r.ok) return;
  const file = new File([await r.blob()], name);
  const carry = new DataTransfer();
  carry.items.add(file);
  window.dispatchEvent(new DragEvent('drop', { dataTransfer: carry, bubbles: true, cancelable: true }));
}

function nameOf(a: HTMLAnchorElement, type: string): string {
  if (a.download) return a.download;
  const last = decodeURIComponent(new URL(a.href, location.href).pathname.split('/').pop() ?? '');
  return last.includes('.') ? last.replace(/^export\./, 'Workbook.') : `Workbook.${type.includes('pdf') ? 'pdf' : 'xlsx'}`;
}

async function saveOut(a: HTMLAnchorElement): Promise<void> {
  const b = bridge();
  if (!b) return;
  const got = await fetch(a.href, { headers: a.href.startsWith('blob:') ? {} : keyHeaders() }).catch(() => null);
  if (!got || !got.ok) return;
  const blob = await got.blob();
  const disposition = got.headers.get('content-disposition') ?? '';
  const named = /filename\*=UTF-8''([^;]+)/i.exec(disposition)?.[1] ?? /filename="?([^";]+)"?/i.exec(disposition)?.[1];
  const name = named ? decodeURIComponent(named) : nameOf(a, blob.type);
  const r = await fetch(`/api/android/outbox?name=${encodeURIComponent(name)}`, { method: 'POST', headers: { 'content-type': 'application/octet-stream', ...keyHeaders() }, body: blob }).catch(() => null);
  if (!r || !r.ok) return;
  const placed = (await r.json()) as { path: string; name: string };
  await ask((t) => b.save(t, placed.path, placed.name, blob.type || 'application/octet-stream'));
}

export function mountAndroid(): void {
  if (!onAndroid()) return;
  const w = window as Win;
  w.__formcelAndroidDone = (token, text) => {
    const cb = waiting.get(token);
    waiting.delete(token);
    cb?.(text);
  };
  w.__formcelOpen = (names) => {
    for (const name of names) void bringIn(name);
  };
  paint();
  window.addEventListener('form-platform', paint);
  document.addEventListener('click', (e) => {
    const a = (e.target as Element | null)?.closest?.('a[download]') as HTMLAnchorElement | null;
    if (!a || !a.href) return;
    e.preventDefault();
    void saveOut(a);
  }, true);
}
