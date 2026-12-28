import type { PieceCard } from '../../core/types';
import { layoutScore, loadScore } from '../../score/client';
import { bare, places } from '../../score/torn';
import { openPage } from '../wind/page';

/** A whole work written on one line, for the roll of paper over the road (Roll.vue). It is engraved in stretches, one after another, so that only the ones in sight are drawn. In the units of the engraver. */
export interface Stretch {
  svg: string;
  w: number;
  h: number;
  /** its first line of the staff */ staff: number;
  /** where its lines begin */ lead: number;
  /** where its music begins and ends in the drawing: before it, the clef and the key */ from: number;
  to: number;
  /** where its music begins on the roll */ at: number;
}
export interface Head {
  /** when it sounds, in quarters */ q: number;
  id: string;
  /** on the roll */ x: number;
  /** under the first line of the staff */ y: number;
}
export interface Line {
  stretches: Stretch[];
  heads: Head[];
  /** where the time is: [quarters, place on the roll] */ way: [q: number, x: number][];
  /** the first beat of each bar, in quarters */ bars: number[];
  long: number;
  /** room that is needed over the staff, and from its first line down */ over: number;
  under: number;
}
/** So long, more or less, is each stretch */
const EACH = 9000,
  FIVE = 720,
  STEM = 660;
export async function engrave(card: PieceCard, score: ArrayBuffer, beat: number): Promise<Line> {
  const o = await openPage(card, score, beat),
    cuts = [0];
  let long = 0;
  o.wide.forEach((w, i) => {
    if (long > EACH) {
      cuts.push(i);
      long = 0;
    }
    long += w;
  });
  const p = await loadScore({
      data: new TextEncoder().encode(bare(o.xml, cuts)).buffer as ArrayBuffer,
      transpose: '',
      beat,
    }),
    { systems } = await layoutScore({ width: 24_000, zoom: 1, written: 'loose' });
  const stretches: Stretch[] = [],
    heads = new Map<string, { x: number; y: number }>(),
    starts = new Map<string, number>();
  let at = 0;
  for (const svg of systems) {
    const d = places(svg),
      bars = [...d.bars.values()];
    if (!bars.length) continue;
    const { lead, from } = opening(svg, bars[0][0]),
      to = bars[bars.length - 1][1];
    // A duet has two staffs: only the first one is played, and is seen
    const mine = upper(svg);
    for (const [id, [x, y]] of d.notes)
      if (mine.has(id)) heads.set(id, { x: at + x + HALF - from, y: y - d.top });
    for (const [id, [x]] of d.bars) starts.set(id, at + x - from);
    stretches.push({ svg: exact(svg, d.w, d.h), w: d.w, h: d.h, staff: d.top, lead, from, to, at });
    at += to - from;
  }
  const l: Head[] = [],
    way: [number, number][] = [],
    // Bars in which nothing is played go by too
    rests = p.bars.flatMap((b, i): [number, number][] =>
      starts.has(b.id) && i ? [[b.q, starts.get(b.id)!]] : [],
    );
  for (const e of p.events) {
    if (e.rest) continue;
    const id = e.ids.find((x) => heads.has(x));
    if (!id) continue;
    const h = heads.get(id)!;
    l.push({ q: e.q, id, ...h });
  }
  // Where a note is on the first beat, it is the one that says where that is
  const noted = new Set(l.map((h) => h.q)),
    all = [...rests.filter(([q]) => !noted.has(q)), ...l.map((h): [number, number] => [h.q, h.x])];
  for (const [q, x] of [[0, 0] as [number, number], ...all].sort((a, b) => a[0] - b[0]))
    if (!way.length || (q > way[way.length - 1][0] + 1e-6 && x > way[way.length - 1][1])) way.push([q, x]);
  way.push([p.end, at]);
  const ys = l.map((h) => h.y),
    // Notes under the middle have their stem upwards
    over = Math.max(280, ...ys.map((y) => (y >= FIVE / 2 ? STEM : 120) - y)),
    under = Math.max(FIVE + 200, ...ys.map((y) => y + (y < FIVE / 2 ? STEM : 130)));
  return { stretches, heads: l, way, bars: p.bars.map((b) => b.q), long: at, over, under };
}
/** The engraver rounds the size of the page, and the drawing would be moved some pixels to fit in it */
const exact = (svg: string, w: number, h: number) =>
  svg.replace(/^<svg viewBox="0 0 [\d.]+ [\d.]+"/, `<svg viewBox="0 0 ${w / 25} ${h / 25}"`);
/** Where the lines begin, and where the music does: after the clef, the key and the time, whole */
function opening(svg: string, first: number): { lead: number; from: number } {
  const dx = +(/class="page-margin" transform="translate\(([-\d.]+),/.exec(svg)?.[1] ?? 0),
    bar = svg.split(/(?=<g id="[^"]+" class="measure\b)/)[1] ?? '',
    layer = bar.search(/class="layer\b/),
    signs = [...bar.slice(0, Math.max(0, layer)).matchAll(/translate\(([-\d.]+), [-\d.]+\)/g)].map(
      (m) => +m[1] + dx + 330,
    );
  // The first system may begin further in
  const line = +(/class="staff\b[^"]*"[^>]*>\s*<path d="M([-\d.]+)/.exec(bar)?.[1] ?? 0);
  return { lead: dx + line, from: Math.max(first, ...signs) };
}
/** half of the head of a note */
const HALF = 118;
/** The notes of the first staff */
function upper(svg: string): Set<string> {
  const out = new Set<string>();
  for (const bar of svg.split(/(?=<g id="[^"]+" class="measure\b)/).slice(1)) {
    const staff = bar.split(/(?=<g id="[^"]+" class="staff\b)/)[1] ?? '';
    for (const m of staff.matchAll(/<g id="([^"]+)" class="note\b/g)) out.add(m[1]);
  }
  return out;
}
