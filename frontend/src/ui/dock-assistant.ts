import { esc, setText } from '../automation/dom';
import { runCommand } from './commands';
import { loadProviders } from './providers';

export const ASSISTANT_LABEL = 'Assistant';

export function mountDockAssistant(host: HTMLElement): void {
  host.innerHTML = `
    <div class="fc-dock-pane">
      <p class="fc-note">${esc("FormCel's assistant answers through the model provider you choose: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio or a provider of your own. It reads the selection and proposes cells, charts and PivotTables that you apply yourself.")}</p>
      <p class="fc-note fc-dock-pane-said" role="status"></p>
      <div class="fc-row-actions"><button type="button" class="fc-btn fc-btn-primary" data-a="open">Open the Assistant</button><button type="button" class="fc-btn" data-a="settings">Provider settings</button></div>
    </div>`;
  const said = host.querySelector<HTMLElement>('.fc-dock-pane-said')!;
  host.addEventListener('click', (e) => {
    const a = (e.target as HTMLElement).closest<HTMLElement>('[data-a]')?.dataset.a;
    if (a === 'open') void runCommand('assistant.panel').then((ran) => { if (!ran) setText(said, 'Open a workbook first: the Assistant works on the open workbook.'); });
    else if (a === 'settings') document.dispatchEvent(new CustomEvent('fc:settings', { detail: { section: 'Assistant and Services' } }));
  });
  void loadProviders().then(
    (s) => {
      const p = s.list.find((x) => x.id === s.active);
      setText(said, s.configured && p ? `Now: ${p.name}, model ${p.model}.` : 'No provider is chosen yet, so the assistant works offline with fixed rules.');
    },
    () => setText(said, 'The engine process could not be reached.'),
  );
}
