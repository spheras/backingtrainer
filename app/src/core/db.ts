import { openDB, type DBSchema, type IDBPDatabase } from 'idb';
import type { MarkSheet, PieceInfo, PieceState, Profile, Session, TutorPrefs } from './types';
import { merge, rebuild, type Merge } from './history';
import { newState } from './practice';
import { profileNow } from './once';
import { allNow, HERS, sessionNow, sheetNow, stateNow } from './moved';
import { merge as together } from './marks';

export interface ImportedPiece {
  id: string;
  info: PieceInfo;
  score: Blob;
  backing?: Blob;
  solo?: Blob;
}
interface Schema extends DBSchema {
  kv: { key: string; value: unknown };
  profiles: { key: string; value: Profile };
  states: { key: string; value: PieceState; indexes: { profile: string } };
  sessions: { key: number; value: Session; indexes: { profile: string; at: number } };
  pieces: { key: string; value: ImportedPiece };
  marks: { key: string; value: MarkSheet; indexes: { profile: string; piece: string } };
}

let open: Promise<IDBPDatabase<Schema>> | null = null;
/** False when the browser does not let us write (private windows, sandboxed pages): everything works, but is forgotten on closing */
export let lasting = true;
export const db = () =>
  (open ??= real().catch((e) => {
    console.warn('No database:', e);
    lasting = false;
    return memory() as unknown as IDBPDatabase<Schema>;
  }));
const real = async () =>
  // The first name of the app: with another one, everybody would lose what they have
  openDB<Schema>('backingtrainer', 3, {
    /** One step for each version: whoever comes from an old one only takes the steps that are missing. Creating a store that exists throws, and all that was kept would seem lost. */
    async upgrade(d, old, _, tx) {
      if (old < 1) {
        d.createObjectStore('kv');
        d.createObjectStore('profiles', { keyPath: 'id' });
        d.createObjectStore('states', { keyPath: 'key' }).createIndex('profile', 'profile');
        const s = d.createObjectStore('sessions', { keyPath: 'id', autoIncrement: true });
        s.createIndex('profile', 'profile');
        s.createIndex('at', 'at');
        d.createObjectStore('pieces', { keyPath: 'id' });
      }
      if (old < 2) {
        const m = d.createObjectStore('marks', { keyPath: 'key' });
        m.createIndex('profile', 'profile');
        m.createIndex('piece', 'piece');
      }
      // The music of the flute went to the library of its teacher, and what hangs from it goes after it (core/moved.ts)
      if (old > 0 && old < 3) {
        const states = tx.objectStore('states'),
          sessions = tx.objectStore('sessions'),
          marks = tx.objectStore('marks'),
          kv = tx.objectStore('kv');
        for (const s of await states.getAll()) {
          const n = stateNow(s);
          if (n === s) continue;
          await states.delete(s.key);
          await states.put(n);
        }
        for (const s of await sessions.getAll()) if (sessionNow(s) !== s) await sessions.put(sessionNow(s));
        for (const m of await marks.getAll())
          if (sheetNow(m) !== m) {
            await marks.delete(m.key);
            await marks.put(sheetNow(m));
          }
        for (const k of await kv.getAllKeys())
          if (k === 'known' || k.startsWith('tutor/')) await kv.put(allNow(await kv.get(k)), k);
        // Whoever had removed that library, or turned it off, did not know that the teacher would live there
        await kv.delete('settled');
        const l = (await kv.get('libraries')) as { id: string; on: boolean }[] | undefined;
        if (l)
          await kv.put(
            l.map((x) => (x.id === HERS ? { ...x, on: true } : x)),
            'libraries',
          );
      }
    },
    blocking() {
      void open?.then((d) => d.close());
      open = null;
    },
  });

function memory() {
  const data: Record<string, Map<unknown, any>> = {},
    path: Record<string, string> = {
      profiles: 'id',
      states: 'key',
      sessions: 'id',
      pieces: 'id',
      marks: 'key',
    };
  let n = 0;
  const S = (s: string) => (data[s] ??= new Map());
  const api = {
    get: async (s: string, k: unknown) => S(s).get(k),
    getAll: async (s: string) => [...S(s).values()],
    delete: async (s: string, k: unknown) => {
      S(s).delete(k);
    },
    put: async (s: string, v: any, k?: unknown) => {
      S(s).set(k ?? v[path[s]], v);
    },
    add: async (s: string, v: any) => {
      const id = v.id ?? ++n;
      S(s).set(id, { ...v, id });
      return id;
    },
    getAllFromIndex: async (s: string, i: string, k: unknown) => [...S(s).values()].filter((v) => v[i] === k),
    transaction: () => ({
      done: Promise.resolve(),
      objectStore: (s: string) => ({
        get: (k: unknown) => api.get(s, k),
        getAll: () => api.getAll(s),
        put: (v: any, k?: unknown) => api.put(s, v, k),
        add: (v: any) => api.add(s, v),
        delete: (k: unknown) => api.delete(s, k),
        index: (i: string) => ({
          getAllKeys: async (k: unknown) => [...S(s)].filter(([, v]) => v[i] === k).map(([x]) => x),
        }),
      }),
    }),
  };
  return api;
}

/** Vue proxies cannot be stored: strip them */
export const plain = <T>(x: T): T => JSON.parse(JSON.stringify(x));
export const getKV = async <T>(k: string) => (await (await db()).get('kv', k)) as T | undefined;
export const setKV = async (k: string, v: unknown) => {
  await (await db()).put('kv', plain(v), k);
};

export interface Backup {
  app: 'backingtrainer';
  version: 1;
  made: number;
  profiles: Profile[];
  states: PieceState[];
  sessions: Session[];
  /** not in the copies made before they existed */ marks?: MarkSheet[];
  settings: unknown;
  /* Later than the first copies, which do not have them */
  /** by profile: what the player told the tutor, and the sessions that were deleted, so that an old copy does not bring them back */ tutor?: Record<
    string,
    TutorPrefs
  >;
  gone?: Record<string, string[]>;
}
/** What is kept in `kv` for each profile */
export const tutorKey = (profile: string) => `tutor/${profile}`,
  goneKey = (profile: string) => `gone/${profile}`;
const ofEach = async <T>(profiles: Profile[], key: (id: string) => string) =>
  Object.fromEntries(
    (await Promise.all(profiles.map(async (p) => [p.id, await getKV<T>(key(p.id))] as const))).filter(
      ([, x]) => x,
    ),
  ) as Record<string, T>;
export async function backup(): Promise<Backup> {
  const d = await db(),
    profiles = await d.getAll('profiles');
  return {
    app: 'backingtrainer',
    version: 1,
    made: Date.now(),
    profiles,
    states: await d.getAll('states'),
    sessions: await d.getAll('sessions'),
    marks: await d.getAll('marks'),
    settings: await d.get('kv', 'settings'),
    tutor: await ofEach<TutorPrefs>(profiles, tutorKey),
    gone: await ofEach<string[]>(profiles, goneKey),
  };
}

export function checkBackup(x: unknown): Backup {
  const b = x as Backup;
  if (
    !b ||
    b.app !== 'backingtrainer' ||
    b.version !== 1 ||
    ![b.profiles, b.states, b.sessions, b.marks ?? []].every(Array.isArray)
  )
    throw new Error('That file is not a Tutti Academy copy');
  if (
    !b.profiles.every((p) => typeof p.id === 'string' && typeof p.name === 'string') ||
    !b.states.every((s) => typeof s.key === 'string') ||
    !b.sessions.every((s) => typeof s.at === 'number' && typeof s.seconds === 'number') ||
    !(b.marks ?? []).every((m) => typeof m.key === 'string' && [m.marks, m.basis].every(Array.isArray))
  )
    throw new Error('The copy is damaged');
  // It may be older than the last move of the pieces
  return {
    ...b,
    states: b.states.map(stateNow),
    sessions: b.sessions.map(sessionNow),
    marks: b.marks?.map(sheetNow),
    tutor: b.tutor && allNow(b.tutor),
  };
}

/** What a copy would change here. The same practice session is never counted twice. */
export async function compare(b: Backup): Promise<Merge> {
  const ids = b.profiles.map((p) => p.id),
    here = (await Promise.all(ids.map((id) => getKV<string[]>(goneKey(id))))).flatMap((x) => x ?? []);
  return merge(await (await db()).getAll('sessions'), b.sessions, here, Object.values(b.gone ?? {}).flat());
}
/** Adds a copy to what is already here, and makes again the sums of the pieces whose sessions change */
export async function restore(b: Backup) {
  const m = await compare(b),
    d = await db(),
    tx = d.transaction(['profiles', 'states', 'sessions', 'marks', 'kv'], 'readwrite'),
    sessions = tx.objectStore('sessions'),
    states = tx.objectStore('states'),
    kv = tx.objectStore('kv'),
    before = await sessions.getAll();
  for (const p of b.profiles) {
    await tx.objectStore('profiles').put(profileNow(p));
    if (b.tutor?.[p.id] && !(await kv.get(tutorKey(p.id)))) await kv.put(b.tutor[p.id], tutorKey(p.id));
    if (b.gone?.[p.id]) {
      const gone = ((await kv.get(goneKey(p.id))) as string[] | undefined) ?? [];
      await kv.put([...new Set([...gone, ...b.gone[p.id]])], goneKey(p.id));
    }
  }
  for (const s of b.states) {
    const old = await states.get(s.key);
    if (!old || old.last <= s.last) await states.put(s);
  }
  for (const s of m.drop) await sessions.delete(s.id!);
  for (const s of m.change) await sessions.put(s);
  for (const s of m.add) await sessions.add(s);
  const after = await sessions.getAll(),
    touched = new Map([...m.add, ...m.change, ...m.drop].map((s) => [`${s.profile}/${s.piece}`, s]));
  for (const c of m.change) {
    const o = before.find((s) => s.id === c.id)!;
    touched.set(`${o.profile}/${o.piece}`, o);
  }
  for (const [key, s] of touched)
    if (s.piece) {
      const st = (await states.get(key)) ?? newState(s.profile, s.piece),
        /** The state of the copy already counts its own sessions, and ours those of here */ counted =
          b.states.some((x) => x.key === key && x.last === st.last && x.plays === st.plays)
            ? b.sessions
            : before;
      await states.put(rebuild(st, counted, after));
    }
  for (const m of b.marks ?? []) {
    const old = await tx.objectStore('marks').get(m.key);
    await tx.objectStore('marks').put(old ? together(old, m) : m);
  }
  await tx.done;
  return m;
}
