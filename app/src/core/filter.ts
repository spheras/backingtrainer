import type { PieceCard, PieceState } from './types';
import { LEVELS } from './practice';
import { fits, INSTRUMENTS } from './instruments';
import { style, STYLES } from './eras';
import { called, person } from './people';

/** Ways of narrowing the catalogue. A piece may hold several values of a facet (it fits many instruments); choosing two values of one facet widens it, choosing in two facets narrows. */
export type FacetId =
  | 'level'
  | 'instrument'
  | 'mark'
  | 'band'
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

export const kindOf = (p: PieceCard) => (p.imported ? 'Las mías' : p.collection);
export const length = (seconds: number) =>
  seconds < 120 ? 'Hasta 2 minutos' : seconds < 240 ? 'De 2 a 4 minutos' : 'Más de 4 minutos';
/** Pulses a minute, as a metronome would say; a slow 3/8 that is counted in quavers goes by the bar */
export const pulses = (p: PieceCard) => Math.round(p.bpm / ((p.beat ?? 1) < 1 ? 1.5 : (p.beat ?? 1)));
export const pace = (n: number) =>
  n < 72
    ? 'Lenta, hasta 71'
    : n < 100
      ? 'Tranquila, de 72 a 99'
      : n < 132
        ? 'Animada, de 100 a 131'
        : 'Rápida, desde 132';
/** The heading of a title in the alphabet */
export const letter = (title: string) => {
  const c =
    title
      .normalize('NFD')
      .replace(/[^\p{L}\p{N}]/gu, '')[0]
      ?.toUpperCase() ?? '';
  return /\p{L}/u.test(c) ? c : '0–9';
};
const FIFTHS: Record<string, number> = { Fa: -1, Do: 0, Sol: 1, Re: 2, La: 3, Mi: 4, Si: 5 };
/** Sharps (or flats, negative) in the signature of «Si♭ mayor»; null if there is no telling */
export function signature(key: string): number | null {
  const m = /^(Do|Re|Mi|Fa|Sol|La|Si)([♭♯]?) (mayor|menor)$/.exec(key);
  return m ? FIFTHS[m[1]] + (m[2] === '♯' ? 7 : m[2] ? -7 : 0) - (m[3] === 'menor' ? 3 : 0) : null;
}

export const FACETS: Record<FacetId, Facet> = {
  level: {
    name: 'Nivel',
    of: (p) => [String(p.level)],
    labels: Object.fromEntries(LEVELS.map((l, i) => [i, l]).filter(([, l]) => l)),
  },
  instrument: {
    name: 'Instrumento',
    of: fits,
    labels: Object.fromEntries(INSTRUMENTS.map((i) => [i.name, i.name])),
  },
  mark: {
    name: 'Lo tuyo',
    of: (_, s) => [...(s?.fav ? ['fav'] : []), !s?.plays ? 'new' : s.completed ? 'done' : 'half'],
    labels: { fav: 'Favoritas', new: 'Sin tocar', half: 'A medias', done: 'Terminadas' },
  },
  band: {
    name: 'Acompañamiento',
    of: (p) => [p.duo ? 'duo' : p.alone ? 'alone' : 'band'],
    labels: { band: 'Con banda', duo: 'A dúo', alone: 'Sin banda' },
  },
  time: {
    name: 'Duración',
    of: (p) => [length(p.duration)],
    labels: Object.fromEntries([60, 180, 300].map((n) => [length(n), length(n)])),
  },
  pace: {
    name: 'Velocidad',
    of: (p) => [...new Set((p.moves ?? [p]).map((m) => pace(pulses(m))))],
    labels: Object.fromEntries([60, 80, 110, 140].map((n) => [pace(n), pace(n)])),
  },
  style: {
    name: 'Estilo',
    of: (p) => (style(p) ? [style(p)] : []),
    labels: Object.fromEntries(STYLES.map((s) => [s, s])),
  },
  signs: {
    name: 'Sostenidos o bemoles',
    of: (p) => {
      const n = signature(p.keyName);
      return n === null ? [] : [String(Math.min(4, Math.abs(n)))];
    },
    labels: { 0: 'Ninguno', 1: 'Uno', 2: 'Dos', 3: 'Tres', 4: 'Cuatro o más' },
  },
  kind: { name: 'Colección', of: (p) => [kindOf(p)] },
  author: { name: 'Autor', of: (p) => [person(p.composer)], names: called },
  key: { name: 'Tonalidad', of: (p) => [p.keyName || 'Sin tonalidad'], quiet: true },
  letter: { name: 'Título', of: (p) => [letter(p.title)], quiet: true, sorted: true },
};
const IDS = Object.keys(FACETS) as FacetId[];
export const nothing = (): Choice => ({
  level: [],
  instrument: [],
  mark: [],
  band: [],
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
