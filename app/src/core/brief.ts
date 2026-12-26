import type { PieceInfo } from './types';
import { signature } from './filter';

/** What a teacher points at before the first note, taken from the score itself: one thing each time, so that there is always something new to see */
export type Sight =
  | { k: 'bars'; bars: [number, number] }
  | { k: 'signs'; n: number }
  | { k: 'top'; midi: number; bar: number }
  | { k: 'low'; midi: number; bar: number }
  | { k: 'breath'; seconds: number; bar: number }
  | { k: 'fast'; bar: number };
const round = (x: number) => Math.round(x * 1e4) / 1e4;
/** `barOf`: the number of the bar, as it is printed, where a quarter falls. `rate`: the speed it is going to be played at. */
export function sights(
  info: Pick<PieceInfo, 'solo' | 'keyName' | 'map'>,
  barOf: (q: number) => number,
  hard: [number, number] | null,
  sec: (q: number) => number,
): Sight[] {
  const l = info.solo,
    out: Sight[] = [];
  if (hard) out.push({ k: 'bars', bars: [hard[0] + 1, hard[1] + 1] });
  if (!l.length) return out;
  const n = signature(info.keyName);
  if (n) out.push({ k: 'signs', n });
  const top = l.reduce((a, x) => (x[2] > a[2] ? x : a)),
    low = l.reduce((a, x) => (x[2] < a[2] ? x : a));
  if (top[2] >= 81) out.push({ k: 'top', midi: top[2], bar: barOf(top[0]) });
  // The longest stretch with no rest where a breath could be taken
  let from = l[0][0],
    best = { long: 0, at: 0 };
  l.forEach((x, i) => {
    const end = round(x[0] + x[1]),
      next = l[i + 1];
    if (next && next[0] - end < 0.2) return;
    const long = sec(end) - sec(from);
    if (long > best.long) best = { long, at: from };
    if (next) from = next[0];
  });
  if (best.long > 12) out.push({ k: 'breath', seconds: Math.round(best.long), bar: barOf(best.at) });
  // Where it runs: the two seconds with the most notes, if they are many more than usual
  const at = l.map((x) => sec(x[0]));
  let most = 0,
    where = 0;
  for (let i = 0, j = 0; i < at.length; i++) {
    while (at[i] - at[j] > 2) j++;
    if (i - j + 1 > most) {
      most = i - j + 1;
      where = j;
    }
  }
  if (most / 2 > (1.6 * l.length) / Math.max(1, at.at(-1)! - at[0]) && most >= 9)
    out.push({ k: 'fast', bar: barOf(l[where][0]) });
  if (low[2] <= 62) out.push({ k: 'low', midi: low[2], bar: barOf(low[0]) });
  return out;
}
