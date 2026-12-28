import { setText } from '../automation/dom';
import { shell } from './desktop';
import { icon } from './icons';

export interface DesktopEntryStatus { outcome: 'none' | 'added' | 'updated' | 'kept' | 'off' | 'failed'; appimage: boolean; enabled: boolean; path: string }

const ADDED = 'FormCel was added to your applications menu. You can remove it now or turn this off at any time in Preferences, General.';
const REMOVED = 'FormCel was removed from your applications menu. Preferences, General can add it again.';
const FAILED = 'FormCel could not be removed from your applications menu. Try again.';

let asked: Promise<DesktopEntryStatus | undefined> | null = null;

export function desktopEntryStatus(fresh = false): Promise<DesktopEntryStatus | undefined> {
  if (!asked || fresh) asked = shell<DesktopEntryStatus>('desktop_entry_status');
  return asked;
}

export async function setDesktopEntry(on: boolean): Promise<void> {
  await shell('desktop_entry_set', { on });
  asked = null;
}

export async function desktopEntryNotice(after: HTMLElement): Promise<void> {
  const status = await desktopEntryStatus();
  if (status?.outcome !== 'added') return;
  const bar = document.createElement('div');
  bar.className = 'fc-secbar fc-entrybar';
  bar.setAttribute('role', 'status');
  bar.innerHTML = `<span class="fc-secbar-ic">${icon('info')}</span><span class="fc-secbar-t fc-secbar-m"></span><button type="button" class="fc-btn" data-a="remove">Remove</button><button type="button" class="fc-tool" data-a="dismiss" title="Close" aria-label="Close">${icon('close')}</button>`;
  setText(bar.querySelector('.fc-secbar-m')!, ADDED);
  const remove = bar.querySelector<HTMLButtonElement>('[data-a="remove"]')!;
  bar.addEventListener('click', (e) => {
    const a = (e.target as HTMLElement).closest<HTMLElement>('[data-a]')?.dataset.a;
    if (a === 'dismiss') bar.hidden = true;
    else if (a === 'remove' && !remove.disabled) {
      remove.disabled = true;
      void setDesktopEntry(false).then(() => desktopEntryStatus(true)).then((now) => {
        const gone = now?.enabled === false;
        setText(bar.querySelector('.fc-secbar-m')!, gone ? REMOVED : FAILED);
        remove.hidden = gone;
        remove.disabled = gone;
      });
    }
  });
  after.after(bar);
}
