import { describe, expect, it } from 'vitest';
import { Catcher, type Awaited, type Caught } from '../src/audio/catch';

const SR = 12000,
  hz = (m: number) => 440 * 2 ** ((m - 69) / 12);
/** Somebody who blows: a few harmonics, that come and go in 20 ms */
function sound(l: { t0: number; t1: number; midi: number; v?: number }[], seconds: number) {
  const x = new Float32Array(seconds * SR);
  // An empty room is never silent
  let s = 1;
  for (let k = 0; k < x.length; k++) x[k] = ((s = (s * 48271) % 2147483647) / 2147483647 - 0.5) * 1e-3;
  for (const { t0, t1, midi, v = 0.2 } of l)
    for (let k = Math.floor(t0 * SR); k < Math.min(x.length, t1 * SR); k++) {
      const t = k / SR,
        e = Math.min(1, (t - t0) / 0.02, (t1 - t) / 0.02);
      for (const [h, a] of [1, 0.5, 0.2].entries())
        x[k] += v * a * e * Math.sin(2 * Math.PI * hz(midi) * (h + 1) * t);
    }
  return x;
}
function hear(notes: Awaited[], mic: Float32Array, ref = new Float32Array(mic.length), tuning = 0) {
  const c = new Catcher(notes, SR, tuning),
    out: (Caught & { told: number })[] = [];
  for (let k = 0; k < mic.length; k += 256)
    for (const h of c.feed(mic.subarray(k, k + 256), ref.subarray(k, k + 256), k / SR))
      out.push({ ...h, told: (k + 256) / SR });
  return out;
}
const tune = [72, 74, 76, 77, 79, 77, 76, 74].map((midi, i) => ({ t0: 1 + i / 2, t1: 1.45 + i / 2, midi })),
  on = (l: Caught[]) => l.filter((x) => x.on).map((x) => x.i);

describe('the notes that are waited for', () => {
  it('says each one as it sounds, and soon', () => {
    const l = hear(tune, sound(tune, 6)).filter((x) => x.on);
    expect(l.map((x) => x.i)).toEqual([0, 1, 2, 3, 4, 5, 6, 7]);
    for (const x of l) {
      expect(Math.abs(x.at - tune[x.i].t0)).toBeLessThan(0.06);
      expect(x.told - tune[x.i].t0).toBeLessThan(0.16);
    }
  });
  it('does not take another note for the one that was asked for, nor silence', () => {
    const wrong = tune.map((n, i) => ({ ...n, midi: n.midi + (i === 2 ? 1 : i === 5 ? -3 : 0) }));
    expect(on(hear(tune, sound(wrong, 6)))).toEqual([0, 1, 3, 4, 6, 7]);
    expect(on(hear(tune, sound([], 6)))).toEqual([]);
  });
  it('does not take the band for the player, and hears the player over it', () => {
    // The band has already played for a while, as in the count. It has chords under the tune, and comes in by the microphone late and lower. (When it plays the
    // very same notes by a loudspeaker some of them are taken for the player’s: how many, tests/catch_bench.mjs says.)
    const late = tune.map((n) => ({ ...n, t0: n.t0 + 4, t1: n.t1 + 4 })),
      before = [48, 55, 60, 64, 67].flatMap((midi) =>
        Array.from({ length: 5 }, (_, i) => ({
          t0: 0.3 + 2 * i,
          t1: 2.25 + 2 * i,
          midi: midi + (i % 2) * 5,
        })),
      ),
      band = sound(
        before.map((n) => ({ ...n, v: 0.15 })),
        10,
      ),
      echo = band.map((_, k) => 0.3 * (band[k - 1200] ?? 0));
    expect(on(hear(late, echo, band)).length).toBeLessThan(2);
    const player = sound(
      late.map((n) => ({ ...n, v: 0.4 })),
      10,
    );
    expect(
      on(
        hear(
          late,
          echo.map((x, k) => x + player[k]),
          band,
        ),
      ).length,
    ).toBeGreaterThan(6);
  });
  it('asks for each repeated note to be played again', () => {
    const three = [0, 1, 2].map((i) => ({ t0: 1 + i / 2, t1: 1.45 + i / 2, midi: 74 }));
    expect(on(hear(three, sound(three, 4)))).toEqual([0, 1, 2]);
    expect(on(hear(three, sound([{ t0: 1, t1: 2.45, midi: 74 }], 4)))).toEqual([0]);
  });
  it('says when a long one stops before its end', () => {
    const long = [{ t0: 1, t1: 4, midi: 74 }];
    const l = hear(long, sound([{ t0: 1, t1: 2, midi: 74 }], 5));
    expect(l.map((x) => x.on)).toEqual([true, false]);
    expect(Math.abs(l[1].at - 2)).toBeLessThan(0.15);
    expect(hear(long, sound(long, 5)).map((x) => x.on)).toEqual([true]);
  });
  it('finds out that the speaker takes longer than what was believed, and counts what was played', () => {
    const l = hear(
      tune,
      sound(
        tune.map((n) => ({ ...n, t0: n.t0 + 0.55, t1: n.t1 + 0.55 })),
        6,
      ),
    );
    expect(on(l).sort()).toEqual([0, 1, 2, 3, 4, 5, 6, 7]);
    for (const x of l) if (x.on) expect(Math.abs(x.at - tune[x.i].t0 - 0.55)).toBeLessThan(0.06);
  });
  it('goes by the tuning of the app', () => {
    const low = sound(
      tune.map((n) => ({ ...n, midi: n.midi - 0.5 })),
      6,
    );
    expect(on(hear(tune, low, undefined, -0.5))).toHaveLength(8);
  });
});
