export type Cells = [number, number, string][];

export interface QueuedRequest {
  method: string;
  url: string;
  body: unknown;
  once?: string;
}

export interface Entry {
  id?: number;
  wid: string;
  sheet: number;
  cells: Cells;
  req?: QueuedRequest;
  at: number;
}

const memory: Entry[] = [];

export function opId(): string {
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

const DB = 'formcel.offline';
const STORE = 'queue';

function open(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === 'undefined') {
      reject(new Error('No local storage for the queue.'));
      return;
    }
    const req = indexedDB.open(DB, 1);
    req.onupgradeneeded = () => {
      req.result.createObjectStore(STORE, { keyPath: 'id', autoIncrement: true }).createIndex('wid', 'wid');
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error ?? new Error('The queue could not be opened.'));
  });
}

function done<T>(tx: IDBTransaction, value: () => T): Promise<T> {
  return new Promise((resolve, reject) => {
    tx.oncomplete = () => resolve(value());
    tx.onerror = () => reject(tx.error ?? new Error('The queue could not be written.'));
    tx.onabort = () => reject(tx.error ?? new Error('The queue could not be written.'));
  });
}

export function isNetworkFailure(err: unknown): boolean {
  if (err instanceof TypeError) return true;
  return err instanceof Error && /answered (5\d\d|0)\b/.test(err.message);
}

async function put(entry: Entry): Promise<void> {
  if (!memory.some((e) => e.wid === entry.wid)) {
    try {
      const db = await open();
      const tx = db.transaction(STORE, 'readwrite');
      tx.objectStore(STORE).add(entry);
      await done(tx, () => undefined);
      db.close();
      return;
    } catch {}
  }
  memory.push(entry);
}

export function keep(wid: string, sheet: number, cells: Cells): Promise<void> {
  return put({ wid, sheet, cells, at: Date.now() });
}

export function keepRequest(wid: string, req: QueuedRequest): Promise<void> {
  return put({ wid, sheet: 0, cells: [], req, at: Date.now() });
}

export async function waiting(wid: string): Promise<number> {
  try {
    const db = await open();
    const tx = db.transaction(STORE, 'readonly');
    const req = tx.objectStore(STORE).index('wid').count(wid);
    const n = await done(tx, () => req.result);
    db.close();
    return n + memory.filter((e) => e.wid === wid).length;
  } catch {
    return memory.filter((e) => e.wid === wid).length;
  }
}

async function stored(db: IDBDatabase, wid: string): Promise<Entry[]> {
  const read = db.transaction(STORE, 'readonly');
  const req = read.objectStore(STORE).index('wid').getAll(wid);
  const items = (await done(read, () => req.result)) as Entry[];
  return items.sort((a, b) => (a.id ?? 0) - (b.id ?? 0));
}

async function remove(db: IDBDatabase, id: number): Promise<void> {
  const del = db.transaction(STORE, 'readwrite');
  del.objectStore(STORE).delete(id);
  await done(del, () => undefined);
}

async function drain(wid: string, send: (entry: Entry) => Promise<void>): Promise<number> {
  let sent = 0;
  const db = await open().catch(() => null);
  if (db) {
    try {
      for (const item of await stored(db, wid)) {
        await send(item);
        await remove(db, item.id as number);
        sent++;
      }
    } finally {
      db.close();
    }
  }
  for (let item = memory.find((e) => e.wid === wid); item; item = memory.find((e) => e.wid === wid)) {
    await send(item);
    memory.splice(memory.indexOf(item), 1);
    sent++;
  }
  return sent;
}

export function replay(wid: string, send: (entry: Entry) => Promise<void>): Promise<number> {
  const locks = navigator.locks;
  return locks ? locks.request(`${DB}.${wid}`, () => drain(wid, send)) : drain(wid, send);
}

export async function drop(wid: string): Promise<void> {
  for (let i = memory.length - 1; i >= 0; i--) if (memory[i].wid === wid) memory.splice(i, 1);
  const db = await open().catch(() => null);
  if (!db) return;
  for (const item of await stored(db, wid)) await remove(db, item.id as number);
  db.close();
}
