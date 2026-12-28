/** A drawing taken out of the page: lines and curves, and the words as ink, all in black and white, in the units of whoever asks. From here it goes to a PDF (score/pdf.ts) or to the printer. */
export type Seg = ['M' | 'L', number, number] | ['C', number, number, number, number, number, number] | ['Z'];
/** From 0, which is black, to 255 */
export type Grey = number;
export interface Line {
  kind: 'line';
  d: Seg[];
  fill: Grey | null;
  stroke: Grey | null;
  /** width of the stroke */ w: number;
  round: boolean;
  dash: number[];
}
export interface Ink {
  kind: 'ink';
  /** the same word twice is the same ink */ key: string;
  /** how much ink there is at each dot, 0..255 */ alpha: Uint8Array;
  cols: number;
  rows: number;
  grey: Grey;
  /** of a picture, the grey of each dot */ tones?: Uint8Array;
  url: string;
  x: number;
  y: number;
  w: number;
  h: number;
}
export type Op = Line | Ink;
type M = [a: number, b: number, c: number, d: number, e: number, f: number];

/** The commands of an SVG path that engravers and pencils use, all of them as lines and cubic curves */
export function segments(d: string, m: M = [1, 0, 0, 1, 0, 0]): Seg[] {
  const out: Seg[] = [],
    all = d.match(/[a-zA-Z]|-?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/g) ?? [],
    at = (x: number, y: number): [number, number] => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
  let i = 0,
    x = 0,
    y = 0,
    x0 = 0,
    y0 = 0,
    c = '';
  const n = () => Number(all[i++]);
  while (i < all.length) {
    if (/[a-zA-Z]/.test(all[i])) c = all[i++];
    const up = c.toUpperCase(),
      dx = c === up ? 0 : x,
      dy = c === up ? 0 : y;
    if (up === 'Z') {
      out.push(['Z']);
      x = x0;
      y = y0;
      continue;
    }
    if (up === 'M' || up === 'L') {
      x = n() + dx;
      y = n() + dy;
      out.push([up, ...at(x, y)]);
      if (up === 'M') {
        x0 = x;
        y0 = y;
        c = c === up ? 'L' : 'l'; // more numbers after a move are lines
      }
    } else if (up === 'H' || up === 'V') {
      if (up === 'H') x = n() + dx;
      else y = n() + dy;
      out.push(['L', ...at(x, y)]);
    } else if (up === 'Q') {
      const qx = n() + dx,
        qy = n() + dy,
        ex = n() + dx,
        ey = n() + dy;
      out.push([
        'C',
        ...at(x + (2 / 3) * (qx - x), y + (2 / 3) * (qy - y)),
        ...at(ex + (2 / 3) * (qx - ex), ey + (2 / 3) * (qy - ey)),
        ...at(ex, ey),
      ]);
      x = ex;
      y = ey;
    } else if (up === 'C') {
      const p = [n() + dx, n() + dy, n() + dx, n() + dy, n() + dx, n() + dy];
      out.push(['C', ...at(p[0], p[1]), ...at(p[2], p[3]), ...at(p[4], p[5])]);
      x = p[4];
      y = p[5];
    } else throw new Error(`The path command ${c} is not known`);
  }
  return out;
}
const oval = (cx: number, cy: number, rx: number, ry: number) => {
  const k = 0.5523,
    f = (...p: number[]) => p.map((v, i) => (i % 2 ? cy + v * ry : cx + v * rx)).join(' ');
  return `M${f(1, 0)}C${f(1, k, k, 1, 0, 1)}C${f(-k, 1, -1, k, -1, 0)}C${f(-1, -k, -k, -1, 0, -1)}C${f(k, -1, 1, -k, 1, 0)}Z`;
};
const luma = (r: number, g: number, b: number) => Math.round(0.299 * r + 0.587 * g + 0.114 * b);
/** What a colour is on a printer without colours; null, if it is not seen */
const greyOf = (s: string): Grey | null => {
  const l = s.match(/[\d.]+/g)?.map(Number);
  return s === 'none' || !l || l[3] === 0 ? null : luma(l[0], l[1], l[2]);
};
const num = (el: Element, a: string) => Number(el.getAttribute(a) ?? 0);

/** Dots of ink for each unit of the page: six hundred an inch on paper, when a unit is what a pixel is in ui/PrintSheet.vue */
const FINE = 6;
const inks = new Map<string, Pick<Ink, 'alpha' | 'cols' | 'rows' | 'url'> & { left: number; up: number }>();
function word(text: string, font: string, size: number, grey: Grey) {
  const key = `${text}/${font}/${size.toFixed(2)}/${grey}`,
    old = inks.get(key);
  if (old) return { key, ...old };
  const v = document.createElement('canvas'),
    c = v.getContext('2d', { willReadFrequently: true })!,
    set = () => (c.font = font.replace('$', `${(size * FINE).toFixed(2)}px`));
  set();
  const b = c.measureText(text),
    left = Math.ceil(b.actualBoundingBoxLeft) + 2,
    up = Math.ceil(b.actualBoundingBoxAscent) + 2;
  v.width = Math.max(1, left + Math.ceil(b.actualBoundingBoxRight) + 2);
  v.height = Math.max(1, up + Math.ceil(b.actualBoundingBoxDescent) + 2);
  set();
  c.fillStyle = `rgb(${grey},${grey},${grey})`;
  c.fillText(text, left, up);
  const px = c.getImageData(0, 0, v.width, v.height).data,
    alpha = new Uint8Array(v.width * v.height);
  for (let i = 0; i < alpha.length; i++) alpha[i] = px[i * 4 + 3];
  const made = { alpha, cols: v.width, rows: v.height, url: v.toDataURL(), left, up };
  inks.set(key, made);
  return { key, ...made };
}

const LETTERS = "'Gabarito Variable','Trebuchet MS',sans-serif";
export interface Said {
  size: number;
  /** of the letters, 400 by default */ weight?: number;
  grey?: Grey;
  /** where `x` is in the word */ from?: 'left' | 'middle' | 'right';
  /** it is made smaller to fit in this much */ most?: number;
}
let ruler: CanvasRenderingContext2D | null = null;
function long(text: string, size: number, weight: number) {
  ruler ??= document.createElement('canvas').getContext('2d')!;
  ruler.font = `${weight} 100px ${LETTERS}`;
  return (ruler.measureText(text).width * size) / 100;
}
/** Words that are not on the page, with their line at `y` */
export function write(text: string, x: number, y: number, how: Said): Ink {
  const { weight = 400, grey = 0, from = 'left', most = Infinity } = how,
    full = long(text, how.size, weight),
    size = how.size * Math.min(1, most / full),
    w = Math.min(full, most),
    { left, up, ...ink } = word(text, `${weight} $ ${LETTERS}`, size, grey);
  return {
    kind: 'ink',
    ...ink,
    grey,
    x: x - (from === 'left' ? 0 : from === 'right' ? w : w / 2) - left / FINE,
    y: y - up / FINE,
    w: ink.cols / FINE,
    h: ink.rows / FINE,
  };
}
/** A picture with its clear parts, this high */
export async function stamp(src: string, high: number): Promise<Ink> {
  const i = new Image();
  i.src = src;
  await i.decode();
  const rows = Math.min(i.naturalHeight, Math.round(high * FINE)),
    cols = Math.round((rows * i.naturalWidth) / i.naturalHeight),
    v = document.createElement('canvas');
  v.width = cols;
  v.height = rows;
  const c = v.getContext('2d')!;
  c.imageSmoothingQuality = 'high';
  c.drawImage(i, 0, 0, cols, rows);
  const px = c.getImageData(0, 0, cols, rows),
    alpha = new Uint8Array(cols * rows),
    tones = new Uint8Array(cols * rows);
  for (let k = 0, d = px.data; k < alpha.length; k++) {
    alpha[k] = d[k * 4 + 3];
    tones[k] = luma(d[k * 4], d[k * 4 + 1], d[k * 4 + 2]);
    d.fill(tones[k], k * 4, k * 4 + 3);
  }
  c.putImageData(px, 0, 0);
  const w = (high * cols) / rows;
  return {
    kind: 'ink',
    key: src,
    alpha,
    tones,
    cols,
    rows,
    grey: 0,
    url: v.toDataURL(),
    x: 0,
    y: 0,
    w,
    h: high,
  };
}
/** A paragraph, cut where the paper ends */
export function lines(text: string, wide: number, size: number): string[] {
  const out: string[] = [''];
  for (const w of text.split(/\s+/)) {
    const l = `${out[out.length - 1]} ${w}`.trim();
    if (long(l, size, 400) <= wide) out[out.length - 1] = l;
    else out.push(w);
  }
  return out.filter(Boolean);
}

/** What is drawn inside an element of the page, measured from its corner */
export function flat(root: Element): Op[] {
  const o = root.getBoundingClientRect(),
    out: Op[] = [],
    signs = new Map<string, { d: string; m: M }>();
  const place = (el: SVGGraphicsElement): M => {
    const m = el.getScreenCTM()!;
    return [m.a, m.b, m.c, m.d, m.e - o.left, m.f - o.top];
  };
  const times = (p: M, q: M): M => [
    p[0] * q[0] + p[2] * q[1],
    p[1] * q[0] + p[3] * q[1],
    p[0] * q[2] + p[2] * q[3],
    p[1] * q[2] + p[3] * q[3],
    p[0] * q[4] + p[2] * q[5] + p[4],
    p[1] * q[4] + p[3] * q[5] + p[5],
  ];
  for (const el of root.querySelectorAll<SVGGraphicsElement>(
    'path,use,polygon,polyline,ellipse,circle,rect,text',
  )) {
    if (el.closest('defs')) continue;
    const css = getComputedStyle(el);
    if (css.visibility === 'hidden' || css.display === 'none' || css.opacity === '0') continue;
    let m = place(el),
      d = '';
    const size = Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2]));
    if (el.localName === 'text') {
      for (const run of [
        el,
        ...el.querySelectorAll<SVGTextContentElement>('tspan'),
      ] as SVGTextContentElement[]) {
        if (run.firstElementChild) continue;
        const said = (run.textContent ?? '').replace(/\s+/g, ' '),
          text = said.trim();
        if (!text || !run.getNumberOfChars()) continue;
        // The space it begins with may have been left out by the browser
        const skip = said.startsWith(' ') && run.getNumberOfChars() > text.length ? 1 : 0,
          at = run.getStartPositionOfChar(skip),
          f = getComputedStyle(run),
          big = parseFloat(f.fontSize) * size,
          grey = greyOf(f.fill);
        if (grey === null || big < 0.5) continue;
        const w = word(text, `${f.fontStyle} ${f.fontWeight} $ ${f.fontFamily}`, big, grey),
          { left, up, ...ink } = w;
        out.push({
          kind: 'ink',
          ...ink,
          grey,
          x: m[0] * at.x + m[2] * at.y + m[4] - left / FINE,
          y: m[1] * at.x + m[3] * at.y + m[5] - up / FINE,
          w: w.cols / FINE,
          h: w.rows / FINE,
        });
      }
      continue;
    }
    if (el.localName === 'use') {
      const id = (el.getAttribute('href') ?? '').slice(1);
      let s = signs.get(id);
      if (!s) {
        const p = root.querySelector<SVGPathElement>(`path[id="${CSS.escape(id)}"]`),
          q = p?.transform.baseVal.consolidate()?.matrix;
        s = { d: p?.getAttribute('d') ?? '', m: q ? [q.a, q.b, q.c, q.d, q.e, q.f] : [1, 0, 0, 1, 0, 0] };
        signs.set(id, s);
      }
      d = s.d;
      m = times(m, s.m);
    } else if (el.localName === 'path') d = el.getAttribute('d') ?? '';
    else if (el.localName === 'polygon' || el.localName === 'polyline')
      d = `M${el.getAttribute('points') ?? ''}${el.localName === 'polygon' ? 'Z' : ''}`;
    else if (el.localName === 'rect') {
      const [x, y, w, h] = ['x', 'y', 'width', 'height'].map((a) => num(el, a));
      d = `M${x} ${y}H${x + w}V${y + h}H${x}Z`;
    } else {
      const r = num(el, 'r');
      d = oval(num(el, 'cx'), num(el, 'cy'), r || num(el, 'rx'), r || num(el, 'ry'));
    }
    const w = parseFloat(css.strokeWidth) * size,
      stroke = w > 0 ? greyOf(css.stroke) : null,
      fill = greyOf(css.fill),
      l = segments(d, m);
    if (l.length > 1 && (stroke !== null || fill !== null))
      out.push({
        kind: 'line',
        d: l,
        fill,
        stroke,
        w,
        round: css.strokeLinecap === 'round',
        dash:
          css.strokeDasharray === 'none'
            ? []
            : css.strokeDasharray.split(/[, ]+/).map((x) => parseFloat(x) * size),
      });
  }
  return out;
}

/** Top and bottom of what is drawn */
export function reach(ops: Op[]): [top: number, bottom: number] {
  let a = Infinity,
    b = -Infinity;
  for (const o of ops)
    if (o.kind === 'ink') {
      a = Math.min(a, o.y);
      b = Math.max(b, o.y + o.h);
    } else
      for (const s of o.d)
        for (let i = 2; i < s.length; i += 2) {
          a = Math.min(a, s[i] as number);
          b = Math.max(b, s[i] as number);
        }
  return [a, b];
}
export const moved = (ops: Op[], k: number, dx: number, dy: number): Op[] =>
  ops.map((o) =>
    o.kind === 'ink'
      ? { ...o, x: o.x * k + dx, y: o.y * k + dy, w: o.w * k, h: o.h * k }
      : {
          ...o,
          w: o.w * k,
          dash: o.dash.map((x) => x * k),
          d: o.d.map((s) => s.map((v, i) => (i ? (v as number) * k + (i % 2 ? dx : dy) : v)) as Seg),
        },
  );

const two = (x: number) => String(+x.toFixed(2));
/** The same page for the screen and for the printer */
export function picture(ops: Op[], wide: number, high: number, name = ''): string {
  const c = (x: Grey | null) => (x === null ? 'none' : `rgb(${x},${x},${x})`);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${wide} ${high}" role="img" aria-label="${name.replace(/[&<>"]/g, (x) => `&#${x.charCodeAt(0)};`)}">${ops
    .map((o) =>
      o.kind === 'ink'
        ? `<image href="${o.url}" x="${two(o.x)}" y="${two(o.y)}" width="${two(o.w)}" height="${two(o.h)}"/>`
        : `<path d="${o.d
            .map(
              (s) =>
                s[0] +
                s
                  .slice(1)
                  .map((v) => two(v as number))
                  .join(' '),
            )
            .join(
              '',
            )}" fill="${c(o.fill)}" stroke="${c(o.stroke)}"${o.stroke !== null ? ` stroke-width="${two(o.w)}"${o.round ? ' stroke-linecap="round" stroke-linejoin="round"' : ''}${o.dash.length ? ` stroke-dasharray="${o.dash.map(two).join(' ')}"` : ''}` : ''}/>`,
    )
    .join('')}</svg>`;
}
