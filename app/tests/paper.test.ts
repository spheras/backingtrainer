import { expect, test } from 'vitest';
import { moved, picture, reach, segments, type Op } from '../src/score/flat';
import { share, usual } from '../src/score/paper';
import { pdf } from '../src/score/pdf';

test('all the commands of a drawing end up as lines and curves', () => {
  expect(segments('M1 2l3 4h-1v2H0V0Z')).toEqual([
    ['M', 1, 2],
    ['L', 4, 6],
    ['L', 3, 6],
    ['L', 3, 8],
    ['L', 0, 8],
    ['L', 0, 0],
    ['Z'],
  ]);
  // more numbers after a move are lines, also stuck together, and after closing one is back at the beginning
  expect(segments('m1-1 2.5.5z l1 1')).toEqual([['M', 1, -1], ['L', 3.5, -0.5], ['Z'], ['L', 2, 0]]);
  expect(segments('M0 0Q3 3 6 0')[1]).toEqual(['C', 2, 2, 4, 2, 6, 0]);
  expect(segments('M1 1c1 0 2 1 3 3', [2, 0, 0, -2, 10, 10])).toEqual([
    ['M', 12, 8],
    ['C', 14, 8, 16, 6, 18, 2],
  ]);
  expect(() => segments('M0 0A1 1 0 0 1 2 2')).toThrow();
});

test('lines of music are shared out in order, without going out of the paper', () => {
  for (const high of [500, 1100])
    for (const n of [1, 2, 7, 23, 60]) {
      const h = Array.from({ length: n }, (_, i) => 60 + ((i * 37) % 50)),
        l = share(h, high, 100);
      l.forEach((p, i) => {
        expect(p.y + h[i]).toBeLessThanOrEqual(high + 0.01);
        expect(p.y).toBeGreaterThanOrEqual(p.page ? 0 : 100);
        const b = l[i - 1];
        if (!b) return;
        if (b.page === p.page) expect(p.y).toBeGreaterThanOrEqual(b.y + h[i - 1] + 11.99);
        else expect([p.page, p.y]).toEqual([b.page + 1, 0]);
      });
    }
  // one line is not left alone on the last page
  const l = share([100, 100, 100, 100, 100], 460);
  expect(l.map((p) => p.page)).toEqual([0, 0, 0, 1, 1]);
  // and what does not fit anywhere has a page of its own
  expect(share([900, 50], 500).map((p) => p.page)).toEqual([0, 1]);
});
test('the paper is the one of the place', () => {
  expect(['es-ES', 'es', 'en-GB', 'en-US', 'es-MX'].map(usual)).toEqual([
    'A4',
    'A4',
    'A4',
    'Letter',
    'Letter',
  ]);
});

test('a PDF says where each of its objects is', async () => {
  const line: Op = {
      kind: 'line',
      d: segments('M10 20L30 40'),
      fill: null,
      stroke: 0,
      w: 1,
      round: true,
      dash: [],
    },
    ink: Op = {
      kind: 'ink',
      key: 'a',
      alpha: new Uint8Array(6).fill(255),
      cols: 3,
      rows: 2,
      grey: 90,
      url: '',
      x: 5,
      y: 50,
      w: 3,
      h: 2,
    };
  expect(reach([line, ink])).toEqual([20, 52]);
  expect(reach(moved([line, ink], 2, 0, 1))).toEqual([41, 105]);
  expect(picture([line], 100, 200, '<b>')).not.toContain('<b>');
  const page = { wide: 100, high: 200, ops: [line, ink, ink] },
    b = Buffer.from(
      await (await pdf([page, page], { title: 'Canción ♯ (1)', author: '' })).arrayBuffer(),
    ).toString('latin1'),
    at = +b.match(/startxref\n(\d+)/)![1],
    rows = [...b.slice(at).matchAll(/(\d{10}) 00000 n /g)];
  expect(b.slice(at, at + 4)).toBe('xref');
  rows.forEach((r, i) => expect(b.slice(+r[1]).startsWith(`${i + 1} 0 obj`)).toBe(true));
  expect(b.match(/\/Type\/Page\//g)).toHaveLength(2);
  expect(b).not.toMatch(/RGB| rg\n| RG\n/); // black and white
  expect(b.match(/\/SMask/g)).toHaveLength(1); // the same word is kept once
  for (const s of b.matchAll(/\/Length (\d+)>>\nstream\n/g))
    expect(b.slice(s.index + s[0].length + +s[1]).startsWith('\nendstream')).toBe(true);
});
