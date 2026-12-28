import { HOMES, OURS, ours } from './homes';
import { computed, ref, shallowRef } from 'vue';
import { db, getKV, setKV } from './db';
import { pull, Trouble, type Why } from './door';
import {
  addressOf,
  LIMITS,
  link,
  manifestOf,
  Newer,
  Refused,
  shelfOf,
  textsOf,
  type Manifest,
  type Shelf,
} from './guard';
import { t } from './i18n';

/** A library that somebody else makes and the user has added. Ours is not in this list: it is always there. */
export interface Library extends Manifest {
  /** the folder where library.json is */ url: string;
  on: boolean;
  /** its songs for children may be seen in the children’s mode */ children: boolean;
  /** all of it was asked for: nothing is thrown away to make room */ keep?: boolean;
  added: number;
  /** last time it answered well */ checked: number;
  trouble?: { why: Why; to?: string };
}
export const libraries = ref<Library[]>([]);
/** What each of them brings. Kept in the database, so that they are there without a connection. */
export const shelves = shallowRef<Record<string, Shelf>>({});
const byId = computed(() => new Map(libraries.value.map((l) => [l.id, l])));
export const libraryOf = (id: string | undefined) => (id ? byId.value.get(id) : undefined);
/** Where its files are kept: each library has its own drawer, and nobody tidies that of another */
export const drawer = (id: string) => `bt-library-${id}`;
export const host = (l: { url: string }) => {
  const u = new URL(l.url);
  return u.host + (u.pathname === '/' ? '' : u.pathname.replace(/\/$/, ''));
};
const DAY = 864e5,
  /** The languages that the app speaks: the texts in others are not even asked for */ SPOKEN = ['es', 'en'];

const save = () => setKV('libraries', libraries.value);
async function put(id: string, shelf: Shelf) {
  shelves.value = { ...shelves.value, [id]: shelf };
  await setKV(`library/${id}`, shelf);
}
function change(id: string, x: Partial<Library>) {
  libraries.value = libraries.value.map((l) => (l.id === id ? { ...l, ...x } : l));
  return save();
}

export async function openLibraries() {
  const l = (await getKV<Library[]>('libraries')) ?? [],
    all: Record<string, Shelf> = {};
  for (const x of l) {
    const s = await getKV<Shelf>(`library/${x.id}`);
    if (s) all[x.id] = s;
  }
  shelves.value = all;
  libraries.value = l;
}

/** The names under which their pieces are shown: never one that could be taken for a collection of ours or for another library */
export function names(list: Library[], taken: Iterable<string>): Record<string, string> {
  const used = new Set([...taken].map((x) => x.toLowerCase())),
    out: Record<string, string> = {};
  for (const l of list) {
    const k = l.name.toLowerCase();
    out[l.id] =
      used.has(k) || (/backing\s*trainer|tutti\s*academy/i.test(l.name) && !ours(l))
        ? `${l.name} (${host(l)})`
        : l.name;
    used.add(out[l.id].toLowerCase());
  }
  return out;
}

/** What a library says of itself, and its lists, read and checked */
export interface Found {
  manifest: Manifest;
  url: string;
  shelf: Shelf;
  /** pieces left out because they are wrong */ dropped: number;
  /** the library that already has this id */ already?: Library;
}
const wrap = async <T>(f: () => Promise<T>): Promise<T> => {
  try {
    return await f();
  } catch (e) {
    if (e instanceof Newer) throw new Trouble('newer');
    if (e instanceof Refused) throw new Trouble('broken', e.message);
    throw e;
  }
};
const headOf = async (url: string) => manifestOf(await pull(url + 'library.json', LIMITS.head));
async function listsOf(url: string, m: Manifest) {
  const r = shelfOf(await pull(url + 'index.json', LIMITS.index), m.id);
  for (const x of m.languages.slice(1))
    if (SPOKEN.includes(x)) r.shelf.texts[x] = textsOf(await pull(`${url}${x}.json`, LIMITS.texts), m.id);
  return r;
}
/** Reads a library without adding it */
export const look = (typed: string): Promise<Found> =>
  wrap(async () => {
    const url = addressOf(typed);
    if (!url) throw new Error('That is not an address. It looks like name/library, or https://…');
    const manifest = await headOf(url);
    if (manifest.id === 'tutti') throw new Error('That is the library of the app: it is already here.');
    const already = libraryOf(manifest.id);
    if (already?.url === url) throw new Error('That library is already here.');
    return { manifest, url, already, ...(await listsOf(url, manifest)) };
  });

/** Adds it, or takes the new address of one that was already here: the id is the same, and so are its progress and its downloads */
export async function add(f: Found) {
  const now = Date.now(),
    l: Library = {
      children: ours({ id: f.manifest.id, url: f.url }),
      added: now,
      ...f.already,
      ...f.manifest,
      url: f.url,
      on: true,
      checked: now,
      trouble: undefined,
    };
  await put(l.id, f.shelf);
  libraries.value = f.already ? libraries.value.map((x) => (x.id === l.id ? l : x)) : [...libraries.value, l];
  await save();
}
/** Brings the libraries of our teachers the first time that there is a connection. Once is enough: whoever removes one does not find it again.
 *  `ready` is waited for before anything changes on the screen. -> whether any has come. It fails if some could not. */
export async function settle(
  ready: () => Promise<void> = async () => {},
  /** it is asked for */ again = false,
): Promise<boolean> {
  const kept = await getKV<string[] | true>('settled'),
    had = new Set(kept === true ? [OURS.id] : kept),
    here = (id: string) => libraries.value.some((l) => l.id === id);
  let came = false,
    trouble: unknown;
  for (const h of HOMES) {
    if (had.has(h.id) && !again) continue;
    try {
      if (!here(h.id)) {
        const f = await look(h.url);
        await ready();
        if (!here(h.id)) {
          await add(f);
          came = true;
        }
      }
      await setKV('settled', [...had.add(h.id)]);
    } catch (e) {
      trouble = e;
    }
  }
  if (trouble && !came) throw trouble;
  return came;
}
/** Its files go; the progress stays, in case it comes back */
export async function drop(id: string) {
  const others = () => libraries.value.filter((l) => l.id !== id);
  // Written before it is seen: whoever closes the app on seeing it gone does not find it again
  try {
    await setKV('libraries', others());
  } finally {
    libraries.value = others();
    const { [id]: _, ...rest } = shelves.value;
    shelves.value = rest;
  }
  await (await db()).delete('kv', `library/${id}`);
  try {
    await caches.delete(drawer(id));
  } catch {
    /* there was none */
  }
}
export const turn = (id: string, on: boolean) => change(id, { on });
export const forChildren = (id: string, children: boolean) => change(id, { children });
export const keepAll = (id: string) => change(id, { keep: true });

/** Asks for what is new in one of them. `ready` is waited for before anything changes on the screen. -> whether something did */
export async function refresh(id: string, ready: () => Promise<void> = async () => {}): Promise<boolean> {
  const l = libraryOf(id);
  if (!l) return false;
  try {
    return await wrap(async () => {
      const m = await headOf(l.url);
      if (m.id !== id) throw new Trouble('other');
      const fresh = m.revision !== l.revision || !shelves.value[id],
        lists = fresh ? await listsOf(l.url, m) : null;
      await ready();
      if (!libraryOf(id)) return false; // it was removed in the meantime
      if (lists) await put(id, lists.shelf);
      const to = m.moved && addressOf(m.moved);
      await change(id, {
        ...m,
        checked: Date.now(),
        trouble: to && link(to) && to !== l.url ? { why: 'moved', to } : undefined,
      });
      return fresh;
    });
  } catch (e) {
    const why = e instanceof Trouble ? e.why : 'broken';
    // Without a connection it is nobody’s fault, and what was here stays as it was in any case
    if (why !== 'offline') await change(id, { trouble: { why } });
    return false;
  }
}
/** Those that are on: the ones of our teachers after `soon`, so that what is published is seen on opening the app, and those of other people once a
 *  day. In the children’s mode, only those that are allowed there: the others are not even asked. */
export const due = (
  kids: boolean,
  now = Date.now(),
  lacks: (l: Library) => boolean = () => false,
  soon = 6e5,
) =>
  libraries.value.filter(
    (l) =>
      l.on &&
      (!kids || l.children) &&
      (now - l.checked >= (ours(l) ? soon : DAY) || !shelves.value[l.id] || lacks(l)),
  );

/** “CC-BY-SA-4.0” -> “CC BY-SA 4.0” */
export const licenceName = (s: string) =>
  s === 'LicenseRef-Public-Domain'
    ? t('Public domain')
    : s === 'LicenseRef-With-Permission'
      ? t('With the permission of its author')
      : s === 'CC0-1.0'
        ? 'CC0'
        : s
            .replace(/^LicenseRef-/, '')
            .replace(/-(only|or-later)$/, '')
            .replace(/^CC-(.+)-([\d.]+)$/, 'CC $1 $2');
/** Where to write to whoever answers for it */
export const writeTo = (l: Pick<Manifest, 'contact'>) =>
  link(l.contact)?.href ?? (l.contact.includes('@') ? `mailto:${l.contact}` : null);
