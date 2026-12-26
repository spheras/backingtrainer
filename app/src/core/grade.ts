import type { TimeMap } from './time';
/** Same yardstick as tools/bt/level.py, for the pieces the user brings */
export function points(notes: [number, number, number, number?][], map: TimeMap): number {
  if (!notes.length) return 0;
  const ms = notes.map((n) => n[2]).sort((a, b) => a - b),
    hi = ms[ms.length - 1 - Math.floor(ms.length / 100)],
    lo = ms[Math.floor(ms.length / 100)],
    d = notes.map((n) => map.sec(n[0] + n[1]) - map.sec(n[0]));
  const part = (x: number) => d.filter((y) => y < x).length / d.length,
    last = notes[notes.length - 1],
    dens = notes.length / Math.max(1, map.sec(last[0] + last[1]) - map.sec(notes[0][0]));
  let p =
    (hi <= 76 ? 0 : hi <= 79 ? 1 : hi <= 83 ? 2 : hi <= 88 ? 3 : 4) +
    (lo >= 65 ? 0 : lo >= 62 ? 0.5 : 1) +
    1.5 * part(0.45) +
    2.5 * part(0.27) +
    3 * part(0.18) +
    (dens < 1.6 ? 0 : dens < 2.4 ? 0.5 : dens < 3.6 ? 1 : 2);
  p +=
    Math.min(
      1.5,
      (notes.slice(1).filter((n, i) => Math.abs(n[2] - notes[i][2]) > 7).length / notes.length) * 7,
    ) + Math.min(2.5, Math.max(0, new Set(notes.map((n) => n[2] % 12)).size - 7) * 0.5);
  return p;
}
export function grade(notes: [number, number, number][], map: TimeMap): number {
  const p = points(notes, map);
  return p < 2 ? 1 : p < 4 ? 2 : p < 6 ? 3 : p < 9 ? 4 : 5;
}
