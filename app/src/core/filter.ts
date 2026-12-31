import type { PieceCard, PieceState } from './types';
import { LEVELS } from './practice';
import { style, STYLES } from './eras';
import { called, person } from './people';

/** Ways of narrowing the catalogue. A piece may hold several values of a facet (one for each of its movements); choosing two values of one facet widens it, choosing in two facets narrows. */
export type FacetId =
  | 'level'
  | 'mark'
  | 'band'
  | 'form'
  | 'time'
  | 'pace'
  | 'style'
  | 'signs'
  | 'kind'
  | 'author'
  | 'key'
  | 'letter';
export type Choice = Record<FacetId, string[]>;
export interface Option {
  value: string;
  label: string;
  n: number;
  on: boolean;
}
/** `labels` also gives the order; without them, those with most pieces go first. `quiet`: only on view while the catalogue is in that order. */
interface Facet {
  name: string;
  of: (p: PieceCard, s: PieceState | undefined) => string[];
  labels?: Record<string, string>;
  names?: (pieces: PieceCard[]) => Record<string, string>;
  quiet?: boolean;
  sorted?: boolean;
}

export const kindOf = (p: PieceCard) => (p.imported ? 'My own' : (p.from ?? p.collection));
export const length = (seconds: number) =>
  seconds < 120 ? 'Up to 2 minutes' : seconds < 240 ? '2 to 4 minutes' : 'Over 4 minutes';
/** Pulses a minute, as a metronome would say; a slow 3/8 that is counted in quavers goes by the bar */
export const pulses = (p: PieceCard) => Math.round(p.bpm / ((p.beat ?? 1) < 1 ? 1.5 : (p.beat ?? 1)));
export const pace = (n: number) =>
  n < 72
    ? 'Slow, up to 71'
    : n < 100
      ? 'Relaxed, 72 to 99'
      : n < 132
        ? 'Lively, 100 to 131'
        : 'Fast, from 132';
/** The heading of a title in the alphabet */
export const letter = (title: string) => {
  const c =
    title
      .normalize('NFD')
      .replace(/[^\p{L}\p{N}]/gu, '')[0]
      ?.toUpperCase() ?? '';
  return /\p{L}/u.test(c) ? c : '0–9';
};
const FIFTHS: Record<string, number> = { F: -1, C: 0, G: 1, D: 2, A: 3, E: 4, B: 5 };
/** Sharps (or flats, negative) in the signature of “B♭ major”; null if there is no telling */
export function signature(key: string): number | null {
  const m = /^([A-G])([♭♯]?) (major|minor)$/.exec(key);
  return m ? FIFTHS[m[1]] + (m[2] === '♯' ? 7 : m[2] ? -7 : 0) - (m[3] === 'minor' ? 3 : 0) : null;
}
/** The notes that a signature alters, in their order */
export const altered = (fifths: number): string[] =>
  fifths > 0
    ? [...'FCGDAEB'].slice(0, fifths).map((x) => x + '♯')
    : [...'BEADGCF'].slice(0, -fifths).map((x) => x + '♭');
/** The key that an instrument reads when it is written `semitones` higher than it sounds */
export function written(key: string, semitones: number): string {
  const n = signature(key);
  if (n === null || semitones % 12 === 0) return key;
  const minor = key.endsWith('minor');
  let k = n + ((semitones * 7) % 12); // a tone up is two fifths; a major sixth, three
  if (k > 7) k -= 12;
  const i = k + (minor ? 3 : 0) + 1; // from F upwards by fifths
  const letter = 'FCGDAEB'[((i % 7) + 7) % 7];
  return `${letter}${i < 0 ? '♭' : i > 6 ? '♯' : ''} ${minor ? 'minor' : 'major'}`;
}

/** Several tunes at once. Any of these is in the first one as well */
export const FORMS: Record<string, string> = {
  counterpoint: 'All the counterpoint',
  'two voices': 'In two voices',
  canon: 'Canons',
  fugue: 'Fugues',
};
/** Those of a piece, or of all the movements of a work */
export const voices = (p: PieceCard): string[] => {
  const l = (p.moves ?? [p]).flatMap((m) => m.forms ?? []);
  return l.length ? [...new Set(['counterpoint', ...l])] : [];
};

export const FACETS: Record<FacetId, Facet> = {
  level: {
    name: 'Level',
    of: (p) => [String(p.level)],
    labels: Object.fromEntries(LEVELS.map((l, i) => [i, l]).filter(([, l]) => l)),
  },
  mark: {
    name: 'Yours',
    of: (_, s) => [...(s?.fav ? ['fav'] : []), !s?.plays ? 'new' : s.completed ? 'done' : 'half'],
    labels: { fav: 'Favourites', new: 'Not played', half: 'Unfinished', done: 'Finished' },
  },
  band: {
    name: 'Accompaniment',
    of: (p) => [
      p.duo ? 'duo' : p.alone ? 'alone' : 'band',
      ...(p.orchestra ? ['orchestra'] : []),
      ...(p.rounds ? ['rounds'] : []),
    ],
    labels: {
      band: 'With a band',
      orchestra: 'With an orchestra',
      rounds: 'Round and round',
      duo: 'Duet',
      alone: 'No band',
    },
  },
  form: { name: 'Counterpoint', of: (p) => voices(p), labels: FORMS },
  time: {
    name: 'Length',
    of: (p) => [length(p.duration)],
    labels: Object.fromEntries([60, 180, 300].map((n) => [length(n), length(n)])),
  },
  pace: {
    name: 'Speed',
    of: (p) => [...new Set((p.moves ?? [p]).map((m) => pace(pulses(m))))],
    labels: Object.fromEntries([60, 80, 110, 140].map((n) => [pace(n), pace(n)])),
  },
  style: {
    name: 'Style',
    of: (p) => (style(p) ? [style(p)] : []),
    labels: Object.fromEntries(STYLES.map((s) => [s, s])),
  },
  signs: {
    name: 'Sharps or flats',
    of: (p) => {
      const n = signature(p.keyName);
      return n === null ? [] : [String(Math.min(4, Math.abs(n)))];
    },
    labels: { 0: 'None', 1: 'One', 2: 'Two', 3: 'Three', 4: 'Four or more' },
  },
  kind: { name: 'Collection', of: (p) => [kindOf(p)] },
  author: { name: 'Composer', of: (p) => [person(p.composer)], names: called },
  key: { name: 'Key', of: (p) => [p.keyName || 'No key'], quiet: true },
  letter: { name: 'Title', of: (p) => [letter(p.title)], quiet: true, sorted: true },
};
const IDS = Object.keys(FACETS) as FacetId[];
export const nothing = (): Choice => ({
  level: [],
  mark: [],
  band: [],
  form: [],
  time: [],
  pace: [],
  style: [],
  signs: [],
  kind: [],
  author: [],
  key: [],
  letter: [],
});
export const chosen = (c: Choice, pieces: PieceCard[] = []) =>
  IDS.flatMap((id) => {
    if (!c[id].length) return [];
    const l = FACETS[id].names?.(pieces) ?? FACETS[id].labels;
    return c[id].map((value) => ({ id, value, label: l?.[value] ?? value }));
  });

type States = Record<string, PieceState | undefined>;
const passes = (p: PieceCard, c: Choice, st: States, but?: FacetId) =>
  IDS.every((id) => id === but || !c[id].length || FACETS[id].of(p, st[p.id]).some((v) => c[id].includes(v)));
export const pick = (pieces: PieceCard[], c: Choice, st: States) => pieces.filter((p) => passes(p, c, st));

/** What each option would leave, given everything chosen in the other facets */
export function options(pieces: PieceCard[], c: Choice, st: States): Record<FacetId, Option[]> {
  return Object.fromEntries(
    IDS.map((id) => {
      const f = FACETS[id],
        labels = f.names?.(pieces) ?? f.labels,
        all = new Map<string, number>(),
        n = new Map<string, number>();
      for (const p of pieces) {
        const vs = f.of(p, st[p.id]),
          ok = passes(p, c, st, id);
        for (const v of vs) {
          all.set(v, (all.get(v) ?? 0) + 1);
          if (ok) n.set(v, (n.get(v) ?? 0) + 1);
        }
      }
      const own = [...new Set([...all.keys(), ...c[id]])],
        order = f.labels
          ? Object.keys(f.labels)
          : f.sorted
            ? own.sort()
            : id === 'kind'
              ? own
              : own.sort((a, b) => (all.get(b) ?? 0) - (all.get(a) ?? 0));
      return [
        id,
        [...new Set([...order, ...own])]
          .filter((v) => all.has(v) || c[id].includes(v))
          .map((value) => ({
            value,
            label: labels?.[value] ?? value,
            n: n.get(value) ?? 0,
            on: c[id].includes(value),
          })),
      ];
    }),
  ) as Record<FacetId, Option[]>;
}
