import type { Page, Part } from './page';
import { picture } from './page';

/**
 * Paper that has been torn. Of each piece there is a picture that says where there is paper, where the printed side of it ends and the white core
 * shows, and where there is ink: the room (gl.ts) gives it its colour and its light, and `painted` does it for where there is none.
 */
export type Dice = () => number;
/** The same numbers for the same seed, so that the two sides of a tear fit */
export const seeded = (seed: number): Dice => {
  let a = (seed * 2654435761) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), a | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
/** A line that wanders between −1 and 1 */
function wander(seed: number) {
  const r = seeded(seed),
    v = Array.from({ length: 256 }, () => r() * 2 - 1);
  return (x: number) => {
    const i = Math.floor(x),
      f = x - i,
      u = f * f * (3 - 2 * f);
    return v[i & 255] * (1 - u) + v[(i + 1) & 255] * u;
  };
}
/** How far a tear is from a straight line: slow waves, bites, and fibres */
function tear(seed: number) {
  const a = wander(seed),
    b = wander(seed + 7),
    c = wander(seed + 13);
  return (x: number) => a(x * 0.35) * 0.62 + b(x * 1.7) * 0.28 + c(x * 6.3) * 0.13;
}
interface Outline {
  /** the four seeds: 0 is an edge that was not torn */ seeds: [number, number, number, number];
  w: number;
  h: number;
  /** how far along its line it begins: above and below it, the tears are those of the whole page */ along: number;
  /** half of what a tear moves */ amp: number;
}
/** Round the piece. `lip`: how much of the core is seen beyond the print */
function round(c: CanvasRenderingContext2D, { seeds, w, h, along, amp }: Outline, lip: number) {
  const [t, r, b, l] = seeds.map((s) => (s ? tear(s) : null)),
    core = seeds.map((s) => wander(s + 29)),
    step = Math.max(1.5, amp * 0.32),
    unit = amp * 5,
    more = (k: number, x: number) => lip * (0.75 + 0.75 * core[k](x / unit)),
    at = (f: ((x: number) => number) | null, x: number) => (f ? f(x / unit) * amp : 0);
  let first = true;
  const to = (x: number, y: number) => {
    if (first) c.moveTo(x, y);
    else c.lineTo(x, y);
    first = false;
  };
  for (let x = 0; x < w; x += step) to(x, at(t, x + along) - (t ? more(0, x) : 0));
  for (let y = 0; y < h; y += step) to(w + at(r, y) + (r ? more(1, y) : 0), y);
  for (let x = w; x > 0; x -= step) to(x, h + at(b, x + along) + (b ? more(2, x) : 0));
  for (let y = h; y > 0; y -= step) to(at(l, y) - (l ? more(3, y) : 0), y);
  c.closePath();
}

export interface Cut {
  /** red: ink; green: paper; blue: its printed side */ mask: HTMLCanvasElement;
  /** its shape in a few pixels, blurred: near the floor in red, and far from it in green */ shade: HTMLCanvasElement;
  /** size of the piece, and what is left around it, in pixels of the screen */ w: number;
  h: number;
  pad: number;
  seed: number;
}
const canvas = (w: number, h: number) => {
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.ceil(w));
  c.height = Math.max(1, Math.ceil(h));
  return c;
};
/** `w`, `h` in pixels of the screen, `k` of the picture in each of them; `space`, from one line of the staff to the next */
export function cut(
  o: { w: number; h: number; seeds: Outline['seeds']; along?: number; space: number; seed: number },
  k: number,
  print?: (c: CanvasRenderingContext2D) => void,
): Cut {
  const { w, h, space } = o,
    pad = Math.ceil(space * 1.1),
    W = w + 2 * pad,
    H = h + 2 * pad,
    mask = canvas(W * k, H * k),
    c = mask.getContext('2d')!,
    shape: Outline = { seeds: o.seeds, w, h, along: o.along ?? 0, amp: space * 0.42 };
  c.fillStyle = '#000';
  c.fillRect(0, 0, mask.width, mask.height);
  c.globalCompositeOperation = 'lighter';
  c.setTransform(mask.width / W, 0, 0, mask.height / H, 0, 0);
  c.translate(pad, pad);
  c.fillStyle = '#0f0';
  c.beginPath();
  round(c, shape, space * 0.2);
  c.fill();
  c.fillStyle = '#00f';
  c.beginPath();
  round(c, shape, 0);
  c.fill();
  c.clip();
  print?.(c);
  return { mask, shade: shade(o, shape, W, H, pad), w, h, pad, seed: o.seed };
}
const DIM = 6;
/** How far a shadow reaches around its paper, in pixels of the screen */
export const REACH = 42;
function shade(o: { space: number }, shape: Outline, W: number, H: number, pad: number) {
  const R = REACH,
    s = canvas((W + 2 * R) / DIM, (H + 2 * R) / DIM),
    c = s.getContext('2d')!;
  c.fillStyle = '#000';
  c.fillRect(0, 0, s.width, s.height);
  c.globalCompositeOperation = 'lighter';
  // Only the shadow of the shape falls inside of the picture. Its blur is in pixels of the canvas, whatever the scale.
  const FAR = 4000;
  for (const [colour, blur] of [
    ['#f00', 5],
    ['#0f0', 26],
  ] as const) {
    c.save();
    c.shadowColor = colour;
    c.shadowBlur = blur / DIM;
    c.shadowOffsetX = FAR;
    c.setTransform(s.width / (W + 2 * R), 0, 0, s.height / (H + 2 * R), -FAR, 0);
    c.translate(R + pad, R + pad);
    c.fillStyle = '#fff';
    c.beginPath();
    round(c, shape, o.space * 0.2);
    c.fill();
    c.restore();
  }
  return s;
}

/** The seeds of the edges of a piece of a page: a tear is the same seen from both sides */
export function edges(p: Part, salt = 0): Outline['seeds'] {
  const [t, r, b, l] = p.edges,
    row = p.row * 40 + salt * 5000 + 100;
  return [t ? row : 0, r ? row + p.col + 11 : 0, b ? row + 40 : 0, l ? row + p.col + 10 : 0];
}
/** Pieces of a page, as pictures. The lines of music are drawn when the first piece of each is asked for, and kept while there is something to cut. */
export class Scissors {
  private lines = new Map<number, Promise<HTMLImageElement>>();
  constructor(
    readonly page: Page,
    /** pixels of the screen in a unit */ readonly f: number,
    /** of the picture in one of the screen */ readonly k: number,
    private salt = 0,
    private ink = '#f00',
  ) {}
  line(r: number) {
    let p = this.lines.get(r);
    if (!p) this.lines.set(r, (p = picture(this.page.rows[r], this.ink, this.f * this.k)));
    return p;
  }
  private async from(row: number, x: number, w: number, h: number, seeds: Outline['seeds'], seed: number) {
    const i = await this.line(row),
      { f, k } = this,
      r = f * k,
      // Past the edges too: the tear goes in and out of its line
      over = SPACE_AROUND;
    return cut({ w: w * f, h: h * f, seeds, along: x * f, space: 180 * f, seed }, k, (c) => {
      const from = Math.max(0, x - over),
        wide = Math.min(i.width / r - from, x + w + over - from);
      c.drawImage(i, from * r, 0, wide * r, h * r, (from - x) * f, 0, wide * f, h * f);
    });
  }
  piece(i: number): Promise<Cut> {
    const p = this.page.parts[i];
    return this.from(p.row, p.x, p.w, p.h, edges(p, this.salt), i + 1 + this.salt * 97);
  }
  /** The clef and the key of a line */
  strip(r: number): Promise<Cut> {
    const s = this.page.rows[r],
      row = r * 40 + this.salt * 5000 + 100;
    return this.from(
      r,
      0,
      s.strip,
      s.h,
      [row, row + 10, r < this.page.rows.length - 1 ? row + 40 : 0, 0],
      500 + r,
    );
  }
}
const SPACE_AROUND = 90;

const INK = '#231a14',
  CORE = '#fffaf0';
/** The same piece with its colours, for a canvas like any other */
export function painted(c: Cut, paper: CanvasPattern | string, ink = INK): HTMLCanvasElement {
  const { width: w, height: h } = c.mask,
    m = c.mask.getContext('2d')!.getImageData(0, 0, w, h),
    out = canvas(w, h),
    g = out.getContext('2d')!,
    layer = (put: (d: Uint8ClampedArray, i: number) => number) => {
      const l = canvas(w, h),
        x = l.getContext('2d')!,
        d = x.createImageData(w, h);
      for (let i = 0; i < d.data.length; i += 4) d.data[i + 3] = put(m.data, i);
      x.putImageData(d, 0, 0);
      x.globalCompositeOperation = 'source-in';
      return { l, x };
    },
    core = layer((d, i) => d[i + 1]),
    print = layer((d, i) => d[i + 2]),
    notes = layer((d, i) => d[i] * 0.94);
  for (const [{ l, x }, style] of [
    [core, CORE],
    [print, paper],
    [notes, ink],
  ] as const) {
    x.fillStyle = style;
    x.translate(-c.seed * 131, -c.seed * 57);
    x.fillRect(c.seed * 131, c.seed * 57, w, h);
    g.drawImage(l, 0, 0);
  }
  return out;
}
