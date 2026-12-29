import type { PieceCard, PieceInfo } from './types';
import CARD from './schemas/card.json';
import INDEX from './schemas/index.json';
import LESSONS from './schemas/lessons.json';
import LIBRARY from './schemas/library.json';
import PIECE from './schemas/piece.json';
import SPEECH from './schemas/speech.json';
import TEACHER from './schemas/teacher.json';
import TEXTS from './schemas/texts.json';
import type { Page, Script } from './teachers';
import { WORDS } from './words';

/** Libraries are made by other people, so nothing they send is believed. What comes in is copied field by field, and only
 *  what the schemas name gets through (`python -m bt.library schemas` writes them: whoever makes a library is told the same). */

/** The versions of the format that this app can read */
export const KNOWN = 1;
/** Bytes: library.json, index.json, a list of texts, and each file of a piece */
export const LIMITS = {
  head: 64_000,
  index: 4_000_000,
  texts: 2_000_000,
  files: Object.fromEntries(
    Object.entries(CARD.properties.files.properties).map(([k, v]) => [k, v.maximum]),
  ) as Record<string, number>,
};
/** Bytes of each file of a teacher, and pixels of a drawing */
export const TUTOR = { json: 4_000_000, webp: 250_000, mp3: 1_000_000, glb: 1_048_576, wide: 1600 };
export const LONGEST = CARD.properties.duration.maximum;

export interface Manifest {
  id: string;
  name: string;
  about?: string;
  by: string;
  /** https address or e-mail */ contact: string;
  /** the first one is that of the lists; there is a file of texts for each of the others */ languages: string[];
  instruments?: string[];
  licence: string;
  updated?: string;
  /** changes when any of its lists does */ revision: string;
  pieces: number;
  /** its new address, if it has one */ moved?: string;
  /** who teaches with it (core/teachers.ts) */ teacher?: {
    name: string;
    revision: string;
    files: Record<string, number>;
  };
}
export type Texts = Record<string, { title?: string; subtitle?: string; about?: string }>;
/** What a library brings, with the ids as they are used in here */
export interface Shelf {
  cards: PieceCard[];
  works: Record<string, string>;
  texts: Record<string, Texts>;
  withdrawn: string[];
  /** works of other libraries that are also for its instrument: only their names, and each one stays where it is */ also?: string[];
}

export class Refused extends Error {}
/** It was made for a version of the app that is not this one */
export class Newer extends Error {}

interface Schema {
  type?: string;
  enum?: unknown[];
  minimum?: number;
  maximum?: number;
  maxLength?: number;
  minLength?: number;
  pattern?: string;
  items?: Schema | Schema[];
  minItems?: number;
  maxItems?: number;
  required?: string[];
  properties?: Record<string, Schema>;
  propertyNames?: Schema;
  additionalProperties?: Schema | boolean;
}
const patterns = new Map<string, RegExp>();
const fits = (p: string, s: string) => {
  let r = patterns.get(p);
  if (!r) patterns.set(p, (r = new RegExp(p, 'u')));
  return r.test(s);
};
/** Without what cannot be seen and could turn a line round or pile up over the next one */
export const clean = (s: string) =>
  s
    .replace(/\s+/g, ' ')
    .replace(/[\p{Cc}\p{Cf}\p{Co}\p{Cs}]/gu, '')
    .replace(/(\p{M}{3})\p{M}+/gu, '$1')
    .trim();

/** A clean copy of what the schema describes. Whatever it does not name is left behind; if something is wrong it says where. */
function take(s: Schema, x: unknown, at = ''): any {
  const no = (why: string): never => {
    throw new Refused(`${at.replace(/^\./, '') || 'it'}: ${why}`);
  };
  if (s.enum) return s.enum.includes(x) ? x : no('not one of the possible values');
  switch (s.type) {
    case 'boolean':
      return typeof x === 'boolean' ? x : no('not yes or no');
    case 'number':
    case 'integer':
      if (typeof x !== 'number' || !Number.isFinite(x) || (s.type === 'integer' && !Number.isInteger(x)))
        return no('not a number');
      return x >= s.minimum! && x <= s.maximum! ? x : no('out of range');
    case 'string': {
      if (typeof x !== 'string') return no('not a text');
      if (x.length > (s.maxLength ?? 1e4) && [...x].length > (s.maxLength ?? 1e4)) return no('too long');
      if (s.pattern) return fits(s.pattern, x) ? x : no('not written as it should be');
      const y = clean(x);
      return y.length >= (s.minLength ?? 0) ? y : no('empty');
    }
    case 'array': {
      if (!Array.isArray(x)) return no('not a list');
      const row = Array.isArray(s.items) ? s.items : null;
      if (x.length < (s.minItems ?? 0) || x.length > (row?.length ?? s.maxItems ?? 1e5))
        return no('wrong length');
      return x.map((v, i) => take(row ? row[i] : (s.items as Schema), v, `${at}[${i}]`));
    }
    default: {
      if (!x || typeof x !== 'object' || Array.isArray(x)) return no('not an object');
      const own = s.properties ?? {},
        rest = typeof s.additionalProperties === 'object' ? s.additionalProperties : null;
      for (const k of s.required ?? []) if (!Object.hasOwn(x, k)) throw new Refused(`${at}.${k}: missing`);
      return Object.fromEntries(
        Object.entries(x).flatMap(([k, v]) => {
          const r = Object.hasOwn(own, k) ? own[k] : rest;
          if (!r) return [];
          if (s.propertyNames) take(s.propertyNames, k, `${at}.${k}`);
          return [[k, take(r, v, `${at}.${k}`)]];
        }),
      );
    }
  }
}
const parse = (b: ArrayBuffer): unknown => {
  try {
    return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(b));
  } catch {
    throw new Refused('it is not JSON');
  }
};

/** A link that may be opened: https, with no name and password inside */
export function link(s: string | undefined): URL | null {
  try {
    const u = new URL(s ?? '');
    return u.protocol === 'https:' && !u.username && !u.password ? u : null;
  } catch {
    return null;
  }
}

export function manifestOf(b: ArrayBuffer): Manifest {
  const x = parse(b) as { format?: unknown; schema?: unknown };
  if (x?.format === 'tutti-library' && typeof x.schema === 'number' && x.schema > KNOWN) throw new Newer();
  const { format: _, schema: __, ...m } = take(LIBRARY as Schema, x);
  if (m.contact.startsWith('https:') && !link(m.contact)) throw new Refused('contact: not an address');
  return m;
}

const sense = (c: PieceCard) => {
  if (c.range[0] > c.range[1]) throw new Refused('range: upside down');
  if (c.alone && c.duo) throw new Refused('alone, duo: it cannot be both');
  const f = c.files;
  if (
    f &&
    ['piece.json', 'score.musicxml', ...(c.duo ? ['score2.musicxml'] : c.alone ? [] : ['backing.mp3'])].some(
      (k) => !f[k],
    )
  )
    throw new Refused('files: some are missing');
};
/** The list of a library. A piece that is wrong stays out and is counted: the others are not to blame. */
export function shelfOf(b: ArrayBuffer, id: string): { shelf: Shelf; dropped: number } {
  const x = parse(b) as { pieces?: unknown[] };
  if (!Array.isArray(x?.pieces) || x.pieces.length > INDEX.properties.pieces.maxItems)
    throw new Refused('pieces: not a list, or too long');
  const {
    works = {},
    withdrawn = [],
    also = [],
  } = take({ ...(INDEX as Schema), required: [] }, { ...x, pieces: [] });
  const cards = new Map<string, PieceCard>();
  for (const p of x.pieces)
    try {
      const c = take(CARD as Schema, p) as PieceCard;
      sense(c);
      if (cards.has(c.id)) continue;
      cards.set(c.id, {
        ...c,
        id: `${id}:${c.id}`,
        library: id,
        collection: c.collection ?? '',
        keyName: c.keyName ?? '',
        ambience: c.ambience ?? 'none',
        kids: c.kids ?? false,
      });
    } catch (e) {
      if (!(e instanceof Refused)) throw e;
    }
  return {
    shelf: { cards: [...cards.values()], works: within(works, id), texts: {}, withdrawn, also },
    dropped: x.pieces.length - cards.size,
  };
}
const within = <T>(x: Record<string, T>, id: string) =>
  Object.fromEntries(Object.entries(x).map(([k, v]) => [`${id}:${k}`, v]));
export const textsOf = (b: ArrayBuffer, id: string): Texts => within(take(TEXTS as Schema, parse(b)), id);

/** A teacher (docs/make-a-teacher.md). What the numbers have to agree on is looked at when the library is made; here, what would break something. */
export function teacherOf(b: ArrayBuffer): Script {
  const x = take(TEACHER as Schema, parse(b)) as Script,
    ids = x.course.map((u) => u.id);
  if (x.instrument.low >= x.instrument.high) throw new Refused('instrument: upside down');
  if (new Set(ids).size < ids.length) throw new Refused('course: a unit is twice');
  const exams = (x.exams ?? []).map((e) => e.id);
  if (new Set(exams).size < exams.length) throw new Refused('exams: one is twice');
  if ((x.path?.stages ?? []).reduce((a, n) => a + n, 0) !== (x.path?.steps ?? []).length)
    throw new Refused('path: its stages do not add up');
  for (const k of Object.keys(x.words ?? {})) if (!Object.hasOwn(WORDS, k)) delete x.words![k as 'one'];
  return x;
}
export const speechOf = (b: ArrayBuffer): Record<string, string> => take(SPEECH as Schema, parse(b));
/** The pages of some lessons of a teacher, and how they are said in other languages (`parted`, in tools/bt/library.py) */
export interface Pages {
  lessons: Record<string, Page[]>;
  speech?: Record<string, Record<string, string>>;
}
export const pagesOf = (b: ArrayBuffer): Pages => take(LESSONS as Schema, parse(b));
/** Width and height of a WebP, without opening it */
export function webpSize(data: ArrayBuffer): [number, number] {
  const b = new Uint8Array(data),
    says = (i: number, s: string) => [...s].every((c, k) => b[i + k] === c.charCodeAt(0)),
    n = (i: number, bytes: number) =>
      Array.from({ length: bytes }, (_, k) => b[i + k] * 2 ** (8 * k)).reduce((a, x) => a + x, 0);
  if (b.length > 30 && says(0, 'RIFF') && says(8, 'WEBP')) {
    if (says(12, 'VP8X')) return [1 + n(24, 3), 1 + n(27, 3)];
    if (says(12, 'VP8L')) return [1 + (n(21, 4) & 0x3fff), 1 + ((n(21, 4) >>> 14) & 0x3fff)];
    if (says(12, 'VP8 ')) return [n(26, 2) & 0x3fff, n(28, 2) & 0x3fff];
  }
  throw new Refused('not a WebP');
}

/** The page of a piece. Its card has already been through, so what they both say is what the card says. */
export function infoOf(b: ArrayBuffer, card: PieceCard): PieceInfo {
  const p = take(PIECE as Schema, parse(b)),
    { q, t } = p.map as { q: number[]; t: number[] },
    rises = (l: number[]) => l.every((v, i) => !i || v > l[i - 1]);
  if (q.length !== t.length || !rises(q) || !rises(t)) throw new Refused('map: it does not move forwards');
  for (const k of ['solo', 'second'])
    if (p[k]?.some((n: number[], i: number) => i && n[0] < p[k][i - 1][0]))
      throw new Refused(`${k}: the notes are not in order`);
  if (card.duo && !p.second?.length) throw new Refused('second: missing');
  return {
    swing: false,
    band: [],
    parts: [],
    fire: [],
    reasons: [],
    about: '',
    credits: '',
    ...p,
    ...card,
    beat: p.beat,
    hasSolo: true,
  };
}

/* An mp3 is short, and may be hours long once decoded; and a file may be called .mp3 and be something else.
   So its frames are counted before anything is decoded. */
const RATES: Record<number, number[]> = {
    3: [44100, 48000, 32000],
    2: [22050, 24000, 16000],
    0: [11025, 12000, 8000],
  },
  BITS = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],
  BITS2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160];
function frame(b: Uint8Array, i: number): [bytes: number, seconds: number] | null {
  if (i + 4 > b.length || b[i] !== 0xff || (b[i + 1] & 0xe6) !== 0xe2) return null;
  const v = (b[i + 1] >> 3) & 3,
    rate = (b[i + 2] >> 2) & 3,
    bits = b[i + 2] >> 4;
  if (v === 1 || rate === 3 || !bits || bits === 15) return null;
  const hz = RATES[v][rate],
    new_ = v === 3;
  return [
    Math.floor(((new_ ? 144 : 72) * (new_ ? BITS : BITS2)[bits] * 1000) / hz) + ((b[i + 2] >> 1) & 1),
    (new_ ? 1152 : 576) / hz,
  ];
}
/** How long an mp3 lasts; null if it is not one */
export function mp3Seconds(data: ArrayBuffer): number | null {
  const b = new Uint8Array(data);
  let i = 0;
  while (b[i] === 0x49 && b[i + 1] === 0x44 && b[i + 2] === 0x33 && b.length > i + 10)
    i +=
      10 + ((b[i + 6] & 127) << 21) + ((b[i + 7] & 127) << 14) + ((b[i + 8] & 127) << 7) + (b[i + 9] & 127);
  const first = i;
  let n = 0,
    t = 0;
  while (i < b.length) {
    const f = frame(b, i);
    if (f && (n || frame(b, i + f[0]))) {
      n += f[0];
      t += f[1];
      i += f[0];
    } else if (!n && ++i - first > 5000) break;
    else if (n) i++;
  }
  return n && n >= 0.9 * (b.length - first) ? t : null;
}

/** Whether a file of ours has come whole. What is cut in the middle may still open, and then the band would stop halfway. `seconds`: what its music lasts */
export function whole(f: string, data: ArrayBuffer, seconds: number): boolean {
  if (f === 'backing.mp3') return (mp3Seconds(data) ?? 0) > seconds - 1;
  if (f === 'sample.mp3') return mp3Seconds(data) !== null;
  const end = new TextDecoder().decode(data.slice(-60)).trimEnd();
  return f.endsWith('.json') ? end.endsWith('}') : /<\/score-(partwise|timewise)>$/.test(end);
}

const NEAR = /^(localhost|127(\.\d+){3}|\[::1\])$/;
/** “name/library”, a page of GitHub or the address itself -> the folder where library.json is. null if it cannot be one. */
export function addressOf(typed: string): string | null {
  const s = typed.trim();
  if (!s || s.length > 300) return null;
  const git = /^(?:https:\/\/)?(?:www\.)?(?:github\.com\/)?([\w-]+)\/([\w.-]+?)(?:\.git)?\/?$/i.exec(s);
  if (git && !/^localhost$/i.test(git[1])) return `https://${git[1].toLowerCase()}.github.io/${git[2]}/`;
  let u: URL;
  try {
    u = new URL(
      /^[a-z][a-z\d+.-]*:\/\//i.test(s) ? s : `${/^(localhost|127\.)/i.test(s) ? 'http' : 'https'}://${s}`,
    );
  } catch {
    return null;
  }
  // http only for whoever is trying their own library on this computer
  if (u.protocol !== 'https:' && !(u.protocol === 'http:' && NEAR.test(u.hostname))) return null;
  if (u.username || u.password) return null;
  return u.origin + u.pathname.replace(/(library\.json|index\.html)$/, '').replace(/\/*$/, '/');
}
