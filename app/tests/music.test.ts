import { describe, expect, it } from 'vitest';
import { lacking } from '../src/core/doing';
import { bars, performed, road } from '../src/core/music';
import { engrave } from '../src/core/snippet';

const way = (s: string) =>
  road(bars(s))
    .map((i) => 'ABCDEFGH'[i])
    .join('');
describe('music as it is typed in a lesson', () => {
  it('has what is written round a note', () => {
    const [[a, b]] = bars('G4:0.5([p,<,w=a_tempo] F#5:1.5~)[acci=G5,key-2,3/4]');
    expect(a).toMatchObject({ n: 'G4', d: 0.5, slur: '(', marks: ['p', '<'], words: 'a tempo' });
    expect(b).toMatchObject({
      d: 1.5,
      tie: true,
      slur: ')',
      grace: { kind: 'acci', n: 'G5' },
      key: -2,
      meter: [3, 4],
    });
    expect(() => bars('H4')).toThrow();
  });
  it('is played in the order that its signs say', () => {
    expect(way('C4 | D4 | E4')).toBe('ABC');
    expect(way('C4 | D4[back] | E4')).toBe('ABABC');
    expect(way('C4 | D4[open] | E4[back] | F4')).toBe('ABCBCD');
    expect(way('C4 | D4[1st,back] | E4[2nd] | F4')).toBe('ABACD');
    expect(way('C4 | D4[fine] | E4 | F4[dc]')).toBe('ABCDAB');
    expect(way('C4 | D4[segno] | E4[fine] | F4[ds]')).toBe('ABCDBC');
    expect(way('C4 | D4[tocoda] | E4[dc] | F4[coda]')).toBe('ABCABD');
    expect(way('C4[back] | D4[back,fine] | E4[back] | F4[dc]')).toBe('AABBCCDAB');
  });
  it('sounds as it is written', () => {
    const s = performed(bars('C4 C4[f] | C4:2~ | C4:2 | D4:0.5( E4:0.5)'));
    expect(s.notes.map((n) => n.slice(0, 2))).toEqual([
      [0, 1],
      [1, 1],
      [2, 4],
      [6, 0.5],
      [6.5, 0.5],
    ]);
    expect(s.played!.map((n) => n[4])).toEqual(['', '', '', '', 's']);
    expect(s.played![1][3]).toBeGreaterThan(s.played![0][3]);
    expect(performed(bars('C4 D4')).played).toBeUndefined();
    expect(performed(bars('C4 | D4[back]')).heads).toEqual([0, 1, 0, 1]);
    const grows = performed(bars('C4[p,<] C4 C4 C4[f]')).played!.map((n) => n[3]);
    expect([...grows].sort((a, b) => a - b)).toEqual(grows);
    const trill = performed(bars('B4:2[trill]')).played!;
    expect(trill.length).toBeGreaterThan(8);
    expect(trill.reduce((a, n) => a + n[1], 0)).toBeCloseTo(2);
    expect(performed(bars('C5[appo=D5]')).played!.map((n) => [n[1], n[2]])).toEqual([
      [0.5, 74],
      [0.5, 72],
    ]);
  });
  it('is engraved with all of it', () => {
    const xml = engrave({
      bars: bars(
        'D4[open,mf] | E4:3[<] r[=] | r:4[segno] | G4:0.5([staccato] A4:0.5)[1st,back] | F4:2[2nd,key1,fermata] G4:2[tocoda]',
      ),
      meter: [4, 4],
      upbeat: true,
    });
    for (const x of [
      'repeat direction="forward"',
      'repeat direction="backward"',
      'ending number="1"',
      'ending number="2"',
      '<mf/>',
      'wedge type="crescendo"',
      'wedge type="stop"',
      '<segno/>',
      'measure="yes"',
      'slur type="stop"',
      '<staccato/>',
      '<fifths>1</fifths>',
      '<fermata/>',
      'To Coda',
      'implicit="yes"',
    ])
      expect(xml).toContain(x);
    expect(xml).not.toMatch(/undefined|NaN/);
    expect(lacking({ music: 'D4 | G4:4', meter: [4, 4] })).toBe(3);
  });
});
