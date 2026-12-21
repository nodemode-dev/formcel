export interface TourStore { load(): Promise<boolean>; save(seen: boolean): Promise<void> }

export class DockTour {
  private seen: boolean | null = null;

  constructor(private readonly key: string, private readonly store: TourStore) {
    const built = new MutationObserver(() => {
      const card = document.querySelector<HTMLElement>('.ft-tour');
      if (!card) return;
      built.disconnect();
      this.follow(card);
    });
    built.observe(document.body, { childList: true });
    void this.load();
  }

  first(): boolean {
    if (this.seen === null) void this.load();
    return this.seen === false;
  }

  async set(seen: boolean): Promise<void> {
    this.seen = seen;
    if (!seen) this.clearMark();
    await this.store.save(seen);
    this.clearMark();
  }

  private follow(card: HTMLElement): void {
    let open = !card.hidden;
    new MutationObserver(() => {
      if (open && card.hidden) void this.set(true).catch(() => undefined);
      open = !card.hidden;
    }).observe(card, { attributes: true, attributeFilter: ['hidden'] });
  }

  private async load(): Promise<void> {
    try {
      const kept = await this.store.load();
      const marked = this.layout()?.seen === true;
      this.seen = kept || marked;
      if (marked && !kept) await this.store.save(true);
      if (marked) this.clearMark();
    } catch { return; }
  }

  private layout(): Record<string, unknown> | null {
    try {
      const v: unknown = JSON.parse(localStorage.getItem(this.key) ?? 'null');
      return v && typeof v === 'object' ? v as Record<string, unknown> : null;
    } catch { return null; }
  }

  private clearMark(): void {
    const kept = this.layout();
    if (!kept || !('seen' in kept)) return;
    const { seen: _seen, ...rest } = kept;
    try { localStorage.setItem(this.key, JSON.stringify(rest)); } catch { return; }
  }
}
