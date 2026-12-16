import { isDesktop, shell } from './desktop';

let pulling: Promise<void> = Promise.resolve();

async function bringIn(path: string): Promise<void> {
  const bytes = await shell<ArrayBuffer>('opened_read', { path });
  if (!bytes) return;
  const name = path.split(/[\\/]/).pop() || 'Workbook.xlsx';
  const carry = new DataTransfer();
  carry.items.add(new File([bytes], name));
  window.dispatchEvent(new DragEvent('drop', { dataTransfer: carry, bubbles: true, cancelable: true }));
}

function pull(): Promise<void> {
  pulling = pulling.then(async () => {
    const paths = (await shell<string[]>('opened_take')) ?? [];
    for (const path of paths) await bringIn(path);
  });
  return pulling;
}

export function mountDesktopOpen(ready: Promise<unknown>): void {
  if (!isDesktop()) return;
  (window as Window & { __formcelOpenDesktop?: () => void }).__formcelOpenDesktop = () => void ready.then(pull);
  void ready.then(pull);
}
