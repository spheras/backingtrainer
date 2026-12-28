import type { Sung } from '../audio/voice';
import type { PieceCard, PieceInfo } from './types';
import { db } from './db';
import { pull, Trouble } from './door';
import { infoOf, LIMITS, LONGEST, mp3Seconds, Refused, whole, type Texts } from './guard';
import { drawer, libraryOf } from './libraries';
import { drillInfo, drillScore } from './exercises';
import { lifted } from './instruments';
import { pieceNow } from './once';
import { phrased } from './phrasing';
import { settings } from './state';
import { phrases } from './teachers';
import type { Traits } from './skills';

const ROOT = new URL('./content/', document.baseURI).href;
const STORE = 'bt-content-v1';
const store = async (library?: string) => {
  try {
    return 'caches' in self ? await caches.open(library ? drawer(library) : STORE) : null;
  } catch {
    return null;
  }
};

const HALF = 'The music has not come whole. Try again; if it goes on, look at the connection.';
/** Pieces are kept after the first use, so they work without a connection. `rev` changes when a piece is recorded again, `words` when its page is written again. */
async function get(card: PieceCard, f: string, onBytes?: (f: number) => void): Promise<ArrayBuffer> {
  if (card.library) return theirs(card, f, onBytes);
  const url = file(card, f),
    c = await store(),
    hit = await c?.match(url).then((r) => r?.arrayBuffer());
  if (hit && whole(f, hit, card.duration)) {
    onBytes?.(1);
    return hit;
  }
  // What was kept in halves would be found broken for ever: it is thrown away, also from the cache of the browser
  if (hit) await c!.delete(url);
  const r = await fetch(url, hit && { cache: 'reload' });
  if (!r.ok) throw new Error(`It could not be downloaded (${r.status})`);
  const total = +(r.headers.get('content-length') ?? 0);
  let buf: ArrayBuffer;
  if (r.body && total && onBytes) {
    const rd = r.body.getReader(),
      parts: Uint8Array[] = [];
    let n = 0;
    for (;;) {
      const { done, value } = await rd.read();
      if (done) break;
      parts.push(value);
      n += value.length;
      onBytes(Math.min(1, n / total));
    }
    const all = new Uint8Array(n);
    let o = 0;
    for (const p of parts) {
      all.set(p, o);
      o += p.length;
    }
    buf = all.buffer;
  } else buf = await r.arrayBuffer();
  if (!whole(f, buf, card.duration)) throw new Error(HALF);
  if (c)
    try {
      await c.put(
        url,
        new Response(buf.slice(0), {
          headers: { 'content-type': r.headers.get('content-type') ?? 'application/octet-stream' },
        }),
      );
    } catch {
      /* no room: it will be downloaded again */
    }
  return buf;
}

/** What each library may keep on the device of what is played, unless all of it is asked for: it cannot push out the progress of anybody */
const ROOM = 300e6;
/** The same, from the library of somebody else: through the only door, of the size that was announced, and only if it is what it says */
async function theirs(card: PieceCard, f: string, onBytes?: (f: number) => void): Promise<ArrayBuffer> {
  const l = libraryOf(card.library),
    key = file(card, f),
    c = await store(card.library),
    hit = await c?.match(key).then((r) => r?.arrayBuffer());
  if (hit?.byteLength && hit.byteLength === (card.files?.[f] ?? hit.byteLength)) {
    onBytes?.(1);
    return hit;
  }
  if (!l) throw new Error('Its library is not here any more');
  const b = await pull(`${l.url}${local(card.id)}/${f}?${new URL(key).searchParams}`, LIMITS.files[f], {
    bytes: card.files?.[f],
    progress: onBytes,
    whole: 600_000,
  }).catch((e) => {
    throw e instanceof Trouble && e.why === 'missing' ? new Error('This piece is not there any more') : e;
  });
  if (f.endsWith('.mp3')) {
    const s = mp3Seconds(b);
    if (s === null || s > LONGEST) throw new Trouble('broken', `${f}: not an mp3, or too long`);
  } else if (f.endsWith('.musicxml') && new Uint8Array(b)[0] === 0x50)
    throw new Trouble('broken', `${f}: compressed`); // it could be of any size inside
  if (c)
    try {
      if (!l.keep) await makeRoom(c, b.byteLength);
      await c.put(key, new Response(b.slice(0), { headers: { 'content-length': String(b.byteLength) } }));
    } catch {
      /* no room: it will be downloaded again */
    }
  return b;
}
/** The first to come is the first to go */
async function makeRoom(c: Cache, bytes: number) {
  const all = await Promise.all(
    // How a teacher looks and sounds is not music: it stays (core/teachers.ts)
    (await c.keys())
      .filter((r) => !r.url.includes('/teacher/'))
      .map(async (r) => ({
        r,
        n: +((await c.match(r))?.headers.get('content-length') ?? 0),
      })),
  );
  let sum = all.reduce((a, x) => a + x.n, bytes);
  for (const x of all) {
    if (sum <= ROOM) break;
    await c.delete(x.r);
    sum -= x.n;
  }
}

let index: PieceCard[] = [];
/** What each work of several movements is about */
let abouts: Record<string, string> = {};
export const worksAbout = () => abouts;
export async function catalogue(): Promise<PieceCard[]> {
  if (!index.length) {
    const url = ROOT + 'index.json',
      c = await store();
    try {
      const r = await fetch(url, { cache: 'no-cache' });
      if (!r.ok) throw new Error(String(r.status));
      const t = await r.text(),
        x = JSON.parse(t);
      index = x.pieces;
      abouts = x.works ?? {};
      await c?.put(url, new Response(t)).catch(() => {});
    } catch (e) {
      const hit = await c?.match(url);
      if (!hit) throw e;
      const x = await hit.json();
      index = x.pieces;
      abouts = x.works ?? {};
    }
  }
  const own = (await (await db()).getAll('pieces')).map((p) => ({ ...pieceNow(p).info, imported: true }));
  return [...own, ...index];
}

/** One of the small files of the catalogue: the newest, or the last one seen. Without it the app works all the same. */
async function extra<T extends object>(name: string): Promise<T> {
  const url = ROOT + name,
    c = await store();
  try {
    const r = await fetch(url, { cache: 'no-cache' });
    if (!r.ok) throw new Error(String(r.status));
    const s = await r.text(),
      x = JSON.parse(s);
    await c?.put(url, new Response(s)).catch(() => {});
    return x;
  } catch {
    const hit = await c?.match(url);
    return hit ? hit.json() : ({} as T);
  }
}
/** Titles and comments in Spanish. Without them the English ones stay. */
export const spanish = () => extra<Texts>('es.json');
/** What each score asks for (scripts/traits.ts). Without it, what the card says has to do. */
export const measures = () => extra<Record<string, Traits>>('traits.json');

/** “k7m2q9xw4t3a:minuet” -> “minuet” */
const local = (id: string) => id.slice(id.indexOf(':') + 1);
/** Under what name a file is kept. For ours it is also where it is; those of a library keep theirs if it moves to another address.
 *  The page of a piece has a mark of its own: a word put right there does not download the music again. */
const file = (c: PieceCard, f: string) =>
  `${ROOT}${c.library ? `@${c.library}/` : ''}${local(c.id)}/${f}?v=${f === 'piece.json' ? (c.words ?? c.rev) : c.rev}`;
/** What makes up a piece, apart from its page. In a duet, a score for each voice. */
const parts = (c: PieceCard) => [
  'score.musicxml',
  ...(c.duo ? ['score2.musicxml'] : c.alone ? [] : ['backing.mp3']),
  ...(c.library && c.files?.['guide.mp3'] && !c.duo && !c.alone ? ['guide.mp3'] : []),
];
/** All that there is to know of a piece, in the octave of the instrument at hand */
export const pieceInfo = async (card: PieceCard, part?: 1 | 2): Promise<PieceInfo> =>
  lifted(await kept(card), part);
async function kept(card: PieceCard): Promise<PieceInfo> {
  if (card.made) return drillInfo(card.id)!;
  if (card.imported) return (await (await db()).get('pieces', card.id))!.info;
  const b = await get(card, 'piece.json');
  if (card.library)
    try {
      return infoOf(b, card);
    } catch (e) {
      throw e instanceof Refused ? new Trouble('broken', e.message) : e;
    }
  const x = JSON.parse(new TextDecoder().decode(b));
  return { ...card, ...x, hasSolo: true };
}

/** Twenty seconds of it, to know what it is about */
export const sample = (c: PieceCard) =>
  c.imported || c.made || (c.library && c.files && !c.files['sample.mp3']) ? null : file(c, 'sample.mp3');
/** The same, of a library: no element of the page goes by itself to the sites of others */
export const theirSample = (c: PieceCard) => get(c, 'sample.mp3');

export interface PieceFiles {
  score: ArrayBuffer;
  /** null: a piece for one */ backing: ArrayBuffer | null;
  /** only in one's own pieces and in those of some libraries: the rest is played on the spot */ solo: ArrayBuffer | null;
}
/** Only what is read, to print it or to tear it into pieces: the recordings are not brought */
export async function pieceScore(card: PieceCard, part = 1): Promise<ArrayBuffer> {
  if (card.made) return drillScore(card.id);
  if (card.imported) return (await (await db()).get('pieces', card.id))!.score.arrayBuffer();
  return get(card, card.duo && part === 2 ? 'score2.musicxml' : 'score.musicxml');
}
/** The notes of a part, each with the way of playing it that its score asks for. If the score cannot be had, as they were. */
export async function phrasedBy(card: PieceCard, notes: Sung[], part = 1): Promise<Sung[]> {
  if (!settings.phrasing || !phrases()) return notes;
  try {
    const l = phrased(new TextDecoder().decode(await pieceScore(card, part)), notes);
    return settings.vibrato || l === notes ? l : l.map(([q, d, m, v, how]) => [q, d, m, v, `${how}n`]);
  } catch {
    return notes;
  }
}
export async function pieceFiles(
  card: PieceCard,
  progress: (f: number) => void = () => {},
  part = 1,
): Promise<PieceFiles> {
  if (card.made) return { score: drillScore(card.id), backing: null, solo: null };
  if (card.imported) {
    const p = (await (await db()).get('pieces', card.id))!;
    return {
      score: await p.score.arrayBuffer(),
      backing: p.backing ? await p.backing.arrayBuffer() : null,
      solo: p.solo ? await p.solo.arrayBuffer() : null,
    };
  }
  if (card.duo) {
    const both = await Promise.all(parts(card).map((f) => get(card, f)));
    progress(1);
    return { score: both[part - 1], backing: null, solo: null };
  }
  const done = [0, 0, 0],
    tell = (i: number, w: number) => (f: number) => {
      done[i] = f * w;
      progress(done[0] + done[1] + done[2]);
    };
  const guide = parts(card).includes('guide.mp3');
  const [score, backing, solo] = await Promise.all([
    get(card, 'score.musicxml', tell(0, card.alone ? 1 : 0.05)),
    card.alone ? null : get(card, 'backing.mp3', tell(1, guide ? 0.5 : 0.95)),
    guide ? get(card, 'guide.mp3', tell(2, 0.45)) : null,
  ]);
  return { score, backing, solo };
}

export async function stored(cards: PieceCard[]): Promise<Set<string>> {
  const out = new Set(cards.filter((x) => x.imported).map((x) => x.id)),
    keys = new Set<string>();
  for (const library of new Set(cards.map((x) => x.library)))
    for (const r of (await (await store(library))?.keys()) ?? []) keys.add(r.url);
  for (const x of cards)
    if (!x.imported && ['piece.json', ...parts(x)].every((f) => keys.has(file(x, f)))) out.add(x.id);
  return out;
}
export const canStore = () => 'caches' in self;
export async function download(card: PieceCard, progress?: (f: number) => void) {
  await get(card, 'piece.json');
  await pieceFiles(card, progress);
}

/** Forgets the old renderings of pieces that have changed. Ours, or those of one library, with everything that it has now: what a library
 *  that is off or down has kept is nobody’s to throw away. A piece that a library no longer lists stays (it may be a mistake), unless it says that it is withdrawn. */
export async function tidy(cards: PieceCard[], library?: string, withdrawn: string[] = []) {
  if (!library && !cards.length) return;
  const c = await store(library);
  if (!c) return;
  const good = new Map(cards.map((x) => [local(x.id), [x.rev, x.words ?? x.rev]]));
  for (const r of await c.keys()) {
    const u = new URL(r.url),
      id = u.pathname.split('/').at(-2)!;
    if (library && id === 'teacher') continue;
    const v = u.searchParams.get('v');
    const marks = good.get(id);
    if (v && (marks ? !marks.includes(v) : !library || withdrawn.includes(id))) await c.delete(r);
  }
}
