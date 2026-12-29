import { describe, expect, it } from 'vitest';
import {
  Breath,
  HeldNote,
  wanted,
  countedLine,
  doingOf,
  DOING,
  lineNames,
  rhythmLine,
  Search,
  soundLine,
  barred,
  lacking,
  lightAt,
  lightName,
  lightsAlong,
  lightsOf,
  lineOf,
  refused,
} from '../src/core/doing';
import { hands } from '../src/core/hands';
import { KEYBOARD } from '../src/core/keyboard';
import { closed } from '../src/audio/voice';
import SCHEMA from '../src/core/schemas/teacher.json';
import type { Part, Position } from '../src/core/teachers';

const keys = KEYBOARD.positions!,
  goal = (midi: number, press = [`k${midi}`]) => ({ midi, parts: press, half: [] as string[] }),
  holes: Position[] = [
    { notes: [83], press: ['t', '1'] },
    { notes: [81], press: ['t', '1', '2'] },
    { notes: [79], press: ['t', '1', '2', '3'] },
    { notes: [88], press: ['1', '2'], half: ['t'] },
  ];

describe('what is done in a lesson', () => {
  it('is the same as in the format', () => {
    const step = SCHEMA.properties.lessons.items.properties.steps.items.properties;
    expect(
      Object.keys(step).filter((k) => !['says', 'id', 'part', 'picture', 'hands', 'help'].includes(k)),
    ).toEqual([...DOING]);
    expect(doingOf({ says: 'x' })).toBeUndefined();
    expect(doingOf({ says: 'x', blow: { seconds: 2 } })).toBe('blow');
  });
  it('counts a bar in its lights', () => {
    expect(lightsOf([6, 8])).toEqual({ n: 6, unit: 0.5, by: 3 });
    expect(lightsOf([3, 4], true)).toEqual({ n: 6, unit: 0.5, by: 2 });
    expect(lightsOf([4, 4])).toEqual({ n: 4, unit: 1, by: 1 });
    expect(lightsOf([6, 4], true)).toEqual({ n: 6, unit: 1, by: 3 });
    // Five quavers: three and two, or two and three
    expect(lightsOf([5, 8], false, [1.5, 1]).beats).toEqual([0, 3]);
    expect(lightsOf([5, 8], false, [1, 1.5]).beats).toEqual([0, 2]);
    expect(lightsOf([6, 8], false, [1]).beats).toBeUndefined();
    expect(countedLine({ music: 'C5:1.5 C5 | C5:2.5', meter: [5, 8], groups: [1.5, 1] }).strong).toEqual([
      0, 3,
    ]);
    // The meter changes in the second bar, after a bar that is counted and an upbeat
    const along = lightsAlong({ music: 'G4 | C5 C5 | C5:1.5[6/8] C5:1.5', meter: [2, 4] });
    expect(along.map((x) => [x.at, x.i]).slice(0, 6)).toEqual([
      [-3, 0],
      [-2, 1],
      [-1, 0],
      [0, 1],
      [1, 0],
      [2, 1],
    ]);
    expect(along.slice(-6).map((x) => [x.at, x.i, x.of.by])).toEqual(
      [0, 1, 2, 3, 4, 5].map((i) => [3 + i / 2, i, 3]),
    );
    const six = lightsOf([6, 8]);
    expect([0, 0.5, 1.5, 2.9, 3, -0.5].map((q) => lightAt(six, q))).toEqual([0, 1, 3, 5, 0, 5]);
    expect(Array.from({ length: 6 }, (_, i) => lightName(lightsOf([3, 4], true), i)).join('')).toBe('1·2·3·');
    // What is missing from a bar that begins before its line
    expect(lacking({ music: 'D4:0.5 | G4 G4:0.5 A4 B4:0.5', meter: [6, 8] })).toBe(2.5);
    expect(lacking({ music: 'G4 G4:0.5 A4 B4:0.5', meter: [6, 8] })).toBe(0);
  });
  it('says why a figure cannot go there', () => {
    const six: [number, number] = [6, 8];
    expect(refused(six, 0, 1.5)).toBeNull();
    expect(refused(six, 0, 3)).toBeNull();
    expect(refused(six, 0.5, 1)).toBeNull();
    expect(refused(six, 1, 1)).toBe('beat');
    expect(refused(six, 0, 2)).toBe('beat');
    expect(refused(six, 2.5, 1)).toBe('room');
    expect(refused([3, 4], 0, 2)).toBeNull();
    // There is always a way on: whatever has been written, one of them fits
    const go = (at: number): boolean =>
      at > 3 - 1e-6 || [0.5, 1, 1.5, 3].filter((d) => !refused(six, at, d)).every((d) => go(at + d));
    expect(go(0)).toBe(true);
    for (let at = 0; at < 3; at += 0.5) expect(refused(six, at, 0.5)).toBeNull();
  });
  it('writes triplets, that are not mixed with halves in a beat', () => {
    const T = 1 / 3;
    expect(refused([2, 4], 0, T)).toBeNull();
    expect(refused([2, 4], T, 0.5)).toBe('beat');
    expect(refused([2, 4], 0.5, T)).toBe('beat');
    expect(refused([2, 4], T, 2 * T)).toBeNull();
    expect(refused([2, 4], 2 * T, 1)).toBe('beat');
    expect(barred([2, 4], [T, T, T, 1, 0.5, 0.5])).toEqual([
      [T, T, T, 1],
      [0.5, 0.5],
    ]);
    expect(lineOf([2, 4], [T, T, T, 1, 2 * T, T], ['G4', 'A4', 'B4', 'C5', 'G4', 'G4'])).toBe(
      'G4:0.5t A4:0.5t B4:0.5t C5:1 | G4:1t G4:0.5t',
    );
  });
  it('writes down what was put in the bars', () => {
    expect(barred([6, 8], [1, 0.5, 1.5, -0.5])).toEqual([[1, 0.5, 1.5], [-0.5]]);
    expect(lineOf([6, 8], [1, 0.5, 1.5, -0.5, 1], ['G4', 'A4', 'B4', 'C5'])).toBe(
      'G4:1 A4:0.5 B4:1.5 | r:0.5 C5:1',
    );
  });
  it('looks for keys one after another', () => {
    const s = new Search([goal(67), goal(69)], false, true, keys);
    expect(s.lit).toEqual(['k67']);
    expect(s.tap('k69')).toEqual({ ok: false, sound: 69 });
    expect(s.slips).toBe(1);
    expect(s.tap('k67')).toEqual({ ok: true, sound: 67 });
    expect([s.slips, s.lit]).toEqual([0, ['k69']]);
    s.tap('k69');
    expect([s.done, s.lit]).toEqual([true, []]);
  });
  it('or in any order, and touching one again is no mistake', () => {
    const s = new Search([goal(60), goal(72)], true, true, keys);
    expect(s.lit).toEqual(['k60', 'k72']);
    expect(s.tap('k72').ok).toBe(true);
    expect(s.tap('k72').ok).toBeNull();
    expect(s.tap('k60').ok).toBe(true);
    expect(s.done).toBe(true);
  });
  it('where a note has several fingers, all of them have to be in their place', () => {
    const s = new Search(
      [goal(81, ['t', '1', '2']), { midi: 88, parts: ['1', '2'], half: ['t'] }],
      false,
      false,
      holes,
    );
    expect(s.tap('t').ok).toBeNull();
    // One note on the way to another says nothing
    expect(s.tap('1').ok).toBeNull();
    expect(s.lit).toEqual(['2']);
    expect(s.tap('3').ok).toBe(false);
    expect(s.held.press).toEqual(['t', '1']); // the wrong one is not put
    // One that could be half covered stays as it is, and is not lost on touching it again
    expect(s.tap('t').ok).toBeNull();
    expect([s.held.press.includes('t'), s.lit]).toEqual([true, ['2']]);
    expect(s.tap('2')).toEqual({ ok: true, sound: 81 });
    s.held = { press: [], half: [] };
    s.tap('1');
    s.tap('2');
    expect(s.tap('t')).toEqual({ ok: null, more: true });
    expect(s.lit).toEqual(['t']);
    expect(s.tap('t').ok).toBe(true); // half covered, the second time it is touched
  });
  it('calls the notes as they are written', () => {
    expect(lineNames({ music: 'Ab4 r G#4 | D#5 Eb5' })).toEqual(['A♭', 'G♯', 'D♯', 'E♭']);
  });
  it('counts the air that holds, and forgives an instant', () => {
    const b = new Breath(1000, 2);
    for (let i = 0; i < 30; i++) b.hear(true, 30);
    b.hear(false, 90);
    expect(b.far).toBeCloseTo(0.9);
    expect(b.hear(true, 100)).toBe(true);
    b.hear(true, 500);
    b.hear(false, 300);
    expect([b.times, b.far, b.done]).toEqual([1, 0, false]);
    b.hear(true, 1000);
    expect(b.done).toBe(true);
  });
  it('draws a held note, and tells how it went', () => {
    const play = (shape: 'even' | 'grow' | 'fade' | 'swell' | null, f: (x: number) => number) => {
      const h = new HeldNote(shape);
      for (let i = 0; i <= 240; i++) h.add(i / 240, f(i / 240));
      return h;
    };
    expect(play('even', (x) => -30 + Math.sin(x * 90)).told).toBe('well');
    expect(play('even', (x) => -30 + 6 * Math.sin(x * 38)).told).toBe('waves');
    expect(play('even', (x) => -30 - 12 * x).told).toBe('falls');
    expect(play('even', (x) => -30 + 12 * x).told).toBe('rises');
    expect(play('grow', (x) => -34 + 10 * x).told).toBe('well');
    expect(play('grow', () => -30).told).toBe('flat');
    expect(play('fade', (x) => -24 - 10 * x).told).toBe('well');
    expect(play('swell', (x) => -34 + 20 * (0.5 - Math.abs(x - 0.5))).told).toBe('well');
    expect(play('swell', (x) => -34 + 10 * x).told).toBe('flat');
    expect(play(null, () => 5).told).toBe('well');
    expect([play(null, () => -30).told, play(null, () => 25).told]).toEqual(['low', 'high']);
    // It begins where what is asked for begins, whatever the loudness of the room
    const { drawn } = play('fade', () => -51);
    expect(drawn[120][1]).toBeCloseTo(wanted('fade', 0));
    // If it breaks, it begins again
    const h = play('even', () => -30);
    h.add(0, -20);
    expect(h.points.length).toBe(1);
  });
  it('reads a line of music, to be heard on an instrument that sounds elsewhere, and to be tapped', () => {
    expect(soundLine({ music: 'C4 r:0.5 G4:1.5 | F#4', bpm: 60 }, -12)).toEqual({
      bpm: 60,
      notes: [
        [0, 1, 72],
        [1.5, 1.5, 79],
        [3, 1, 78],
      ],
    });
    // The silence at the end is part of the music, and the lights go on until it is over
    expect(soundLine({ music: 'C4 C4 | C4 r' }).rest).toBe(1);
    expect(soundLine({ music: 'C4 r | C4 C4' }).rest).toBeUndefined();
    const r = rhythmLine({ music: 'C5:1.5 r:1.5', meter: [6, 8] });
    expect([r.beat, r.bars]).toEqual([1.5, [[{ d: 1.5 }, { d: 1.5, rest: true }]]]);
  });
});

it('ends a note where it is written, if it is counted', () => {
  const x = new Float32Array(3000).fill(1);
  closed(x, 1000, 1);
  expect([x[999], x[1090], x[2999]]).toEqual([1, 0, 0]);
  expect(x[1045]).toBeLessThan(0.3);
});

describe('the hands', () => {
  const parts = KEYBOARD.board!.parts,
    size = KEYBOARD.board!.size,
    tipOf = (f: { x: number; y: number; long: number; turn: number }) => [
      f.x + f.long * Math.sin((f.turn * Math.PI) / 180),
      f.y - f.long * Math.cos((f.turn * Math.PI) / 180),
    ],
    inside = (f: Parameters<typeof tipOf>[0], p: Part) => {
      const [x, y] = tipOf(f);
      return x > p.at[0] && x < p.at[0] + p.at[2] && y > p.at[1] && y < p.at[1] + p.at[3];
    };
  it('put each finger on its key, and one presses', () => {
    const rest = ['k60', 'k62', 'k64', 'k65', 'k67'],
      [h, ...more] = hands(size, parts, { right: rest }, ['k64']);
    expect(more).toEqual([]);
    rest.forEach((id, k) =>
      expect(
        inside(
          h.fingers[k],
          parts.find((p) => p.id === id)!,
        ),
      ).toBe(true),
    );
    expect(h.fingers.map((f) => f.on)).toEqual([false, false, true, false, false]);
    expect(h.fingers.map((f) => f.text).join('')).toBe('12345');
    // The left one is the other way round, and its thumb is at the right
    const l = hands(size, parts, { left: ['k67', 'k65', 'k64', 'k62', 'k60'] }, [])[0];
    expect(tipOf(l.fingers[0])[0]).toBeGreaterThan(tipOf(l.fingers[4])[0]);
    expect(l.fingers[0].x).toBeGreaterThan(l.fingers[1].x);
  });
  it('are not drawn on a keyboard if nobody says where they rest', () => {
    expect(hands(size, parts, undefined, ['k60'])).toEqual([]);
  });
  it('know their places by the finger of each hole, and hold from behind with the thumb that has none', () => {
    const at = (id: string, y: number, hand: 'left' | 'right', finger: Part['finger']): Part => ({
        id,
        at: [84, y, 32, 32],
        look: 'hole',
        hand,
        finger,
      }),
      tall: Part[] = [
        { ...at('t', 190, 'left', 'thumb'), at: [16, 190, 34, 34] },
        at('1', 204, 'left', 'index'),
        at('2', 252, 'left', 'middle'),
        at('3', 300, 'left', 'ring'),
        at('4', 358, 'right', 'index'),
        at('5', 406, 'right', 'middle'),
      ],
      [l, r] = hands([200, 600], tall, undefined, ['t', '1'], { left: ['0', '1', '2', '3', ''] });
    expect(l.fingers.map((f) => f.on)).toEqual([true, true, false, false, false]);
    expect(l.fingers.map((f) => f.text)).toEqual(['0', '1', '2', '3', '']);
    expect([l.fingers[0].under, r.fingers[0].under, r.fingers[0].part]).toEqual([true, true, undefined]);
    // As it is seen from the front: the left hand comes from the right
    expect(l.fingers[1].x).toBeGreaterThan(116);
    expect(r.fingers[1].x).toBeLessThan(84);
  });
});

describe('the metronome under a tune', () => {
  const of = (music: string, meter?: [number, number]) => {
    const { ticks, bar, count } = countedLine({ music, meter, bpm: 60 });
    return [ticks, bar, count];
  };
  it('goes by the beats that are felt, after a bar of it alone', () => {
    expect(of('C5 C5 C5 C5 | C5:4')).toEqual([1, 4, 4]);
    expect(of('C5 C5:0.5 C5 C5:0.5 | C5:3', [6, 8])).toEqual([1.5, 2, 2]);
    expect(of('C5 C5 C5 | C5:3', [3, 4])).toEqual([1, 3, 3]);
  });
  it('counts what a pick-up lacks, so that the strong one falls on the bar', () => {
    expect(of('G4 | C5 C5 C5 C5 | C5:3')).toEqual([1, 4, 7]);
    expect(of('G4 | C5 C5 C5 | C5:2', [3, 4])).toEqual([1, 3, 5]);
  });
  it('is not there where it would go wrong', () => {
    expect(of('G4:0.5 | C5:3 | C5:3', [6, 8])).toEqual([undefined, undefined, undefined]);
    expect(of('C5 C5 | C5 C5 C5 C5 C5 | C5')).toEqual([undefined, undefined, undefined]);
  });
});
