import { layoutScore, loadScore, type Parsed } from '../../score/client';
import { bare, inked, places, SPACE, type Drawn } from '../../score/torn';
import type { Scrap } from '../../core/wind';
import type { PieceCard } from '../../core/types';

/** The page that is torn: each line of music as it was engraved, and what part of it each piece is. In the units of the engraver (score/torn.ts). */
export interface Row {
  svg: string;
  y: number;
  h: number;
  /** the clef and the key, which stay in the folder */ strip: number;
}
export interface Part {
  row: number;
  /** its place in the row, from 0 */ col: number;
  x: number;
  y: number;
  w: number;
  h: number;
  edges: [top: boolean, right: boolean, bottom: boolean, left: boolean];
}
/** What sounds in a piece: the box of its notes, from 0 to 1 in the piece, from one quarter to another */
export interface Lit {
  q: number;
  end: number;
  box: [x: number, y: number, w: number, h: number];
}
export interface Page {
  w: number;
  h: number;
  cols: number;
  rows: Row[];
  parts: Part[];
  lit: Lit[][];
}
/** The scores of other people have this long to be drawn, in ms */
const LIMIT = 20_000,
  /** in pixels of the engraver, enough for any work in a single line */ ENDLESS = 24_000,
  /** which are these many units */ UNIT = 25,
  text = (b: ArrayBuffer) => new TextDecoder().decode(b),
  bytes = (s: string) => new TextEncoder().encode(s).buffer as ArrayBuffer;

export interface Opened {
  xml: string;
  parsed: Parsed;
  /** how wide each bar is by itself */ wide: number[];
}
/** The score as it comes, to know its bars and how much room each one asks for */
export async function openPage(card: PieceCard, score: ArrayBuffer, beat: number): Promise<Opened> {
  const xml = text(score),
    limit = card.library || card.imported ? LIMIT : 0,
    parsed = await loadScore({ data: bytes(bare(xml, [])), transpose: '', beat }, limit),
    { systems } = await layoutScore({ width: ENDLESS, zoom: 1, written: 'loose' }, limit),
    d = places(systems[0]);
  return { xml, parsed, wide: parsed.bars.map((b) => span(d, b.id)) };
}
const span = (d: Drawn, id: string) => {
  const b = d.bars.get(id);
  return b ? b[1] - b[0] : 0;
};
/** Clef and key, more or less */
const HEAD = 1500;
/** How many pieces go in a line, for the notes not to be smaller than `least` pixels from one line of the staff to the next */
export function columns(o: Opened, scraps: Scrap[], px: number, least: number): number {
  const l = scraps
      .map((s) => o.wide.slice(s.from, s.to + 1).reduce((a, x) => a + x, 0))
      .sort((a, b) => a - b),
    each = l[Math.floor(l.length * 0.7)] || 1;
  return Math.max(1, Math.min(6, scraps.length, Math.floor(((px / least) * SPACE - HEAD) / each)));
}

export async function layPage(o: Opened, scraps: Scrap[], cols: number): Promise<Page> {
  const lines = scraps.filter((s) => s.i % cols === 0),
    rowOf = lines.map((_, r) => scraps.slice(r * cols, (r + 1) * cols)),
    natural = rowOf.map((l) =>
      l.reduce((a, s) => a + o.wide.slice(s.from, s.to + 1).reduce((x, y) => x + y, 0), HEAD),
    ),
    // The widest line is pressed a little rather than leaving the others with holes
    full = Math.max(...natural) * 0.97,
    data = bytes(
      bare(
        o.xml,
        lines.map((s) => s.from),
      ),
    ),
    p = await loadScore({ data, transpose: '', beat: o.parsed.bars[0]?.beats[1] ?? 0 }),
    { systems } = await layoutScore({ width: full / UNIT, zoom: 1, written: 'full' });
  let y = 0;
  const drawn = systems.map(places),
    w = Math.max(...drawn.map((d) => Math.max(...[...d.bars.values()].map((b) => b[1])))),
    rows: Row[] = [],
    parts: Part[] = [];
  rowOf.forEach((l, r) => {
    const d = drawn[r];
    l.forEach((s, c) => {
      const x0 = d.bars.get(p.bars[s.from].id)![0] + (c ? CUT : 0),
        x1 = d.bars.get(p.bars[s.to].id)![1] + (c < l.length - 1 ? CUT : 60);
      parts.push({
        row: r,
        col: c,
        x: x0,
        y,
        w: x1 - x0,
        h: d.h,
        edges: [true, c < l.length - 1 || l.length < cols, r < rowOf.length - 1, true],
      });
      if (!c) rows.push({ svg: systems[r], y, h: d.h, strip: x0 });
    });
    y += d.h;
  });
  const lit = scraps.map((s, i) => {
    const part = parts[i],
      d = drawn[part.row];
    return p.events
      .filter((e) => !e.rest && e.q >= s.q - 1e-3 && e.q < s.end - 1e-3)
      .flatMap((e): Lit[] => {
        const at = e.ids.map((id) => d.notes.get(id)).find((x) => x);
        return at
          ? [
              {
                q: e.q,
                end: e.end,
                box: [
                  (at[0] - 24 - part.x) / part.w,
                  (at[1] - 104) / part.h,
                  (HEADS + 48) / part.w,
                  208 / part.h,
                ],
              },
            ]
          : [];
      });
  });
  return { w: w + 120, h: y, cols, rows, parts, lit };
}
/** The tear goes a little after the bar line, which stays with the bar that it closes */
const CUT = 46,
  /** how wide the head of a note is */ HEADS = 236;

/** One line of music as a picture, at so many pixels a unit */
export async function picture(row: Row, ink: string, k: number): Promise<HTMLImageElement> {
  const d = places(row.svg),
    i = new Image(),
    url = URL.createObjectURL(new Blob([inked(row.svg, d.w * k, d.h * k, ink)], { type: 'image/svg+xml' }));
  try {
    i.src = url;
    await new Promise((ok, no) => {
      i.onload = ok;
      i.onerror = no;
    });
    await i.decode?.().catch(() => {});
    return i;
  } finally {
    URL.revokeObjectURL(url);
  }
}
