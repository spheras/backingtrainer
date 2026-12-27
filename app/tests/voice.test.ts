import { describe, expect, it } from 'vitest';
import { echo, hall } from '../src/audio/hall';
import { mix, plain, tongued, type Sung } from '../src/audio/voice';

/** a made-up pack: the click and one steady tone, a wave that closes on itself at both ends of the loop */
const R = 48000,
  tone = { midi: 69, at: 0.25, loop: [1, 2], atk: 0.05 },
  pad = 700;
const pack = new Float32Array(3 * R);
pack[pad + 0.1 * R] = 0.95;
for (let i = 0; i < 2.05 * R; i++)
  pack[pad + 0.25 * R + i] = 0.2 * Math.min(1, i / (0.1 * R)) * Math.sin((2 * Math.PI * 440 * i) / R);
const rms = (x: Float32Array, a: number, b: number) => {
  let s = 0;
  const i = Math.round(a * R),
    j = Math.round(b * R);
  for (let k = i; k < j; k++) s += x[k] ** 2;
  return Math.sqrt(s / (j - i));
};
const pitch = (x: Float32Array, a: number, b: number) => {
  let n = 0;
  const i = Math.round(a * R),
    j = Math.round(b * R);
  for (let k = i; k < j; k++) n += +(x[k] < 0 && x[k + 1] >= 0);
  return n / (b - a);
};
const make = (n: Sung[], secs: number) => mix(n, (q) => 1 + q * 0.5, R, secs, pack, [tone]);

describe('a rhythm that is heard', () => {
  it('begins each note on its moment, and leaves silence before the next one', () => {
    const x = tongued(
      [
        [0.5, 0.3, 69],
        [0.9, 0.3, 69],
        [1.3, 0.6, 69],
      ],
      R,
      2.5,
      pack,
      [tone],
    );
    for (const [at, end] of [
      [0.5, 0.8],
      [0.9, 1.2],
      [1.3, 1.9],
    ]) {
      expect(rms(x, at - 0.05, at)).toBeLessThan(1e-4);
      expect(rms(x, at, at + 0.03)).toBeGreaterThan(0.03);
      expect(rms(x, end - 0.1, end - 0.05)).toBeGreaterThan(0.05);
      expect(rms(x, end, end + 0.05)).toBeLessThan(1e-4);
    }
  });
});

describe('the flute played on the spot', () => {
  it('gives every note its moment, its pitch and its strength', async () => {
    const x = await make(
      [
        [0, 2, 69, 1],
        [2, 1, 81, 0.5],
        [4, 2, 57, 1],
      ],
      8,
    );
    expect(rms(x, 0, 0.8)).toBeLessThan(0.001);
    expect(pitch(x, 1.2, 1.9)).toBeCloseTo(440, -1);
    expect(pitch(x, 2.1, 2.4)).toBeCloseTo(880, -1);
    expect(pitch(x, 3.2, 3.9)).toBeCloseTo(220, -1);
    expect(rms(x, 1.2, 1.9)).toBeCloseTo(0.2 / Math.SQRT2, 2);
    expect(rms(x, 2.15, 2.4) / rms(x, 1.2, 1.9)).toBeCloseTo(0.5, 1);
    expect(rms(x, 2.8, 2.9)).toBeLessThan(0.001);
    let k = R;
    while (Math.abs(x[k]) < 0.05) k++;
    expect(Math.abs(k / R - 1)).toBeLessThan(0.05);
  });
  it('holds a note longer than its sample without a seam', async () => {
    const x = await make([[0, 20, 69, 1]], 14);
    for (let t = 1.3; t < 10.8; t += 0.1) expect(rms(x, t, t + 0.1)).toBeCloseTo(0.2 / Math.SQRT2, 2);
    let jump = 0;
    for (let k = 1.2 * R; k < 10.9 * R; k++) jump = Math.max(jump, Math.abs(x[k + 1] - x[k]));
    expect(jump).toBeLessThan(0.0125);
    expect(rms(x, 11.4, 11.6)).toBeGreaterThan(0.03);
    expect(rms(x, 12.6, 13)).toBeLessThan(0.001);
  });
  it('separates repeated notes, and also manages without the real ones', async () => {
    const x = await make(
      [
        [0, 1, 69, 1],
        [1, 1, 69, 1],
        [2, 2, 72, 1],
      ],
      5,
    );
    expect(rms(x, 1.46, 1.49)).toBeLessThan(rms(x, 1.25, 1.35) * 0.95);
    expect(Math.max(...plain([[0, 1, 69]], (q) => q, R, 2))).toBeCloseTo(0.5, 2);
  });
});

describe('the hall', () => {
  it('is the plain sum of every echo, also from one block to the next', () => {
    for (const [r, secs] of [
      [8000, 9.3],
      [11025, 1],
    ]) {
      const w = hall(r),
        x = new Float32Array(Math.round(secs * r));
      for (let i = 0; i < 60; i++) x[(i * 7919 * 13) % x.length] = Math.sin(i + 1);
      const want = Float64Array.from(x),
        got = x.slice();
      for (let i = 0; i < x.length; i++)
        if (x[i]) for (let j = 0; j < w.length && i + j < x.length; j++) want[i + j] += 0.22 * x[i] * w[j];
      let done = 0;
      echo(got, w, 0.22, (f) => (done = f));
      expect(done).toBe(1);
      expect(got.reduce((m, y, i) => Math.max(m, Math.abs(y - want[i])), 0)).toBeLessThan(1e-6);
      expect(got.some((y, i) => Math.abs(y - x[i]) > 0.001)).toBe(true);
    }
  });
});
