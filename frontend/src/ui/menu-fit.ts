import { icons } from './icons';
import { rootZoom } from './ui-scale';

export const MENU_PAD = 4;

const MENU_SHARE = 0.75;

export const menuCap = (top: number): number => {
  const tall = window.innerHeight / rootZoom();
  return Math.max(0, Math.min(Math.floor(tall * MENU_SHARE), Math.floor(tall - top - MENU_PAD)));
};

export const barFloor = (): number => {
  const r = document.querySelector('.fc-menubar')?.getBoundingClientRect();
  return r && r.height > 0 ? r.bottom / rootZoom() + MENU_PAD : MENU_PAD;
};

export function moreHint(cls: string): HTMLElement {
  const n = document.createElement('div');
  n.className = cls;
  n.setAttribute('aria-hidden', 'true');
  n.innerHTML = icons.moreBelow;
  return n;
}

export function showMore(card: HTMLElement, list: HTMLElement, instant = false): void {
  const more = !card.hidden && card.isConnected && list.scrollHeight - list.clientHeight - list.scrollTop > 1;
  if (instant) card.classList.add('no-fade');
  card.classList.toggle('has-more', more);
  if (instant) {
    void getComputedStyle(card.lastElementChild ?? card).opacity;
    card.classList.remove('no-fade');
  }
}
