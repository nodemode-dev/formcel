import { el } from './modal';
import { keyHeaders } from './window-key';

const UNAVAILABLE = 'The notices could not be loaded. THIRD-PARTY-NOTICES.txt beside the app holds the same text.';

async function noticesText(): Promise<string> {
  const res = await fetch('/api/notices', { headers: keyHeaders() });
  if (!res.ok) throw new Error(`notices: ${res.status}`);
  return res.text();
}

export function thirdPartyNotices(): HTMLElement {
  const text = el('pre', 'fc-notices-text', 'Loading the notices...');
  text.tabIndex = 0;
  const section = el('details', 'fc-notices');
  section.append(el('summary', '', 'Third-party notices'), text);
  let asked = false;
  section.addEventListener('toggle', () => {
    if (!section.open || asked) return;
    asked = true;
    noticesText()
      .then((body) => { text.textContent = body; })
      .catch(() => {
        asked = false;
        text.textContent = UNAVAILABLE;
      });
  });
  return section;
}
