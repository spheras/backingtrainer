import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { describe, expect, it, vi } from 'vitest';
import { FFT, hann } from '../src/audio/fft';
import { echo, judge, type Expected, type Report } from '../src/audio/judge';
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
    // A drone that is not known to come from the speaker has something of many of the notes, and nobody is playing them
    const { mic, ref, notes } = take({ play: false }),
      still = mic.slice();
    for (const [m, x] of [
      [55, 0.05],
      [62, 0.03],
      [67, 0.03],
    ])
      tone(still, 0.5, still.length / SR, m, x, BAND);
    const r = judge(still, ref, SR, notes);
    expect([r.nobody, r.deaf]).toEqual([true, true]);
    expect(judge(take().mic, ref, SR, notes).nobody).toBe(false);
  });
  it('hears a high instrument and a late player', () => {
    const { mic, ref, notes } = take({ leak: 0.3, cents: 20, behind: 0.08 }),
      r = judge(mic, ref, SR, notes);
    expect(r.wrong + r.missing).toBe(0);
    expect(Math.abs(r.tuning! - 20)).toBeLessThan(6);
    expect(Math.abs(r.lean! - 0.08)).toBeLessThan(0.03);
  });
  it('hears a low octave and a high one', () => {
    const { mic, ref, notes } = take({ wrong: { 10: 12, 15: -12 } }),
      r = judge(mic, ref, SR, notes);
    expect(r.notes[10]).toMatchObject({ v: 'wrong', midi: 86 });
    expect(r.notes[15]).toMatchObject({ v: 'wrong', midi: 60 });
    expect(r.wrong + r.missing).toBe(2);
  });
  it('says how far from its pitch every note was, and the delay also with headphones', () => {
    const { mic, ref, notes } = take({ cents: 25, lag: 0.3, behind: 0.05, wrong: { 13: -1 } }),
      r = judge(mic, ref, SR, notes);
    for (const h of r.notes) if (h.v === 'ok') expect(Math.abs(h.cents! - 25)).toBeLessThan(8);
    expect(Math.abs(r.notes[13].cents! - 25)).toBeLessThan(8); // from the note that sounded
    expect(r.leak).toBe(false);
    expect(Math.abs(r.delay - 0.35)).toBeLessThan(0.03);
  });
  it('accuses nobody when they stop early, whatever the delay and the tuning', () => {
    for (const [lag, cents, leak, n] of [
      [0.02, -25, 0, 5],
      [0.4, 30, 0, 7],
      [0.02, 30, 0.5, 7],
      [0.4, -25, 0.5, 5],
      [0.2, 30, 0.5, 12],
    ]) {
      const { mic, ref, notes } = take({ lag, cents, leak, behind: 0.03 }),
        end = Math.round((notes[n - 1].t1 + 0.6) * SR),
        r = judge(mic.subarray(0, end), ref.subarray(0, end), SR, notes.slice(0, n));
      expect(r.wrong + r.missing, `${lag} ${cents} ${leak} ${n}`).toBe(0);
    }
  });
  it('does not miss what was not recorded', () => {
    const { mic, ref, notes } = take(),
      a = Math.round(4 * SR),
      b = Math.round(9 * SR),
      late = notes.map((n) => ({ ...n, t0: n.t0 - 4, t1: n.t1 - 4 }));
    const r = judge(mic.subarray(a, b), ref.subarray(a, b), SR, late);
    expect(r.wrong + r.missing).toBe(0);
    mic.fill(0, a, b); // another app took the microphone
    const cut = judge(mic, ref, SR, notes);
    expect(cut.wrong + cut.missing).toBe(0);
    expect(cut.ok).toBeGreaterThan(8);
  });
  it('does not praise a microphone that gives nothing', () => {
    const { ref, notes } = take(),
      r = judge(new Float32Array(ref.length), ref, SR, notes);
    expect(r.ok).toBe(0);
    expect(r.deaf).toBe(true);
  });
  it('keeps what it heard when the sound card skips', async () => {
    const said: { report?: Report }[] = [],
      me = { postMessage: (m: { report?: Report }) => said.push(m), onmessage: (_: unknown) => {} };
    vi.stubGlobal('self', me);
    await import('../src/audio/ear.worker');
    const { mic, ref, notes } = take({ wrong: { 3: 1 } }),
      port = { onmessage: (_: unknown) => {} },
      SIZE = 1024;
    me.onmessage({ data: { port, rate: SR } });
    for (let at = 0; at + SIZE <= mic.length; at += SIZE)
      if (at !== 120 * SIZE)
        port.onmessage({
          data: { at, mic: mic.slice(at, at + SIZE), ref: ref.slice(at, at + SIZE) },
        });
    me.onmessage({ data: { id: 1, notes, from: 0 } });
    vi.unstubAllGlobals();
    const r = said.at(-1)!.report!;
    expect(r.notes[3]).toMatchObject({ v: 'wrong', midi: 73 });
    expect(r.wrong + r.missing).toBe(1);
    expect(r.ok).toBeGreaterThan(LINE.length - 4);
  });
  it('judges a real early pause: one note more in a far away delay is not a reason to believe it', () => {
    // What the app recorded in a run that called the notes 0, 1, 6, 7 and 12 doubtful or missing. Really played: 3 up a tone, 8 not, 12 down a semitone
    const d = JSON.parse(
        gunzipSync(readFileSync(new URL('early-pause.json.gz', import.meta.url))).toString(),
      ),
      sound = (x: string) =>
        Float32Array.from(
          new Int8Array(Uint8Array.from(Buffer.from(x, 'base64')).buffer),
          (v) => (Math.sign(v) * (256 ** (Math.abs(v) / 127) - 1)) / 255,
        ),
      r = judge(sound(d.mic), sound(d.ref), d.sr, d.notes);
    expect(r.notes.flatMap((h, i) => (h.v === 'wrong' || h.v === 'missing' ? [[i, h.v]] : []))).toEqual([
      [3, 'wrong'],
      [8, 'missing'],
      [12, 'wrong'],
    ]);
    expect(r.ok).toBeGreaterThanOrEqual(12);
  });
  it('knows a Bluetooth speaker, that takes most of a second and not always the same', () => {
    const sr = 12000,
      n = 40 * sr;
    let seed = 7;
    const dice = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - 0.5,
      ref = Float32Array.from({ length: n }, () => dice() * 0.4),
      mic = Float32Array.from({ length: n }, (_, i) => {
        const s = i / sr,
          late = 0.77 + 0.0025 * Math.floor(s / 5);
        return 0.02 * (ref[i - Math.round(late * sr)] ?? 0) + dice() * 0.05;
      }),
      r = judge(
        mic,
        ref,
        sr,
        Array.from({ length: 30 }, (_, i) => ({ t0: 1 + i, t1: 1.9 + i, midi: 72 })),
      );
    expect(r.leak).toBe(true);
    expect(Math.abs(r.delay - 0.78)).toBeLessThan(0.02);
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
