import type { Position } from './teachers';

/** What comes out of the instrument with these fingers, and what is nearest when nothing does. Pure; the page is ui/Explorer.vue. */
export interface Held {
  press: string[];
  half: string[];
}
export const as = (p: Position): Held => ({ press: p.press, half: p.half ?? [] });
const /** 0, open; 1, pressed; ½, half covered */ at = (h: Held, id: string) =>
    h.press.includes(id) ? 1 : h.half.includes(id) ? 0.5 : 0;
/** One key, one note: a keyboard. There, a key takes the place of the one before. */
export const single = (l: Position[]) =>
  l.length > 0 && l.every((p) => p.press.length === 1 && !p.half?.length);
/** What may be half covered, in some note */
export const halves = (l: Position[]) => new Set(l.flatMap((p) => p.half ?? []));
export function apart(a: Held, b: Held): { id: string; from: number; to: number }[] {
  const ids = new Set([...a.press, ...a.half, ...b.press, ...b.half]);
  return [...ids].flatMap((id) => (at(a, id) === at(b, id) ? [] : { id, from: at(a, id), to: at(b, id) }));
}
/** The notes of these fingers, from low to high */
export const sounds = (l: Position[], h: Held): { midi: number; of: Position }[] =>
  l
    .filter((p) => !apart(h, as(p)).length)
    .flatMap((of) => of.notes.map((midi) => ({ midi, of })))
    .sort((a, b) => a.midi - b.midi);
/** The position that needs the fewest changes; `prefer`, the note that was being looked for */
export function nearest(l: Position[], h: Held, prefer?: number) {
  let best: { of: Position; changes: ReturnType<typeof apart>; score: number } | null = null;
  for (const of of l) {
    const changes = apart(h, as(of)),
      score = changes.length - (prefer !== undefined && of.notes.includes(prefer) ? 0.5 : 0);
    if (changes.length && (!best || score < best.score)) best = { of, changes, score };
  }
  return best;
}
/** The next thing that a finger does there: press, half, away */
export function touch(h: Held, id: string, l: Position[]): Held {
  if (single(l)) return { press: at(h, id) ? [] : [id], half: [] };
  const now = at(h, id),
    press = h.press.filter((x) => x !== id),
    half = h.half.filter((x) => x !== id);
  if (!now) return { press: [...press, id], half };
  return now === 1 && halves(l).has(id) ? { press, half: [...half, id] } : { press, half };
}
/** The rows in which a wide board is cut for a narrow place: only where nothing is broken in two, and all of them about as wide */
export function cuts(
  parts: { at: number[]; look: string }[],
  wide: number,
  rows: number,
  from = 0,
): number[] {
  const l = parts.filter((p) => p.look !== 'body'),
    free = [...new Set(l.flatMap((p) => [p.at[0], p.at[0] + p.at[2]]))].filter(
      (x) => !l.some((p) => p.at[0] < x - 0.5 && p.at[0] + p.at[2] > x + 0.5),
    ),
    edges = [from, ...free.filter((x) => x > from + 20 && x < wide - 20).sort((a, b) => a - b), wide];
  // The widest row, as narrow as it can be: best[i] is how to get to the edge i
  let best = edges.map((x) => ({ widest: x - from, at: [from] }));
  for (let k = 1; k < rows; k++)
    best = edges.map((x, i) =>
      edges.slice(1, i).reduce((r, y, j) => {
        const widest = Math.max(best[j + 1].widest, x - y);
        return widest < r.widest - 0.5 ? { widest, at: [...best[j + 1].at, y] } : r;
      }, best[i]),
    );
  return [...best[best.length - 1].at, wide];
}
