import { uidOf } from './history';
import type { MarkSheet, PieceState, Session } from './types';

/** The pieces that were in the app and went with Aurelia to her library on 2026-12-27. Progress hangs from the id, so what was kept under the old
 *  one is brought to the new one: once in the database (core/db.ts), and each time in a copy made before. */
export const HERS = 'btmusicbooks',
  /** a..b: the movements or the numbers from one to the other */ GONE = `
  andersen-41-1..18 aus-liebe ave-maria bach-partita-1..4 bizet-arlesienne bizet-carmen
  boismortier-44-2-1..4 canon-cuerda chopin-mazurca-duo chopin-nocturno concierto-sol-1..3
  faure-sicilienne flauta-para-hugo fuga-fa-sostenido fuga-mi-menor fuga-sol-menor gaubert-madrigal
  gluck-orphee-1..2 haendel-do-1..5 koehler-andante koehler-cancion-alemana koehler-lamentoso
  koehler-moderato koehler-op30-2..3 lago-cisnes marcello-2-10-1..5 massenet-meditation minueto-duo
  mozart-andante mozart-non-piu-andrai nielsen-taagen pequenos-cisnes philidor-re-1..5 quantz-capricho
  silva-amor-perdido silva-primeiro-amor silva-serata silva-sonho sonata-la-1..4 telemann-fantasia-1-1..2
  telemann-fantasia-10-1..3 telemann-fantasia-11-1..3 telemann-fantasia-12-1..2 telemann-fantasia-2-1..3
  telemann-fantasia-3-1..2 telemann-fantasia-4-1..3 telemann-fantasia-5-1..3 telemann-fantasia-6-1..3
  telemann-fantasia-7-1..2 telemann-fantasia-8-1..3 telemann-fantasia-9-1..3 valentine-12-3-1..4
  valentine-12-5-1..4 vals-adios`;
const moved = new Set(
  GONE.trim()
    .split(/\s+/)
    .flatMap((x) => {
      const [, head, a, b] = /^(.+-)(\d+)\.\.(\d+)$/.exec(x) ?? [];
      return head ? Array.from({ length: +b - +a + 1 }, (_, i) => `${head}${+a + i}`) : [x];
    }),
);
export const hers = [...moved];
/** Where a piece is now */
export const now = (id: string) => (moved.has(id) ? `${HERS}:${id}` : id);

export const stateNow = (s: PieceState): PieceState => {
  const piece = now(s.piece);
  return piece === s.piece ? s : { ...s, piece, key: `${s.profile}/${piece}` };
};
/** With its name for ever, which was made with the old one */
export const sessionNow = (s: Session): Session => {
  const piece = now(s.piece);
  return piece === s.piece ? s : { ...s, piece, uid: uidOf(s) };
};
export const sheetNow = (m: MarkSheet): MarkSheet => {
  const piece = now(m.piece);
  return piece === m.piece
    ? m
    : { ...m, piece, key: m.key.replace(`${m.profile}/${m.piece}/`, `${m.profile}/${piece}/`) };
};
/** The same in anything that names pieces: what was said to the teacher, and what is remembered of the ones that were played */
export function allNow<T>(x: T): T {
  if (typeof x === 'string') return now(x) as T;
  if (Array.isArray(x)) return x.map(allNow) as T;
  if (!x || typeof x !== 'object') return x;
  return Object.fromEntries(Object.entries(x).map(([k, v]) => [now(k), allNow(v)])) as T;
}
