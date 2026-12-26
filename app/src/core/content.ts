import type { PieceCard, PieceInfo } from './types';
import { db } from './db';
import { pieceNow } from './once';
import type { Traits } from './skills';

const ROOT = new URL('./content/', document.baseURI).href;
const STORE = 'bt-content-v1';
const store = async () => {
  try {
    return 'caches' in self ? await caches.open(STORE) : null;
  } catch {
    return null;
  }
};

/** Pieces are kept after the first use, so they work without a connection. `rev` changes when a piece is recorded again, `words` when its page is written again. */
async function get(url: string, onBytes?: (f: number) => void): Promise<ArrayBuffer> {
  const c = await store(),
    hit = await c?.match(url);
  if (hit) {
    onBytes?.(1);
    return hit.arrayBuffer();
  }
  const r = await fetch(url);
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
export type Texts = Record<string, { title?: string; subtitle?: string; about?: string }>;
/** Titles and comments in Spanish. Without them the English ones stay. */
export const spanish = () => extra<Texts>('es.json');
/** What each score asks for (scripts/traits.ts). Without it, what the card says has to do. */
export const measures = () => extra<Record<string, Traits>>('traits.json');

/** The page of a piece has a mark of its own: a word put right there does not download the music again */
const file = (c: PieceCard, f: string) =>
  `${ROOT}${c.id}/${f}?v=${f === 'piece.json' ? (c.words ?? c.rev) : c.rev}`;
/** What makes up a piece, apart from its page. In a duet, a score for each voice. */
const parts = (c: PieceCard) => [
  'score.musicxml',
  ...(c.duo ? ['score2.musicxml'] : c.alone ? [] : ['backing.mp3']),
];
export async function pieceInfo(card: PieceCard): Promise<PieceInfo> {
  if (card.imported) return (await (await db()).get('pieces', card.id))!.info;
  const x = JSON.parse(new TextDecoder().decode(await get(file(card, 'piece.json'))));
  return { ...card, ...x, hasSolo: true };
}

/** Twenty seconds of it, to know what it is about */
export const sample = (c: PieceCard) => (c.imported ? null : file(c, 'sample.mp3'));

export interface PieceFiles {
  score: ArrayBuffer;
  /** null: a piece for one */ backing: ArrayBuffer | null;
  /** only in one's own pieces: the rest is played on the spot */ solo: ArrayBuffer | null;
}
export async function pieceFiles(
  card: PieceCard,
  progress: (f: number) => void = () => {},
  part = 1,
): Promise<PieceFiles> {
  if (card.imported) {
    const p = (await (await db()).get('pieces', card.id))!;
    return {
      score: await p.score.arrayBuffer(),
      backing: p.backing ? await p.backing.arrayBuffer() : null,
      solo: p.solo ? await p.solo.arrayBuffer() : null,
    };
  }
  if (card.duo) {
    const both = await Promise.all(parts(card).map((f) => get(file(card, f))));
    progress(1);
    return { score: both[part - 1], backing: null, solo: null };
  }
  const done = [0, 0],
    tell = (i: number, w: number) => (f: number) => {
      done[i] = f * w;
      progress(done[0] + done[1]);
    };
  const [score, backing] = await Promise.all([
    get(file(card, 'score.musicxml'), tell(0, card.alone ? 1 : 0.05)),
    card.alone ? null : get(file(card, 'backing.mp3'), tell(1, 0.95)),
  ]);
  return { score, backing, solo: null };
}

export async function stored(cards: PieceCard[]): Promise<Set<string>> {
  const c = await store(),
    out = new Set(cards.filter((x) => x.imported).map((x) => x.id));
  if (!c) return out;
  const keys = new Set((await c.keys()).map((r) => r.url));
  for (const x of cards)
    if (!x.imported && ['piece.json', ...parts(x)].every((f) => keys.has(file(x, f)))) out.add(x.id);
  return out;
}
export const canStore = () => 'caches' in self;
export async function download(card: PieceCard, progress?: (f: number) => void) {
  await get(file(card, 'piece.json'));
  await pieceFiles(card, progress);
}

/** Forgets the old renderings of pieces that have changed */
export async function tidy(cards: PieceCard[]) {
  const c = await store();
  if (!c || !cards.length) return;
  const good = new Map(cards.map((x) => [x.id, [x.rev, x.words ?? x.rev]]));
  for (const r of await c.keys()) {
    const u = new URL(r.url),
      id = u.pathname.split('/').at(-2)!;
    const v = u.searchParams.get('v');
    if (v && !good.get(id)?.includes(v)) await c.delete(r);
  }
}
