import '../styles/select-list.css';

const PAD = 4, SHARE = 0.75;
const CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
const DOWN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 10l5 5 5-5"/></svg>';

interface Row { node: HTMLElement; option: HTMLOptionElement }

export function installSelectLists(): void {
  const card = document.createElement('div'), list = document.createElement('div'), more = document.createElement('div');
  card.className = 'sel-card';
  card.hidden = true;
  list.className = 'sel-list';
  list.setAttribute('role', 'listbox');
  more.className = 'sel-more';
  more.setAttribute('aria-hidden', 'true');
  more.innerHTML = DOWN;
  card.append(list, more);
  (document.getElementById('overlay-root') ?? document.body).appendChild(card);
  let owner: HTMLSelectElement | null = null;
  let rows: Row[] = [];
  let at = -1, typed = '', typedAt = 0;

  const hint = (): void => { card.classList.toggle('has-more', list.scrollHeight - list.clientHeight - list.scrollTop > 1); };
  const mark = (i: number, reveal = true): void => {
    rows[at]?.node.classList.remove('is-picked');
    at = i;
    rows[at]?.node.classList.add('is-picked');
    if (reveal) rows[at]?.node.scrollIntoView({ block: 'nearest' });
  };
  const close = (): void => {
    if (!owner) return;
    owner = null;
    card.hidden = true;
  };
  const choose = (option: HTMLOptionElement): void => {
    const select = owner;
    close();
    if (!select || select.selectedIndex === option.index) return;
    select.selectedIndex = option.index;
    select.dispatchEvent(new Event('input', { bubbles: true }));
    select.dispatchEvent(new Event('change', { bubbles: true }));
  };
  const fill = (select: HTMLSelectElement): void => {
    list.textContent = '';
    rows = [];
    const add = (option: HTMLOptionElement, off: boolean): void => {
      if (option.hidden) return;
      const node = document.createElement('div'), mark = document.createElement('span'), label = document.createElement('span');
      node.className = 'sel-item';
      node.setAttribute('role', 'option');
      node.setAttribute('aria-selected', String(option.selected));
      mark.className = 'sel-check';
      if (option.selected) mark.innerHTML = CHECK;
      label.className = 'sel-label';
      label.textContent = option.label || option.textContent;
      node.append(mark, label);
      list.appendChild(node);
      if (off || option.disabled) { node.classList.add('is-off'); return; }
      rows.push({ node, option });
    };
    for (const child of Array.from(select.children)) {
      if (child instanceof HTMLOptionElement) { add(child, false); continue; }
      if (!(child instanceof HTMLOptGroupElement)) continue;
      const head = document.createElement('div');
      head.className = 'sel-head';
      head.textContent = child.label;
      list.appendChild(head);
      for (const o of Array.from(child.children)) if (o instanceof HTMLOptionElement) add(o, child.disabled);
    }
  };
  const show = (select: HTMLSelectElement): void => {
    fill(select);
    if (!rows.length) return;
    owner = select;
    typed = '';
    card.style.visibility = 'hidden';
    card.style.maxHeight = '';
    card.hidden = false;
    const box = select.getBoundingClientRect(), below = window.innerHeight - box.bottom - 2 * PAD, above = box.top - 2 * PAD;
    card.style.minWidth = `${Math.round(box.width)}px`;
    const cap = Math.floor(window.innerHeight * SHARE), need = Math.min(card.offsetHeight, cap), under = need <= below || below >= above;
    card.style.maxHeight = `${Math.max(0, Math.min(cap, Math.floor(under ? below : above)))}px`;
    const h = card.offsetHeight, w = card.offsetWidth;
    card.style.left = `${Math.round(Math.max(PAD, Math.min(box.left, window.innerWidth - w - PAD)))}px`;
    card.style.top = `${Math.round(under ? box.bottom + PAD : box.top - PAD - h)}px`;
    at = -1;
    mark(Math.max(0, rows.findIndex((r) => r.option.selected)));
    hint();
    card.style.visibility = '';
  };
  const eligible = (t: EventTarget | null): HTMLSelectElement | null => {
    const s = t instanceof Element ? t.closest('select') : null;
    return s && !s.disabled && !s.multiple && s.size <= 1 && !s.hasAttribute('data-native') && !window.matchMedia('(pointer: coarse)').matches ? s : null;
  };

  list.addEventListener('scroll', hint, { passive: true });
  list.addEventListener('pointermove', (e) => {
    const i = rows.findIndex((r) => r.node.contains(e.target as Node));
    if (i >= 0 && i !== at) mark(i, false);
  });
  for (const type of ['pointerdown', 'mousedown', 'click', 'contextmenu']) window.addEventListener(type, (e) => {
    if (!owner) return;
    const t = e.target as Node;
    if (card.contains(t)) {
      e.preventDefault();
      e.stopImmediatePropagation();
      const hit = type === 'click' ? rows.find((r) => r.node.contains(t)) : undefined;
      if (hit) choose(hit.option);
      return;
    }
    if (type === 'pointerdown' && !owner.contains(t)) close();
  }, true);
  window.addEventListener('mousedown', (e) => {
    const s = e.button === 0 ? eligible(e.target) : null;
    if (!s) return;
    e.preventDefault();
    s.focus({ preventScroll: true });
    if (owner === s) close(); else show(s);
  }, true);
  window.addEventListener('keydown', (e) => {
    if (!owner) {
      const s = eligible(e.target);
      const opens = e.key === ' ' || e.key === 'F4' || ((e.altKey || /Mac/.test(navigator.platform)) && (e.key === 'ArrowDown' || e.key === 'ArrowUp'));
      if (!s || !opens || e.ctrlKey || e.metaKey) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      show(s);
      return;
    }
    if (['Shift', 'Control', 'Alt', 'Meta'].includes(e.key)) return;
    if (e.key === 'Tab') { close(); return; }
    e.preventDefault();
    e.stopImmediatePropagation();
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowDown') mark(Math.min(at + 1, rows.length - 1));
    else if (e.key === 'ArrowUp') mark(Math.max(at - 1, 0));
    else if (e.key === 'Home') mark(0);
    else if (e.key === 'End') mark(rows.length - 1);
    else if (e.key === 'PageDown') mark(Math.min(at + 10, rows.length - 1));
    else if (e.key === 'PageUp') mark(Math.max(at - 10, 0));
    else if ((e.key === 'Enter' || (e.key === ' ' && !typed)) && rows[at]) choose(rows[at].option);
    else if (e.key.length === 1) {
      const now = performance.now();
      typed = now - typedAt < 700 ? typed + e.key.toLowerCase() : e.key.toLowerCase();
      typedAt = now;
      const from = typed.length === 1 ? at + 1 : Math.max(0, at);
      for (let k = 0; k < rows.length; k++) {
        const i = (from + k) % rows.length;
        if ((rows[i].node.textContent ?? '').trim().toLowerCase().startsWith(typed)) { mark(i); break; }
      }
    }
  }, true);
  window.addEventListener('blur', close);
  window.addEventListener('resize', close);
  window.addEventListener('scroll', (e) => { if (owner && e.target instanceof Node && !card.contains(e.target) && e.target.contains(owner)) close(); }, true);
}
