import { api, el, setText } from '../automation/dom';
import { note, selectRow, textRow } from './controls';

export interface Provider {
  id: string;
  kind: 'preset' | 'custom';
  name: string;
  base_url: string;
  model: string;
  key_ref: string;
  api?: 'openai' | 'anthropic';
  key_set: boolean;
  last4: string | null;
  local: boolean;
  key_error?: string;
}

export interface Providers {
  active: string;
  list: Provider[];
  configured: boolean;
  store: { store: string; backend: string };
}

const ADD = '+add';
const plain = (p: Provider) => ({ id: p.id, kind: p.kind, name: p.name, base_url: p.base_url, model: p.model, key_ref: p.key_ref, ...(p.api ? { api: p.api } : {}) });
const failure = (err: unknown): string => (err instanceof Error ? err.message : String(err));

function syncOptions(parent: HTMLSelectElement | HTMLDataListElement, want: ReadonlyArray<readonly [string, string]>): void {
  want.forEach(([v, t], i) => {
    let o = parent.children[i] as HTMLOptionElement | undefined;
    if (!o) o = parent.appendChild(new Option(t, v));
    if (o.value !== v) o.value = v;
    if (o.text !== t) o.text = t;
  });
  while (parent.children.length > want.length) parent.lastElementChild!.remove();
}

export const loadProviders =(): Promise<Providers> => api<Providers>('GET', '/api/settings/providers');

export function providerEditor(onSaved: (s: Providers) => void = () => undefined): { el: HTMLElement; refresh(): Promise<void> } {
  let data: Providers | null = null;
  let current = '';
  const pick = selectRow('Provider', [], (v) => choose(v));
  const sel = pick.el.querySelector('select')!;
  const name = textRow('Name', () => undefined);
  const url = textRow('Address', () => undefined, { placeholder: 'https://host/v1' });
  const style = selectRow('API style', [['openai', 'OpenAI compatible (chat completions)'], ['anthropic', 'Anthropic Messages']], () => undefined);
  const styleSel = style.el.querySelector('select')!;
  const model = textRow('Model', () => undefined, { placeholder: 'Type a model id or list the models' });
  const list = el('datalist');
  list.id = `fc-models-${Math.random().toString(36).slice(2)}`;
  model.input.setAttribute('list', list.id);
  model.el.appendChild(list);
  const key = textRow('API key', () => undefined, { type: 'password', placeholder: 'Not shown again once saved' });
  const msg = note('', true);
  const save = el('button', 'fc-btn fc-btn-primary', 'Use this provider') as HTMLButtonElement;
  const models = el('button', 'fc-btn', 'List models') as HTMLButtonElement;
  const forget = el('button', 'fc-btn', 'Remove key') as HTMLButtonElement;
  const drop = el('button', 'fc-btn fc-btn-danger', 'Remove provider') as HTMLButtonElement;
  for (const b of [save, models, forget, drop]) b.type = 'button';
  const bar = el('div', 'fc-row-actions');
  bar.append(save, models, forget, drop);
  const root = el('div', 'fc-panel fc-providers');
  root.append(pick.el, name.el, url.el, style.el, model.el, key.el, bar, msg);

  const row = (): Provider | undefined => data?.list.find((p) => p.id === current);
  const where = (s: Providers): string => (s.store.store === 'system' ? "in your system's password store" : 'in an encrypted file in the data folder that only you can read');

  const paintOptions = (): void => {
    if (!data) return;
    const want = [...data.list.map((p) => [p.id, p.kind === 'custom' ? `${p.name} (your own)` : p.name] as const), [ADD, 'Add your own provider...'] as const];
    syncOptions(sel, want);
    pick.set(current);
  };

  const paintRow = (): void => {
    const p = row();
    if (!p || !data) return;
    const custom = p.kind === 'custom';
    name.el.hidden = !custom;
    style.el.hidden = !custom;
    name.set(p.name);
    url.set(p.base_url);
    url.input.readOnly = !p.local;
    style.set(p.api ?? 'openai');
    model.set(p.model);
    key.input.value = '';
    key.input.placeholder = p.key_set ? `A key ending in ${p.last4 ?? '...'} is saved. Type to replace it.` : p.local ? 'Most providers on your own computer need no key' : 'No key saved';
    forget.hidden = !p.key_set;
    drop.hidden = !custom;
    const on = data.active === p.id && data.configured;
    if (p.key_error) return setText(msg, p.key_error);
    setText(msg, on ? `The assistant and =AI() use ${p.name} with ${p.model}. The key is kept ${where(data)}, never in the window or a workbook.` : data.configured ? `The assistant uses another provider now. Choose a model here and press Use this provider to switch.` : 'No model provider is chosen yet, so the assistant works offline with fixed rules. Choose a provider and a model, add its key, then press Use this provider.');
  };

  const paint = (s: Providers, id?: string): void => {
    data = s;
    current = id && s.list.some((p) => p.id === id) ? id : s.active;
    paintOptions();
    paintRow();
  };

  const choose = (id: string): void => {
    if (!data) return;
    if (id === ADD) {
      let n = 1;
      while (data.list.some((p) => p.id === `custom-${n}`)) n++;
      const made: Provider = { id: `custom-${n}`, kind: 'custom', name: `My provider ${n}`, base_url: '', model: '', key_ref: `provider:custom-${n}`, api: 'openai', key_set: false, last4: null, local: true };
      data = { ...data, list: [...data.list, made] };
      current = made.id;
      paintOptions();
      paintRow();
      name.input.focus();
      return;
    }
    current = id;
    syncOptions(list, []);
    paintRow();
  };

  const edited = (): Provider[] => (data?.list ?? []).map((p) => (p.id !== current ? p : {
    ...p,
    name: p.kind === 'custom' ? name.input.value.trim() : p.name,
    base_url: p.local ? url.input.value.trim() : p.base_url,
    model: model.input.value.trim(),
    ...(p.kind === 'custom' ? { api: styleSel.value as 'openai' | 'anthropic' } : {}),
  }));

  const send = async (rows: Provider[], keys: Record<string, string | null>, active: string, said: string): Promise<void> => {
    try {
      const s = await api<Providers>('PUT', '/api/settings/providers', { active, list: rows.map(plain), keys });
      paint(s, current);
      if (said) setText(msg, said);
      onSaved(s);
    } catch (err) {
      setText(msg, failure(err));
    }
  };

  save.addEventListener('click', () => {
    const typed = key.input.value.trim();
    void send(edited(), typed ? { [current]: typed } : {}, current, '');
  });
  forget.addEventListener('click', () => void send(edited(), { [current]: '' }, data?.active ?? current, 'The key was removed.'));
  drop.addEventListener('click', () => {
    if (!data) return;
    const rest = data.list.filter((p) => p.id !== current);
    const active = data.active === current ? 'opencode-zen' : data.active;
    current = active;
    void send(rest, {}, active, 'The provider was removed.');
  });
  models.addEventListener('click', () => {
    const p = row();
    if (!p) return;
    setText(msg, `Asking ${p.name} for its models.`);
    void (async () => {
      try {
        if (p.local && url.input.value.trim() !== p.base_url) await send(edited(), {}, data?.active ?? current, '');
        const typed = key.input.value.trim();
        if (typed) await send(edited(), { [current]: typed }, data?.active ?? current, '');
        const r = await api<{ models: { id: string }[] }>('POST', '/api/settings/providers/models', { id: p.id });
        syncOptions(list, r.models.map((m) => [m.id, m.id] as const));
        setText(msg, r.models.length ? `${p.name} offers ${r.models.length} models. Pick one in Model, then press Use this provider.` : `${p.name} listed no models. Type the model id instead.`);
      } catch (err) {
        setText(msg, failure(err));
      }
    })();
  });

  return {
    el: root,
    async refresh() {
      try {
        paint(await loadProviders(), current || undefined);
      } catch {
        setText(msg, 'The engine process could not be reached.');
      }
    },
  };
}
