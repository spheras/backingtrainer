import { describe, expect, it } from 'vitest';
import { dry, ready, type Line, type Phrased, type Ready } from '../src/audio/line';
import { phrased } from '../src/core/phrasing';
import type { Sung } from '../src/audio/voice';

const note = (step: string, d: number, marks = '', more = '') =>
    `<note>${more}<pitch><step>${step}</step><octave>5</octave></pitch>${more.includes('grace') ? '' : `<duration>${d}</duration>`}<notations>${marks}</notations></note>`,
  slur = (type: string) => `<slur number="1" type="${type}"/>`,
  score = (...l: string[]) =>
    `<score-partwise><part id="P1"><measure number="1"><attributes><divisions>2</divisions></attributes>${l.join('')}</measure></part></score-partwise>`,
  hows = (xml: string, l: Sung[]) => phrased(xml, l).map((n) => n[4]);

describe('how the score asks for each note', () => {
  it('tells slurs, tongue, dots, breaths and ends', () => {
    const xml = score(
      note('C', 2, slur('start')),
      note('D', 2),
      note('E', 2, slur('stop')),
      note('F', 2, '<articulations><staccato/></articulations>'),
      note('G', 2, '<articulations><accent/><breath-mark/></articulations>'),
      note('A', 2, slur('start') + '<articulations><tenuto/></articulations>'),
      note('B', 2, slur('stop') + '<articulations><tenuto/></articulations>'),
    );
    const l: Sung[] = [72, 74, 76, 77, 79, 81, 83].map((m, q) => [q, 0.8, m]);
    expect(hows(xml, l)).toEqual(['', 's', 's', '.', '>,', '-', 'r-|']);
    expect(phrased(xml, l)[0][1]).toBe(1); // how much of it sounds is for the way of playing to say
    expect(
      hows(
        xml,
        l.map(([q, d, m]): Sung => [q, d, m + 2]),
      )[1],
    ).toBe('s'); // also if it sounds higher than it is written
  });
  it('slurs what is not drawn to its note, and the note to those before it', () => {
    const xml = score(
      note('C', 2),
      note('E', 0, slur('start'), '<grace slash="yes"/>'),
      note('D', 4, slur('stop')),
    );
    const how = hows(xml, [
      [0, 0.8, 72],
      [0.85, 0.15, 76],
      [1, 0.5, 74],
      [1.5, 0.5, 76],
      [2, 1, 74],
    ]);
    expect(how).toEqual(['', '', 's', 's|', 's|']);
  });
  it('says nothing of what it cannot follow', () => {
    const l: Sung[] = [[0, 1, 72]];
    expect(phrased(score(note('C', 2), '<repeat direction="backward"/>'), l)).toBe(l);
    expect(phrased('PK…', l)).toBe(l);
  });
});

/** a made-up pack: two notes, each a second harmonic that repeats for ever, and no air */
const R = 48000,
  PAD = 500,
  says: Line = {
    tones: [60, 81].map((midi, i) => {
      const cycle = Math.round(44100 / (440 * 2 ** ((midi - 69) / 12)));
      return { midi, at: 0.3 + i, cycle, cycles: Math.floor(20000 / cycle) };
    }),
    vibrato: [0, 1, 0, -1],
  },
  left = new Float32Array(2.5 * R);
left[PAD + 0.1 * R] = 0.95;
for (const { at, cycle } of says.tones)
  for (let i = -2000; i < 26000; i++)
    left[Math.round(PAD + at * R) + i] = 0.15 * Math.cos((4 * Math.PI * i) / ((cycle * R) / 44100));
const pack: Ready = ready(left, new Float32Array(left.length), R, says),
  play = (n: Phrased[], s: number) => dry(n, s, R, pack, undefined, false),
  rms = (x: Float32Array, a: number, b: number) =>
    Math.sqrt(x.subarray(a * R, b * R).reduce((s, y) => s + y * y, 0) / ((b - a) * R)),
  hz = (x: Float32Array, a: number, b: number) => {
    let n = 0;
    for (let i = Math.round(a * R); i < b * R; i++) n += +(x[i] < 0 && x[i + 1] >= 0);
    return n / (b - a);
  };

describe('the guide that phrases', () => {
  const A: Phrased = [0.5, 1, 69, 0.7, '', 0];
  it('gives each note its moment and its pitch, and is silent before and after', () => {
    const x = play([A, [1, 1.5, 76, 0.7, '|', 1]], 4);
    expect(rms(x, 0, 0.4)).toBeLessThan(1e-4);
    expect(hz(x, 0.6, 0.9) / 440).toBeCloseTo(1, 1);
    expect(hz(x, 1.1, 1.3) / 659).toBeCloseTo(1, 1);
    expect(rms(x, 3, 4)).toBeLessThan(1e-4);
  });
  it('ties what is slurred, separates what is tongued, and cuts what has a dot', () => {
    const hole = (how: string) => {
      const x = play([A, [1, 1.5, 71, 0.7, how, 1]], 3);
      return (
        Math.min(...[0.94, 0.95, 0.96, 0.97, 0.98, 0.99].map((t) => rms(x, t, t + 0.01))) / rms(x, 0.7, 0.9)
      );
    };
    expect(hole('s')).toBeGreaterThan(0.4);
    expect(hole('')).toBeLessThan(0.15);
    const x = play(
      [
        [0.5, 1, 69, 0.7, '.', 0],
        [1, 1.5, 71, 0.7, '', 1],
      ],
      3,
    );
    expect(rms(x, 0.5, 0.65)).toBeGreaterThan(0.05);
    expect(rms(x, 0.8, 0.95)).toBeLessThan(0.002);
  });
  it('gives the fundamental the strength that the note says, as in a reed', () => {
    const reed = ready(left, new Float32Array(left.length), R, {
        vibrato: [], // and nothing trembles
        tones: says.tones.map((t) => ({ ...t, first: 0.1 })),
      }),
      x = dry([[0.5, 1.5, 69, 0.7, '', 0]], 2.5, R, reed, undefined, false);
    expect(rms(x, 0.7, 1.2) / rms(play([[0.5, 1.5, 69, 0.7, '', 0]], 2.5), 0.7, 1.2)).toBeLessThan(0.5);
    expect(hz(x, 0.7, 1.2) / 880).toBeCloseTo(1, 1);
  });
  it('does not slide from one note to the next', () => {
    // An octave, slurred: if the pitch went through the notes between, there would be a sixth on the way
    const x = play([A, [1, 1.5, 81, 0.7, 's', 1]], 3);
    const heard = (f: number, a: number, b: number) => {
      let c = 0,
        s = 0;
      for (let i = Math.round(a * R); i < b * R; i++) {
        const w = Math.sin((Math.PI * (i - a * R)) / ((b - a) * R)) ** 2;
        c += w * x[i] * Math.cos((2 * Math.PI * f * i) / R);
        s += w * x[i] * Math.sin((2 * Math.PI * f * i) / R);
      }
      return Math.hypot(c, s);
    };
    expect(heard(660, 0.985, 1.015)).toBeLessThan(0.35 * heard(440, 0.8, 0.83));
  });
  it('is as strong as it is asked to be, has no clicks and always sounds alike', () => {
    const loud = (v: number) =>
      rms(
        play(
          [
            [0.5, 1, 69, v, '', 0],
            [1, 1.5, 69, 0.7, '', 1],
            [1.5, 2, 69, 0.7, '', 2],
          ],
          3,
        ),
        0.65,
        0.85,
      );
    expect(loud(1) / loud(0.7)).toBeGreaterThan(1.3);
    const l = Array.from({ length: 40 }, (_, i): Phrased => [
        0.2 + i * 0.1,
        0.3 + i * 0.1,
        62 + ((i * 7) % 24),
        0.7,
        i % 3 ? 's' : '',
        i / 4,
      ]),
      x = dry(l, 6, R, pack),
      y = dry(l, 6, R, pack);
    expect(x).toEqual(y);
    let jump = 0;
    for (let i = 0; i + 3 < x.length; i++)
      jump = Math.max(jump, Math.abs(x[i + 3] - 3 * x[i + 2] + 3 * x[i + 1] - x[i]));
    expect(jump).toBeLessThan(0.02);
    expect(dry([], 1, R, pack)).toEqual(new Float32Array(R));
  });
});
