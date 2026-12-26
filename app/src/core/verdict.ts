import type { Report } from '../audio/judge';
import type { Rating } from './types';
import { t } from './i18n';
import { circle, curve, fix as f, wob } from './strokes';

/** How far from its moment a note has to be, in seconds, to be worth mentioning */
export const LATE = 0.09;
export const ratingFor = (accuracy: number): Rating =>
  accuracy >= 0.95 ? 'clean' : accuracy >= 0.75 ? 'some' : 'lost';
export const lean = (r: Report) =>
  r.lean === null || Math.abs(r.lean) < 0.055
    ? ''
    : r.lean > 0
      ? t('You are a touch behind.')
      : t('You are rushing a little.');
/** Cents from the A that the ear measures from, 440 Hz, to the one that was chosen */
export const above = (a4: number) => 1200 * Math.log2(a4 / 440);
/** Against the A that was chosen */
export function tuned(r: Report, a4 = 440) {
  if (r.tuning === null) return '';
  const c = Math.round(r.tuning - above(a4));
  return Math.abs(c) < 15
    ? ''
    : t(
        c > 0
          ? 'Your instrument is sharp, by about {0} cents.'
          : 'Your instrument is flat, by about {0} cents.',
        Math.abs(c),
      );
}

/** What the ear draws over a note: a circle, a pair of brackets, an arrow */
export { circle };
export function brackets(cx: number, cy: number, rx: number, ry: number, seed: number) {
  const r = wob(seed),
    one = (d: number) =>
      curve(
        [0, 1, 2, 3, 4].map((i) => {
          const a = -0.95 + (i / 4) * 1.9;
          return [cx + d * (rx * (0.5 + 0.62 * Math.cos(a)) + r(1)), cy + ry * 1.15 * Math.sin(a) + r(1)];
        }),
      );
  return one(-1) + one(1);
}
export function arrow(cx: number, cy: number, dir: number, seed: number) {
  const r = wob(seed),
    w = 11 * dir;
  return (
    curve([
      [cx - w, cy + r(2)],
      [cx, cy + r(2)],
      [cx + w, cy + r(1)],
    ]) +
    `M${f(cx + w - 6 * dir)} ${f(cy - 5 + r(1.5))}L${f(cx + w)} ${f(cy)}L${f(cx + w - 6 * dir)} ${f(cy + 5 + r(1.5))}`
  );
}
