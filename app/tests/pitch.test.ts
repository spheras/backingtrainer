import { describe, expect, it } from 'vitest';
import { pitch, toHz, toNote } from '../src/audio/pitch';
const tone = (hz: number, sr: number, parts = [1, 0.5, 0.25, 0.1], noise = 0) =>
  Float32Array.from(
    { length: 4096 },
    (_, i) =>
      0.2 * parts.reduce((a, g, k) => a + g * Math.sin((2 * Math.PI * hz * (k + 1) * i) / sr + k), 0) +
      noise * ((Math.sin(i * 12.9898) * 43758.5453) % 1),
  );
describe('tuner', () => {
  it('hears every note of the flute within 2 cents', () => {
    for (const sr of [44100, 48000])
      for (let m = 60; m <= 96; m++)
        for (const c of [-20, 0, 13]) {
          const hz = toHz(m + c / 100),
            p = pitch(tone(hz, sr), sr);
          expect(p, `${m} ${c}`).not.toBeNull();
          expect(Math.abs(1200 * Math.log2(p!.hz / hz)), `${m} ${c} ${sr}`).toBeLessThan(2);
        }
  });
  it('does not jump an octave when the second harmonic is stronger', () => {
    for (const m of [60, 64, 67, 72])
      expect(toNote(pitch(tone(toHz(m), 48000, [0.4, 1, 0.3]), 48000)!.hz).midi).toBe(m);
  });
  it('puts up with breath noise', () => {
    for (const m of [62, 69, 79])
      expect(toNote(pitch(tone(toHz(m), 48000, [1, 0.3], 0.05), 48000)!.hz).midi).toBe(m);
  });
  it('is quiet with silence and noise', () => {
    expect(pitch(new Float32Array(4096), 48000)).toBeNull();
    let s = 1;
    expect(
      pitch(
        Float32Array.from({ length: 4096 }, () => ((s = (s * 16807) % 2147483647) / 2147483647 - 0.5) * 0.4),
        48000,
      ),
    ).toBeNull();
  });
  it('names notes', () => {
    expect(toNote(440)).toMatchObject({ midi: 69, name: 'La', octave: 4 });
    expect(toNote(442, 442).cents).toBeCloseTo(0);
  });
});
