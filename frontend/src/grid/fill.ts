const NUM = /^-?(\d+\.?\d*|\.\d+)$/;
const DATE = /^(\d{4})-(\d{2})-(\d{2})$/;
const US_DATE = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/;
const TAIL = /^(.*?)(\d+)$/;
const LISTS = [
  ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
  ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
  ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
  ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
  ['Q1', 'Q2', 'Q3', 'Q4'],
];

function step(nums: number[]): number {
  return nums.length < 2 ? 1 : (nums[nums.length - 1] - nums[0]) / (nums.length - 1);
}

const TIME = /^(\d{1,4}):([0-5]\d)(?::([0-5]\d))?( ?[AP]M)?$/i;
const UNIT = /^(-?)(\$?)(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(%?)$/;

function fmt(n: number): string {
  if (Number.isInteger(n)) return String(n);
  return String(Math.abs(n) < 1e-12 ? 0 : Number(n.toPrecision(15)));
}

function times(vals: string[], n: number): string[] | null {
  const ms = vals.map((v) => TIME.exec(v));
  if (!ms.every((m) => m)) return null;
  const secs = ms.map((m) => {
    const half = m![4]?.trim().toUpperCase();
    const h = half ? (Number(m![1]) % 12) + (half === 'PM' ? 12 : 0) : Number(m![1]);
    return h * 3600 + Number(m![2]) * 60 + Number(m![3] ?? 0);
  });
  const d = secs.length === 1 ? 3600 : Math.round(step(secs));
  const last = ms[ms.length - 1]!;
  const wrap = secs.every((s) => s < 86400);
  const two = (k: number) => String(k).padStart(2, '0');
  return Array.from({ length: n }, (_, i) => {
    let s = secs[secs.length - 1] + d * (i + 1);
    if (wrap) s = ((s % 86400) + 86400) % 86400;
    s = Math.max(0, s);
    const h = Math.floor(s / 3600);
    const shown = last[4] ? h % 12 || 12 : h;
    const half = last[4] ? `${last[4].startsWith(' ') ? ' ' : ''}${h < 12 ? 'AM' : 'PM'}` : '';
    const tail = last[3] !== undefined ? `:${two(s % 60)}` : '';
    return `${last[1].startsWith('0') ? two(shown) : shown}:${two(Math.floor(s / 60) % 60)}${tail}${half}`;
  });
}

function units(vals: string[], n: number): string[] | null {
  const ms = vals.map((v) => UNIT.exec(v));
  if (vals.length < 2 || !ms.every((m) => m && (m[2] || m[5]) && m[2] === ms[0]![2] && m[5] === ms[0]![5])) return null;
  const nums = ms.map((m) => Number(`${m![1]}${m![3].replace(/,/g, '')}${m![4] ?? ''}`));
  const d = step(nums);
  const places = Math.max(...ms.map((m) => (m![4] ? m![4].length - 1 : 0)));
  const grouped = ms.some((m) => m![3].includes(','));
  return Array.from({ length: n }, (_, i) => {
    const v = nums[nums.length - 1] + d * (i + 1);
    const body = Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: places, maximumFractionDigits: places, useGrouping: grouped });
    return `${v < 0 && /[1-9]/.test(body) ? '-' : ''}${ms[0]![2]}${body}${ms[0]![5]}`;
  });
}

function months(ds: number[], n: number): number[] | null {
  if (ds.length < 2) return null;
  const parts = ds.map((d) => new Date(d * 86400000));
  const index = parts.map((t) => t.getUTCFullYear() * 12 + t.getUTCMonth());
  const d = index[1] - index[0];
  const day = parts[0].getUTCDate();
  if (!d || !parts.every((t, i) => t.getUTCDate() === day && index[i] - index[0] === d * i)) return null;
  return Array.from({ length: n }, (_, i) => {
    const m = index[index.length - 1] + d * (i + 1);
    const year = Math.floor(m / 12);
    const end = new Date(Date.UTC(year, (m % 12) + 1, 0)).getUTCDate();
    return Date.UTC(year, m % 12, Math.min(day, end)) / 86400000;
  });
}

function days(s: string): number {
  const m = DATE.exec(s);
  if (m) return Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])) / 86400000;
  const u = US_DATE.exec(s)!;
  return Date.UTC(Number(u[3]), Number(u[1]) - 1, Number(u[2])) / 86400000;
}

function iso(d: number): string {
  return new Date(d * 86400000).toISOString().slice(0, 10);
}

function us(d: number): string {
  const t = new Date(d * 86400000);
  return `${t.getUTCMonth() + 1}/${t.getUTCDate()}/${t.getUTCFullYear()}`;
}

function caseLike(word: string, like: string): string {
  if (like === like.toUpperCase()) return word.toUpperCase();
  if (like === like.toLowerCase()) return word.toLowerCase();
  return word;
}

export function fillSeries(src: string[], n: number): string[] {
  const out: string[] = [];
  const vals = src.filter((v) => v !== '');
  if (!vals.length || vals.length !== src.length) {
    for (let i = 0; i < n; i++) out.push(src[i % src.length] ?? '');
    return out;
  }
  if (vals.every((v) => NUM.test(v))) {
    if (vals.length === 1) return Array(n).fill(vals[0]);
    const nums = vals.map(Number);
    const d = step(nums);
    for (let i = 1; i <= n; i++) out.push(fmt(nums[nums.length - 1] + d * i));
    return out;
  }
  if (vals.every((v) => DATE.test(v)) || vals.every((v) => US_DATE.test(v))) {
    const ds = vals.map(days);
    const d = vals.length === 1 ? 1 : Math.round(step(ds));
    const show = DATE.test(vals[0]) ? iso : us;
    const monthly = months(ds, n);
    if (monthly) return monthly.map(show);
    for (let i = 1; i <= n; i++) out.push(show(ds[ds.length - 1] + d * i));
    return out;
  }
  const known = times(vals, n) ?? units(vals, n);
  if (known) return known;
  for (const list of LISTS) {
    const lower = list.map((w) => w.toLowerCase());
    const idx = vals.map((v) => lower.indexOf(v.toLowerCase()));
    if (idx.every((i) => i >= 0)) {
      const d = idx.length === 1 ? 1 : Math.round(step(idx));
      const last = idx[idx.length - 1];
      const len = list.length;
      for (let i = 1; i <= n; i++) out.push(caseLike(list[(((last + d * i) % len) + len) % len], vals[vals.length - 1]));
      return out;
    }
  }
  const tails = vals.map((v) => TAIL.exec(v));
  if (tails.every((m) => m) && tails.every((m) => m![1] === tails[0]![1])) {
    const nums = tails.map((m) => Number(m![2]));
    const d = Math.round(step(nums)) || 1;
    const width = tails[tails.length - 1]![2].length;
    const pad = tails[tails.length - 1]![2].startsWith('0');
    for (let i = 1; i <= n; i++) {
      const k = nums[nums.length - 1] + d * i;
      out.push(`${tails[0]![1]}${pad ? String(Math.max(0, k)).padStart(width, '0') : k}`);
    }
    return out;
  }
  for (let i = 0; i < n; i++) out.push(src[i % src.length]);
  return out;
}
