import type { Report } from '../audio/judge';
import type { Rating } from './types';
import { t } from './i18n';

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
export const tuned = (r: Report) =>
  r.tuning === null || Math.abs(r.tuning) < 15
    ? ''
    : t(
        r.tuning > 0
          ? 'Your instrument is sharp, by about {0} cents.'
          : 'Your instrument is flat, by about {0} cents.',
        Math.abs(r.tuning),
      );

/** Pencil strokes: a circle that does not quite close, a pair of brackets, an arrow. The same note always gets the same stroke. */
const wob = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return (k: number) => {
    s = (s * 9301 + 49297) % 233280;
    return (s / 233280 - 0.5) * k;
  };
};
export function circle(cx: number, cy: number, rx: number, ry: number, seed: number) {
  const r = wob(seed),
    a0 = -2.2 + r(0.8),
    n = 15,
    p = Array.from({ length: n + 1 }, (_, i) => {
      const a = a0 + (i / n) * 6.9,
        k = 1 + (i / n - 0.5) * 0.16 + r(0.05);
      return [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k];
    });
  return curve(p);
}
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
const f = (x: number) => x.toFixed(1);
function curve(p: number[][]) {
  let d = `M${f(p[0][0])} ${f(p[0][1])}`;
  for (let i = 0; i < p.length - 1; i++) {
    const a = p[Math.max(0, i - 1)],
      b = p[i],
      c = p[i + 1],
      e = p[Math.min(p.length - 1, i + 2)];
    d += `C${f(b[0] + (c[0] - a[0]) / 6)} ${f(b[1] + (c[1] - a[1]) / 6)} ${f(c[0] - (e[0] - b[0]) / 6)} ${f(c[1] - (e[1] - b[1]) / 6)} ${f(c[0])} ${f(c[1])}`;
  }
  return d;
}
