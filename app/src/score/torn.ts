/**
 * A page that is going to be torn (core/wind.ts, ui/wind). The score is engraved like any other, but with its lines broken where the game says, and here is
 * where everything has come to be, read in the drawing itself: it is not in the page yet, so it cannot be measured there.
 */

/** Only the music: no words, no dynamics, no lyrics, which take up the room of the notes. `lines`: the bars where a line of music begins. */
export function bare(xml: string, lines: number[]): string {
  const at = new Set(lines);
  let i = 0;
  return xml
    .replace(/<(direction|harmony|lyric|print)\b(?:[^>]*\/>|[^>]*>[^]*?<\/\1>)/g, '')
    .replace(/<measure\b[^>]*>/g, (m) => (at.has(i++) && i > 1 ? `${m}<print new-page="yes"/>` : m));
}

/** In the units of the engraver: 180 between two lines of the staff */
export const SPACE = 180;
export interface Drawn {
  w: number;
  h: number;
  /** the first line of the staff */ top: number;
  /** where each bar begins and ends, by its id. The first one of a line begins after its clef and its key. */ bars: Map<
    string,
    [x: number, end: number]
  >;
  /** the head of each note, by its id */ notes: Map<string, [x: number, y: number]>;
}
const HEAD = 230;
/** Where everything is in one line of music, as Verovio draws it */
export function places(svg: string): Drawn {
  const [w, h] = /definition-scale"[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(svg)!.slice(1).map(Number),
    [dx, dy] = /class="page-margin" transform="translate\(([-\d.]+), ([-\d.]+)\)"/
      .exec(svg)!
      .slice(1)
      .map(Number),
    parts = svg.split(/(?=<g id="[^"]+" class="measure\b)/).slice(1),
    out: Drawn = { w, h, top: 0, bars: new Map(), notes: new Map() };
  parts.forEach((s, i) => {
    const id = /^<g id="([^"]+)"/.exec(s)![1],
      line = /class="staff\b[^"]*"[^>]*>\s*<path d="M([-\d.]+) ([-\d.]+) L([-\d.]+)/.exec(s);
    if (!line) return;
    let x = +line[1] + dx;
    if (!i) {
      out.top = +line[2] + dy;
      const layer = s.search(/class="layer\b/),
        xs = (t: string) => [...t.matchAll(/translate\(([-\d.]+), [-\d.]+\)/g)].map((m) => +m[1] + dx),
        head = Math.max(x, ...xs(layer < 0 ? '' : s.slice(0, layer)).map((v) => v + HEAD)),
        first = Math.min(...xs(s.slice(layer)), +line[3] + dx) - 0.6 * SPACE;
      x = first > head ? first : (first + head) / 2 || head;
    }
    out.bars.set(id, [x, +line[3] + dx]);
  });
  for (const m of svg.matchAll(
    /<g id="([^"]+)" class="note\b[^"]*"[^>]*>\s*<g[^>]*class="notehead\b[^>]*>\s*<use [^>]*translate\(([-\d.]+), ([-\d.]+)\)/g,
  ))
    out.notes.set(m[1], [+m[2] + dx, +m[3] + dy]);
  return out;
}

/** The drawing as a picture of a size and a colour, to be put on a canvas */
export function inked(svg: string, wide: number, high: number, ink: string): string {
  return svg
    .replace(/^<svg /, `<svg width="${Math.round(wide)}" height="${Math.round(high)}" fill="${ink}" `)
    .replace('color="black"', `color="${ink}"`)
    .replace('</style>', 'g.mNum{display:none}</style>');
}
