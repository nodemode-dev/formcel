import { api, esc, setText } from '../automation/dom';
import { loadProviders } from './providers';

export const OLLAMA_LABEL = 'Ollama';

export function mountDockOllama(host: HTMLElement): void {
  host.innerHTML = `
    <div class="fc-dock-pane">
      <p class="fc-note">${esc('Ollama is reached by its address: a server on another computer on your network, or in Termux on this device. Set the address and the model under Ollama in Provider settings, then make it the provider the assistant uses.')}</p>
      <p class="fc-note fc-dock-pane-said" role="status"></p>
      <div class="fc-row-actions"><button type="button" class="fc-btn" data-a="check">Check the address</button><button type="button" class="fc-btn" data-a="settings">Provider settings</button></div>
    </div>`;
  const said = host.querySelector<HTMLElement>('.fc-dock-pane-said')!;
  const check = async (): Promise<void> => {
    setText(said, 'Asking the Ollama address for its models.');
    try {
      const s = await loadProviders();
      const p = s.list.find((x) => x.id === 'ollama');
      const r = await api<{ models: { id: string }[] }>('POST', '/api/settings/providers/models', { id: 'ollama' });
      const using = s.active === 'ollama' && s.configured ? ` The assistant uses it with ${p?.model}.` : '';
      setText(said, `Ollama answers at ${p?.base_url} with ${r.models.length} model${r.models.length === 1 ? '' : 's'}.${using}`);
    } catch (err) {
      setText(said, err instanceof Error ? err.message : String(err));
    }
  };
  host.addEventListener('click', (e) => {
    const a = (e.target as HTMLElement).closest<HTMLElement>('[data-a]')?.dataset.a;
    if (a === 'check') void check();
    else if (a === 'settings') document.dispatchEvent(new CustomEvent('fc:settings', { detail: { section: 'Assistant and Services' } }));
  });
  void check();
}
