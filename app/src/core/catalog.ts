import type { PieceCard } from './types';
import { LEVELS } from './practice';
import { style, STYLES } from './eras';
import { kindOf, length, letter, pace, pulses, type FacetId } from './filter';
import { called, person } from './people';
export { byline } from './people';

/** Ways of going through the whole catalogue: each one sorts it and splits it under headings */
export const SORTS = {
  level: 'Nivel',
  author: 'Autor',
  style: 'Estilo',
  title: 'Título',
  time: 'Duración',
  pace: 'Velocidad',
  key: 'Tonalidad',
  kind: 'Colección',
  recent: 'Lo último que toqué',
} as const;
export type Sort = keyof typeof SORTS;
/** What can be kept or left out, from what the order in use looks at */
export const BAR: Record<Sort, FacetId> = {
  level: 'level',
  author: 'author',
  style: 'style',
  title: 'letter',
  time: 'time',
  pace: 'pace',
  key: 'key',
  kind: 'kind',
  recent: 'mark',
};
export interface Group {
  name: string;
  level?: number;
  list: PieceCard[];
}

const words = new Intl.Collator('es', { numeric: true, sensitivity: 'base', ignorePunctuation: true })
  .compare;

/** «Popular vasca» already says that nobody signs it */
export const folk = (c: PieceCard) =>
  /^tradicional/i.test(c.composer) && /popular|tradicional|traditional/i.test(c.subtitle);

const NOTES = ['Do', 'Re', 'Mi', 'Fa', 'Sol', 'La', 'Si'];
const pitch = (k: string) => {
  const m = /^(Do|Re|Mi|Fa|Sol|La|Si)([♭♯]?) ?(menor)?/.exec(k);
  return m ? NOTES.indexOf(m[1]) * 10 + (m[2] === '♭' ? -2 : m[2] ? 2 : 0) + (m[3] ? 1 : 0) : 999;
};
const ago = (last: number, now: number) => {
  const d = (now - last) / 864e5;
  return !last
    ? 'Sin tocar todavía'
    : d < 7
      ? 'Últimos 7 días'
      : d < 31
        ? 'Último mes'
        : 'Hace más de un mes';
};

export function arrange(
  pieces: PieceCard[],
  sort: Sort,
  reverse = false,
  last: (id: string) => number = () => 0,
  now = Date.now(),
): Group[] {
  const kinds = [...new Set(pieces.map(kindOf))];
  const names = sort === 'author' ? called(pieces) : {},
    author = (p: PieceCard) => names[person(p.composer)];
  const era = (p: PieceCard) => (STYLES.indexOf(style(p) as never) + 99) % 99; // those without one, at the end
  const by: Record<Sort, [(a: PieceCard, b: PieceCard) => number, (p: PieceCard) => string]> = {
    level: [(a, b) => a.level - b.level, (p) => LEVELS[p.level] || 'Sin nivel'],
    author: [(a, b) => words(author(a), author(b)), author],
    style: [(a, b) => era(a) - era(b), (p) => style(p) || 'Otros'],
    title: [(a, b) => words(a.title, b.title), (p) => letter(p.title)],
    time: [(a, b) => a.duration - b.duration, (p) => length(p.duration)],
    pace: [(a, b) => pulses(a) - pulses(b), (p) => pace(pulses(p))],
    key: [(a, b) => pitch(a.keyName) - pitch(b.keyName), (p) => p.keyName || 'Sin tonalidad'],
    kind: [(a, b) => kinds.indexOf(kindOf(a)) - kinds.indexOf(kindOf(b)), kindOf],
    recent: [(a, b) => last(b.id) - last(a.id), (p) => ago(last(p.id), now)],
  };
  const [order, head] = by[sort],
    s = reverse ? -1 : 1,
    out: Group[] = [];
  for (const p of [...pieces].sort((a, b) => s * order(a, b) || words(a.title, b.title))) {
    const name = head(p),
      g = out.at(-1);
    if (g?.name === name) g.list.push(p);
    else out.push({ name, list: [p], ...(sort === 'level' ? { level: p.level } : {}) });
  }
  return out;
}
