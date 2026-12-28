import { painted, REACH, type Cut } from './paper';
import type { Decal, Painter, Rect, Sheet, Stuff } from './painter';
import type { Room } from './light';

/**
 * The same room where there is no graphics card: the papers do not bend, but everything else is there. Whoever has no card has not much of a
 * processor either: what is still is painted once, the shadows are small pictures, and nothing is painted again if nothing has moved.
 */
export class Flat implements Painter {
  private c: CanvasRenderingContext2D;
  private W = 1;
  private H = 1;
  private tile: Record<keyof Stuff, CanvasPattern>;
  private made = new Map<object, HTMLCanvasElement>();
  private ground: HTMLCanvasElement | null = null;
  private clipped = false;
  readonly still = true;
  /** what this picture has, and what the last one had */ private todo: (() => void)[] = [];
  private says = '';
  private said = '';
  private names = new WeakMap<object, number>();
  private many = 0;
  constructor(
    readonly el: HTMLCanvasElement,
    stuff: Stuff,
  ) {
    const c = (this.c = el.getContext('2d', { alpha: false })!),
      tile = (i: HTMLImageElement) => c.createPattern(i, 'repeat')!;
    this.tile = { floor: tile(stuff.floor), cloth: tile(stuff.cloth), paper: tile(stuff.paper) };
  }
  size(w: number, h: number, k: number) {
    [this.W, this.H] = [w, h];
    this.el.width = Math.round(w * k);
    this.el.height = Math.round(h * k);
    this.c.setTransform(k, 0, 0, k, 0, 0);
    this.ground = null;
    this.said = '';
  }
  private sun: HTMLCanvasElement | null = null;
  private room: Room | null = null;
  light(sun: HTMLCanvasElement, room: Room) {
    [this.sun, this.room] = [sun, room];
  }
  /** The floor is the same until the light changes a good deal: it is painted once */
  floor() {
    this.draw('f', () => this.wood());
  }
  board(r: Rect) {
    this.draw(`b${r.y.toFixed(1)}`, () => this.table(r));
  }
  decal(d: Decal) {
    const { x, y, w, rot = 0, alpha = 1, upto = 1 } = d;
    this.draw(`d${this.name(d.of)} ${[x, y, w, rot, alpha, upto].map((v) => v.toFixed(2)).join()}`, () =>
      this.stick(d),
    );
  }
  clip(r?: Rect) {
    this.draw('c', () => this.within(r));
  }
  sheets(l: Sheet[]) {
    for (const s of l)
      this.draw(
        `s${this.name(s.cut)} ${[s.x, s.y, s.z, s.rot * 200, s.scale * 200, s.pitch * 50, s.roll * 50, s.alpha * 50].map((v) => v.toFixed(0)).join()} ${s.lit?.join() ?? ''} ${s.glow > 0.1}`,
        () => this.paper(s),
      );
  }
  private draw(says: string, how: () => void) {
    this.says += says;
    this.todo.push(how);
  }
  private name(x: object) {
    let n = this.names.get(x);
    if (!n) this.names.set(x, (n = ++this.many));
    return n;
  }
  done() {
    if (this.says !== this.said) for (const f of this.todo) f();
    this.said = this.says;
    this.says = '';
    this.todo = [];
  }
  private wood() {
    if (!this.ground) {
      const g = (this.ground = document.createElement('canvas')),
        x = g.getContext('2d')!,
        D = Math.max(this.W, this.H);
      g.width = this.W;
      g.height = this.H;
      x.fillStyle = this.tile.floor;
      x.fillRect(0, 0, this.W, this.H);
      if (this.sun && this.room) {
        x.globalCompositeOperation = 'soft-light';
        x.globalAlpha = 0.7;
        x.drawImage(this.sun, 0, 0, D, D);
      }
    }
    this.c.drawImage(this.ground, 0, 0, this.W, this.H);
  }
  private folder: HTMLCanvasElement | null = null;
  private table({ x, y, w, h }: Rect) {
    const m = 40;
    if (this.folder?.width !== Math.round(w + 2 * m) || this.folder.height !== Math.round(h + 2 * m)) {
      this.folder = document.createElement('canvas');
      this.folder.width = Math.round(w + 2 * m);
      this.folder.height = Math.round(h + 2 * m);
      this.cover(this.folder.getContext('2d')!, { x: m, y: m, w, h });
    }
    this.c.drawImage(this.folder, x - m, y - m);
  }
  private cover(c: CanvasRenderingContext2D, { x, y, w, h }: Rect) {
    c.save();
    c.shadowColor = 'rgba(20,8,2,.6)';
    c.shadowBlur = 24;
    c.shadowOffsetY = 8;
    c.fillStyle = '#2f525c';
    c.fillRect(x, y, w, h);
    c.restore();
    c.fillStyle = this.tile.cloth;
    c.fillRect(x, y, w, h);
  }
  private stick({ of, x, y, w, h, rot = 0, alpha = 1, upto = 1 }: Decal) {
    if (upto <= 0) return;
    const c = this.c;
    c.save();
    c.globalAlpha = alpha;
    c.translate(x + w / 2, y + h / 2);
    c.rotate(rot);
    c.drawImage(of, 0, 0, Math.max(1, of.width * upto), of.height, -w / 2, -h / 2, w * upto, h);
    c.restore();
  }
  private within(r?: Rect) {
    if (this.clipped) this.c.restore();
    this.clipped = !!r;
    if (!r) return;
    this.c.save();
    this.c.beginPath();
    this.c.rect(r.x, r.y, r.w, r.h);
    this.c.clip();
  }
  private picture(cut: Cut, ink = false) {
    const key = ink ? cut.shade : cut.mask;
    let p = this.made.get(key);
    if (!p) this.made.set(key, (p = painted(cut, this.tile.paper, ink ? '#c8200f' : undefined)));
    return p;
  }
  /** Its shadow, as light as it is high */
  private cast(cut: Cut, high: boolean) {
    const at = (high ? this.far : this.close).get(cut);
    if (at) return at;
    const { width: w, height: h } = cut.shade,
      d = cut.shade.getContext('2d')!.getImageData(0, 0, w, h),
      s = document.createElement('canvas');
    for (let i = 0; i < d.data.length; i += 4) {
      d.data[i + 3] = d.data[i + (high ? 1 : 0)] * (high ? 0.5 : 0.62);
      [d.data[i], d.data[i + 1], d.data[i + 2]] = [20, 8, 2];
    }
    s.width = w;
    s.height = h;
    s.getContext('2d')!.putImageData(d, 0, 0);
    (high ? this.far : this.close).set(cut, s);
    return s;
  }
  private far = new Map<Cut, HTMLCanvasElement>();
  private close = new Map<Cut, HTMLCanvasElement>();
  private paper(s: Sheet) {
    const c = this.c;
    const { w, h, pad } = s.cut,
      W = w + 2 * pad,
      H = h + 2 * pad,
      flip = Math.cos(s.pitch) * Math.cos(s.roll);
    const deep = Math.max(0.08, Math.abs(flip)),
      R = REACH;
    c.save();
    c.translate(s.x + 1.5 + s.z * 0.4, s.y + 2.5 + s.z * 0.7);
    c.rotate(s.rot);
    c.scale(s.scale, s.scale * deep);
    c.globalAlpha = s.alpha;
    c.drawImage(this.cast(s.cut, s.z > 12), -W / 2 - R, -H / 2 - R, W + 2 * R, H + 2 * R);
    c.restore();
    c.save();
    c.translate(s.x, s.y - s.z * 0.3);
    c.rotate(s.rot);
    c.scale(s.scale * (1 + s.z / 1500), s.scale * (1 + s.z / 1500) * deep);
    c.globalAlpha = s.alpha;
    c.drawImage(this.picture(s.cut), -W / 2, -H / 2, W, H);
    c.restore();
    if (!s.lit) return;
    c.save();
    c.translate(s.x, s.y - s.z * 0.3);
    c.rotate(s.rot);
    c.scale(s.scale, s.scale);
    const [x, y, bw, bh] = s.lit;
    c.beginPath();
    c.rect(x * w - w / 2, y * h - h / 2, bw * w, bh * h);
    c.clip();
    c.drawImage(this.picture(s.cut, true), -W / 2, -H / 2, W, H);
    c.restore();
  }
  drop(x: Cut | HTMLCanvasElement) {
    if ('mask' in x) {
      for (const k of [x.mask, x.shade]) this.made.delete(k);
      this.far.delete(x);
      this.close.delete(x);
    }
  }
  end() {
    this.made.clear();
    this.far.clear();
    this.close.clear();
    this.ground = null;
  }
}
