import type { Gone, Hook, Mark, MarkKind, MarkSheet } from './types';

/** The rules of what the player writes on the score. No screen here: that is in ui/jotter.ts. */

type Note = MarkSheet['basis'][number];
const near = (a: number, b: number) => Math.abs(a - b) < 2e-3;
export const live = (m: Mark | Gone): m is Mark => !('gone' in m);
export const keyOf = (profile: string, piece: string, part: 1 | 2, layer = 'own') =>
  `${profile}/${piece}/${part}/${layer}`;
export const blank = (
  profile: string,
  piece: string,
  part: 1 | 2,
  basis: Note[],
  layer = 'own',
): MarkSheet => ({
  key: keyOf(profile, piece, part, layer),
  profile,
  piece,
  part,
  layer,
  basis,
  marks: [],
  last: 0,
});

/** What can be chosen for a note that has several fingerings, as it sounds. To call them something else, change it here and in `es.ts`. */
const FINGERINGS = [
  { notes: [70, 82], names: ['thumb', '1 + 1', 'lever'] }, // B♭; the one above has a fingering of its own
  { notes: [66, 78, 90], names: ['ring finger', 'middle finger'] }, // F♯
];
export const fingerings = (midi: number): string[] =>
  FINGERINGS.find((f) => f.notes.includes(midi))?.names ?? [];

/** The notes of a score, as they sound whatever the instrument it is written for */
export function basisOf(
  p: { notes: [q: number, d: number, midi: number][]; events: { q: number; rest: boolean }[] },
  transpose: number,
): Note[] {
  const all: Note[] = [
    ...p.notes.map(([q, , midi]): Note => [+q.toFixed(3), midi - transpose]),
    ...p.events.filter((e) => e.rest).map((e): Note => [+e.q.toFixed(3), 0]),
  ].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  return all.filter((n, i) => !i || !near(n[0], all[i - 1][0]) || n[1] !== all[i - 1][1]);
}
export const same = (a: Note[], b: Note[]) =>
  a.length === b.length && a.every((n, i) => near(n[0], b[i][0]) && n[1] === b[i][1]);

/**
 * Which note of `b` is each one of `a`, or -1: the cheapest way of turning one into the other. When there are several,
 * the one that keeps more neighbours at the same distance: so a mark on a note that was split stays on its first half.
 */
export function align(a: Note[], b: Note[]): number[] {
  const out = a.map(() => -1),
    twin = (i: number, j: number) => a[i][1] === b[j][1],
    A = a.length - 1,
    B = b.length - 1;
  let from = 0,
    to = 0;
  // Most of it has not changed: only what is between the two ends has to be weighed, and a little more, which may belong to what was added
  while (from <= Math.min(A, B) && twin(from, from) && near(a[from][0], b[from][0])) from++;
  while (
    to <= Math.min(A, B) - from &&
    twin(A - to, B - to) &&
    near(a[A][0] - a[A - to][0], b[B][0] - b[B - to][0])
  )
    to++;
  from = Math.max(0, from - 8);
  to = Math.max(0, to - 8);
  for (let k = 0; k < from; k++) out[k] = k;
  for (let k = 0; k < to; k++) out[A - k] = B - k;
  const n = a.length - from - to,
    m = b.length - from - to,
    w = m + 1;
  if (n <= 0 || m <= 0) return out;
  const SWAP = 40,
    GAP = 25,
    FIRM = 1;
  // `on`: the last two are the same note; `no`: the last thing was to leave one out
  let on = new Float32Array(w).fill(Infinity),
    no = Float32Array.from({ length: w }, (_, j) => j * GAP);
  const how = new Uint8Array((n + 1) * w); // 1: `on` comes from `on`; 2: `no` comes from `on`; 4: `no` leaves out one of `a`
  for (let i = 1; i <= n; i++) {
    const on1 = new Float32Array(w).fill(Infinity),
      no1 = new Float32Array(w).fill(Infinity);
    no1[0] = i * GAP;
    how[i * w] = 4;
    for (let j = 1; j <= m; j++) {
      const x = from + i - 1,
        y = from + j - 1,
        step =
          i > 1 && j > 1 && near(a[x][0] - a[x - 1][0], b[y][0] - b[y - 1][0]) ? on[j - 1] - FIRM : on[j - 1],
        cost = twin(x, y) ? 0 : SWAP;
      let h = 0;
      if (step <= no[j - 1]) h |= 1;
      on1[j] = Math.min(step, no[j - 1]) + cost;
      const left = Math.min(on1[j - 1], no1[j - 1]) + GAP,
        up = Math.min(on[j], no[j]) + GAP;
      if (up < left) h |= 4 | (on[j] <= no[j] ? 2 : 0);
      else h |= on1[j - 1] <= no1[j - 1] ? 2 : 0;
      no1[j] = Math.min(left, up);
      how[i * w + j] = h;
    }
    on = on1;
    no = no1;
  }
  let i = n,
    j = m,
    paired = on[m] <= no[m];
  while (i > 0 && j > 0) {
    const h = how[i * w + j];
    if (paired) {
      out[from + --i] = from + --j;
      paired = !!(h & 1);
    } else {
      if (h & 4) i--;
      else j--;
      paired = !!(h & 2);
    }
  }
  return out;
}

/** The same marks on a score that was corrected. The ones that lost their note go to the nearest, and those that may no longer be true ask to be looked at. Nothing is thrown away. */
export function carry(s: MarkSheet, basis: Note[]): MarkSheet {
  if (same(s.basis, basis) || !basis.length) return s;
  const to = align(s.basis, basis);
  const move = (m: Mark | Gone): Mark | Gone => {
    if (!live(m)) return m;
    let i = s.basis.findIndex((n) => near(n[0], m.at.q) && n[1] === m.at.midi);
    if (i < 0)
      i = Math.max(
        0,
        s.basis.findIndex((n) => n[0] > m.at.q - 2e-3),
      );
    let k = to[i] ?? -1;
    const lost = k < 0;
    for (let d = 1; k < 0 && d <= to.length; d++) k = [to[i - d], to[i + d]].find((x) => x >= 0) ?? -1;
    if (k < 0) k = Math.min(i, basis.length - 1);
    const [q, midi] = basis[k],
      other = midi !== m.at.midi && (m.kind === 'finger' || m.kind === 'sign');
    return { ...m, at: { q, midi }, ...(lost || other ? { check: true } : {}) };
  };
  return { ...s, basis, marks: s.marks.map(move) };
}

/** Two copies of the same marks: of each one, the newest. What was rubbed out stays so, if that was the last word. */
export function merge(a: MarkSheet, b: MarkSheet): MarkSheet {
  const other = carry(b, a.basis),
    all = new Map(a.marks.map((m) => [m.id, m]));
  for (const m of other.marks) if (m.when > (all.get(m.id)?.when ?? -Infinity)) all.set(m.id, m);
  return { ...a, marks: [...all.values()], last: Math.max(a.last, b.last) };
}

/** Undo and redo. Each step is what some marks were like before and after; `null`: there was none. */
export type Step = { id: string; was: Mark | null; is: Mark | null }[];
export class Past {
  private back: Step[] = [];
  private on: Step[] = [];
  /** what would be undone and redone */ get can(): [boolean, boolean] {
    return [this.back.length > 0, this.on.length > 0];
  }
  add(s: Step) {
    this.back = [...this.back.slice(-99), s];
    this.on = [];
  }
  undo(): Step | null {
    const s = this.back.pop();
    if (!s) return null;
    this.on.push(s);
    return s.map((x) => ({ id: x.id, was: x.is, is: x.was }));
  }
  redo(): Step | null {
    const s = this.on.pop();
    if (s) this.back.push(s);
    return s ?? null;
  }
}
/** Writes a step on the sheet, with the time of now: undoing is also a change. Always later than the last one, even if somebody puts the clock back. */
export function apply(s: MarkSheet, step: Step, when: number): MarkSheet {
  const all = new Map(s.marks.map((m) => [m.id, m]));
  when = Math.max(when, s.last + 1);
  for (const { id, is } of step) all.set(id, is ? { ...is, when } : { id, when, gone: true });
  return { ...s, marks: [...all.values()], last: when };
}

/** From the staff upwards: a fingering is always the nearest, and a breath the highest */
export const ORDER: MarkKind[] = ['ring', 'finger', 'sign', 'dynamic', 'look', 'star', 'text', 'breath'];
export const inOrder = (l: Mark[]) =>
  [...l].sort((a, b) => ORDER.indexOf(a.kind) - ORDER.indexOf(b.kind) || a.at.q - b.at.q || a.when - b.when);

export interface Place {
  q: number;
  /** middle of the head, and its line of music */ x: number;
  s: number;
}
/** The note nearest to a point of a line of music, or -1 */
export function nearest(l: Place[], x: number, s: number): number {
  let b = -1;
  l.forEach((p, i) => {
    if (p.s === s && (b < 0 || Math.abs(p.x - x) < Math.abs(l[b].x - x) - 1e-6)) b = i;
  });
  return b;
}
/** The next note in that direction where one more of the same kind fits, or null */
export function along(l: Place[], at: Hook, dir: 1 | -1, taken: number[]): number | null {
  const i = l.findIndex((p) => near(p.q, at.q));
  for (let k = i + dir; i >= 0 && k >= 0 && k < l.length; k += dir)
    if (!taken.some((q) => near(q, l[k].q))) return k;
  return null;
}
export const sits = (m: Mark, q: number) => near(m.at.q, q);
