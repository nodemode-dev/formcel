import { hideBrowserMenu } from './ui/browser-menu';
import { bootScale, syncScale, zoomIn, zoomOut, zoomReset } from './ui/ui-scale';
import { engine } from './engine';
import { activateAll } from './extensions/registry';
import { App } from './app';
import { mountShell, setStatus } from './ui/shell';
import { registerPwa } from './pwa';
import { registerCommand } from './ui/commands';
import { CaptionButtons, TitleTools } from './ui/titlebar';
import { fontsOrTimeout, revealApp } from './ui/desktop';
import { loadWindowKey } from './ui/window-key';
import { desktopEntryNotice } from './ui/desktop-entry';
import { mountAndroid } from './ui/android';
import { mountDesktopOpen } from './ui/desktop-open';

hideBrowserMenu();
mountAndroid();
bootScale();
void syncScale();
registerPwa();

interface Health {
  ok: boolean;
  engine: { loaded: boolean; version: string | null; probe?: string };
}

async function checkEngines(): Promise<[string, Health]> {
  const [wasm, health] = await Promise.all([
    engine().version(),
    fetch('/api/health').then((r) => (r.ok ? (r.json() as Promise<Health>) : Promise.reject(new Error(`HTTP ${r.status}`)))),
  ]);
  return [wasm, health];
}

const parts = mountShell(document.getElementById('app')!);
const titlebar = parts.status.closest<HTMLElement>('.fc-titlebar')!;
const caption = new CaptionButtons(titlebar);
new TitleTools(titlebar);
registerCommand({
  id: 'view.desktop-title-bar',
  title: "Use the desktop's titlebar",
  description: "Linux: use the desktop's own titlebar, with FormCel's menus in the row under it, instead of FormCel's titlebar.",
  changes: false,
  enabled: () => caption.canChoose(),
  checked: () => caption.desktopTitlebar(),
  run: () => caption.toggle(),
});
registerCommand({ id: 'view.ui-zoom-in', title: 'Interface Zoom In', description: 'Make the whole window larger by 10%, up to 200%. The sheet zoom stays as it is.', changes: false, run: () => void zoomIn() });
registerCommand({ id: 'view.ui-zoom-out', title: 'Interface Zoom Out', description: 'Make the whole window smaller by 10%, down to 50%. The sheet zoom stays as it is.', changes: false, run: () => void zoomOut() });
registerCommand({ id: 'view.ui-zoom-reset', title: 'Interface Actual Size', description: 'Show the whole window at 100% again. The sheet zoom stays as it is.', changes: false, run: () => void zoomReset() });
activateAll(engine());
await loadWindowKey();
const app = new App(parts);
const entry = desktopEntryNotice(parts.toolbar);
mountDesktopOpen(app.ready);
void Promise.race([Promise.all([app.ready, entry]), new Promise((done) => setTimeout(done, 2500))])
  .then(() => fontsOrTimeout(2500))
  .then(revealApp);

checkEngines().then(
  ([wasm, health]) => {
    const py = health.engine.version;
    if (health.ok && py === wasm) {
      setStatus(parts, 'ok', `Engine ${wasm}`, `Window engine ${wasm} (WebAssembly) and engine process ${py} (Python module) are the same build.`);
    } else {
      setStatus(parts, 'down', 'Engine mismatch', `Window engine ${wasm}, engine process ${py ?? 'not loaded'}. Run ./formcel_oc_install again.`);
    }
  },
  (err: unknown) => {
    setStatus(parts, 'down', 'Engine offline', `Could not reach the engine: ${err instanceof Error ? err.message : String(err)}. Start it with ./formcel.`);
  },
);
