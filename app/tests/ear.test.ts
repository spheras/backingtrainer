import { describe, expect, it } from 'vitest';
import { FFT, hann } from '../src/audio/fft';
import { echo, judge, type Expected } from '../src/audio/judge';
import { Glide } from '../src/core/glide';
import { ratingFor } from '../src/core/verdict';

const SR = 12000,
  hz = (m: number) => 440 * 2 ** ((m - 69) / 12);
let seed = 1;
const rnd = () => {
  seed = (seed * 16807) % 2147483647;
  return seed / 2147483647 - 0.5;
};
function tone(
  x: Float32Array,
  t0: number,
  t1: number,
  midi: number,
  amp: number,
  parts: number[],
  cents = 0,
) {
  const a = Math.round(t0 * SR),
    b = Math.min(x.length, Math.round(t1 * SR)),
    f = hz(midi + cents / 100),
    ph = parts.map(() => rnd() * 6);
  for (let i = a; i < b; i++) {
    const e = Math.min(1, (i - a) / 180, (b - i) / 240);
    let s = 0;
    for (let h = 0; h < parts.length; h++)
      s += parts[h] * Math.sin((2 * Math.PI * f * (h + 1) * i) / SR + ph[h]);
    x[i] += amp * e * s;
  }
}
const FLUTE = [1, 0.7, 0.3, 0.1],
  BAND = [1, 0.5, 0.35, 0.25, 0.18, 0.1],
  LINE = [67, 69, 71, 72, 74, 72, 71, 69, 67, 71, 74, 79, 78, 76, 74, 72, 71, 69, 67, 66, 67, 69, 71, 67];
function take({
  wrong = {} as Record<number, number | null>,
  leak = 0,
  lag = 0.2,
  cents = 0,
  behind = 0,
  play = true,
} = {}) {
  seed = 7;
  const len = 0.45,
    start = 2,
    dur = start + LINE.length * len + 1.5,
    ref = new Float32Array(dur * SR),
    mic = new Float32Array(dur * SR),
    notes: Expected[] = LINE.map((midi, i) => ({ t0: start + i * len, t1: start + (i + 0.9) * len, midi }));
  for (let k = 0; k < 4; k++)
    for (let i = 0; i < 700; i++)
      ref[Math.round((0.1 + k * 0.45) * SR) + i] += 0.4 * Math.exp(-i / 140) * Math.sin(i * 0.9);
  for (let t = start - 0.4, k = 0; t < dur - 1; t += 0.9, k++)
    for (const m of [
      [43, 59, 62],
      [48, 60, 64],
      [50, 57, 66],
    ][k % 3]) {
      tone(ref, t, t + 0.85, m, 0.12, BAND);
      for (let i = 0; i < 300; i++) ref[Math.round(t * SR) + i] += 0.1 * rnd() * Math.exp(-i / 60);
    }
  if (play)
    notes.forEach((n, i) => {
      const x = i in wrong ? wrong[i] : 0;
      if (x !== null) tone(mic, n.t0 + lag + behind, n.t1 + lag + behind, n.midi + x, 0.1, FLUTE, cents);
    });
  for (let i = 0; i < mic.length; i++) mic[i] += leak * (ref[i - Math.round(lag * SR)] ?? 0) + 0.0006 * rnd();
  return { mic, ref, notes };
}
describe('the ear', () => {
  it('transforms two signals at once', () => {
    const n = 256,
      f = new FFT(n),
      w = new Float32Array(n).fill(1),
      a = Float32Array.from({ length: n }, (_, i) => Math.cos((2 * Math.PI * 10 * i) / n)),
      b = Float32Array.from({ length: n }, (_, i) => 0.5 * Math.sin((2 * Math.PI * 31 * i) / n)),
      A = new Float32Array(n / 2),
      B = new Float32Array(n / 2);
    f.pair(a, b, 0, w, A, B);
    expect(A[10]).toBeCloseTo(n / 2, 1);
    expect(A[31]).toBeLessThan(0.01);
    expect(B[31]).toBeCloseTo(n / 4, 1);
    expect(B[10]).toBeLessThan(0.01);
    expect(hann(4)[2]).toBe(1);
  });
  it('finds how late the speaker arrives', () => {
    const { mic, ref } = take({ leak: 0.5, lag: 0.31 });
    const e = echo(mic, ref, SR);
    expect(e.delay).toBeCloseTo(0.31, 2);
    expect(e.sure).toBeGreaterThan(9);
  });
  it('accepts everything that is right, with headphones and with a speaker', () => {
    for (const leak of [0, 0.5]) {
      const { mic, ref, notes } = take({ leak }),
        r = judge(mic, ref, SR, notes);
      expect(r.wrong + r.missing).toBe(0);
      expect(r.ok).toBeGreaterThanOrEqual(LINE.length - (leak ? 4 : 0));
      expect(r.leak).toBe(leak > 0);
    }
  });
  it('finds wrong and missing notes and says what sounded', () => {
    const wrong = { 3: 1, 8: null, 13: -1, 17: 1 } as Record<number, number | null>;
    for (const leak of [0, 0.25]) {
      const { mic, ref, notes } = take({ wrong, leak }),
        r = judge(mic, ref, SR, notes);
      expect(r.notes[3]).toMatchObject({ v: 'wrong', midi: 73 });
      expect(r.notes[13]).toMatchObject({ v: 'wrong', midi: 75 });
      expect(r.notes[17]).toMatchObject({ v: 'wrong', midi: 70 });
      expect(['missing', 'doubt']).toContain(r.notes[8].v);
      expect(r.wrong + r.missing).toBeLessThanOrEqual(4);
    }
  });
  it('doubts when the neighbour sounds: it may be a late change', () => {
    const { mic, ref, notes } = take({ wrong: { 13: 2 } }),
      r = judge(mic, ref, SR, notes);
    expect(r.notes[13].v).toBe('doubt');
    expect(r.wrong + r.missing).toBe(0);
  });
  it('knows when nobody has played', () => {
    for (const leak of [0, 0.6]) {
      const { mic, ref, notes } = take({ play: false, leak }),
        r = judge(mic, ref, SR, notes);
      expect(r.deaf).toBe(true);
      expect(r.wrong + r.missing > 0 && !r.deaf).toBe(false);
    }
  });
  it('hears a high instrument and a late player', () => {
    const { mic, ref, notes } = take({ leak: 0.3, cents: 20, behind: 0.08 }),
      r = judge(mic, ref, SR, notes);
    expect(r.wrong + r.missing).toBe(0);
    expect(Math.abs(r.tuning! - 20)).toBeLessThan(6);
    expect(Math.abs(r.lean! - 0.08)).toBeLessThan(0.03);
  });
  it('says nothing about an empty recording', () => {
    expect(judge(new Float32Array(100), new Float32Array(100), SR, [{ t0: 0, t1: 1, midi: 70 }]).deaf).toBe(
      true,
    );
  });
  it('rates by accuracy', () => {
    expect([1, 0.95, 0.9, 0.5].map(ratingFor)).toEqual(['clean', 'clean', 'some', 'lost']);
  });
});
describe('the path of the cursor', () => {
  const g = new Glide([0, 1, 1.25, 3, 4], [10, 60, 100, 130, 300]);
  it('is on every note at its moment', () => {
    [0, 1, 1.25, 3, 4].forEach((q, i) => expect(g.at(q)[0]).toBeCloseTo([10, 60, 100, 130, 300][i], 6));
    expect(g.at(-1)).toEqual([10, 0]);
    expect(g.at(9)).toEqual([300, 0]);
  });
  it('never goes back nor changes speed at once', () => {
    let x = g.at(0.001)[0],
      v = g.at(0.001)[1];
    for (let q = 0.002; q < 4; q += 0.001) {
      const [a, b] = g.at(q);
      expect(a).toBeGreaterThanOrEqual(x);
      expect(Math.abs(b - v)).toBeLessThan(5);
      x = a;
      v = b;
    }
  });
});
