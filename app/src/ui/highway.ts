import { colours, PAPERS } from '../fx/looks';
import type { Gem, Run } from '../core/hero';

/** The road of the game (screens/Hero.vue): the lines of a staff that come from far away with the notes on them. Only drawing. */
export interface Look {
  lanes: number;
  /** of the work */ palette: [string, string, string];
  /** the name of a note, or nothing if its figure is drawn */ name?: (midi: number) => string;
  /** the letters of the keyboard, under the lanes */ keys?: string[];
  calm: boolean;
}
/** Seconds that are seen ahead */
export const AHEAD = 2.2;
const TINTS = colours(
    'names',
    PAPERS.find((p) => p.night)!,
  ),
  STEP = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6];
export const tint = (midi: number) => TINTS[STEP[((midi % 12) + 12) % 12]];
interface Spark {
  x: number;
  y: number;
  vx: number;
  vy: number;
  age: number;
  life: number;
  size: number;
  colour: string;
}
interface Ring {
  lane: number;
  age: number;
  colour: string;
  exact: boolean;
}
export class Highway {
  private c: CanvasRenderingContext2D;
  private W = 0;
  private H = 0;
  private k = 1;
  private sparks: Spark[] = [];
  private rings: Ring[] = [];
  private pressed = new Map<number, number>();
  look: Look = { lanes: 1, palette: ['#123', '#234', '#345'], calm: false };
  constructor(readonly el: HTMLCanvasElement) {
    this.c = el.getContext('2d')!;
  }
  size(w: number, h: number) {
    this.k = Math.min(2, devicePixelRatio || 1);
    this.W = w;
    this.H = h;
    this.el.width = Math.round(w * this.k);
    this.el.height = Math.round(h * this.k);
  }
  /** How deep the road is. Whole figures need room: they are written on a flatter one. */
  private get deep() {
    return this.look.lanes === 1 ? 1.1 : 2.7;
  }
  /** Where the notes are tapped */
  private get line() {
    return this.H * (this.H < 460 ? 0.76 : 0.82);
  }
  private get far() {
    return this.H * (this.H < 460 ? 0.2 : 0.19);
  }
  private get wide() {
    return Math.min(this.W * (this.look.lanes === 1 ? 0.7 : 0.94), this.look.lanes === 1 ? 420 : 660);
  }
  private get each() {
    return this.wide / this.look.lanes;
  }
  /** `z`: 0 where they are tapped, 1 at the end of the road */
  private at(z: number) {
    const s = 1 / (1 + this.deep * Math.max(-0.12, z)),
      end = 1 / (1 + this.deep);
    return { s, y: this.line - ((this.line - this.far) * (1 - s)) / (1 - end) };
  }
  private x(lane: number, s: number) {
    return this.W / 2 + (lane - (this.look.lanes - 1) / 2) * this.each * s;
  }
  lane(x: number) {
    const n = this.look.lanes;
    return Math.max(0, Math.min(n - 1, Math.round((x - this.W / 2) / this.each + (n - 1) / 2)));
  }
  press(lane: number) {
    this.pressed.set(lane, 1);
  }
  release(lane: number) {
    this.pressed.set(lane, 0.99);
  }
  burst(lane: number, midi: number, exact: boolean) {
    const colour = tint(midi),
      x = this.x(lane, 1);
    this.rings.push({ lane, age: 0, colour, exact });
    if (this.look.calm) return;
    for (let i = 0; i < (exact ? 14 : 7); i++) {
      const a = -Math.PI / 2 + (Math.random() - 0.5) * 2.2,
        v = 120 + Math.random() * 240;
      this.sparks.push({
        x,
        y: this.line,
        vx: Math.cos(a) * v,
        vy: Math.sin(a) * v,
        age: 0,
        life: 0.45 + Math.random() * 0.4,
        size: 2 + Math.random() * 3.5,
        colour,
      });
    }
  }
  /** The head of a note, lying as they are written */
  private head(x: number, y: number, r: number, colour: string, hollow = false) {
    const c = this.c;
    c.save();
    c.translate(x, y);
    c.rotate(-0.3);
    c.beginPath();
    c.ellipse(0, 0, r * 1.25, r * 0.86, 0, 0, 7);
    if (hollow) {
      c.lineWidth = r * 0.4;
      c.strokeStyle = colour;
      c.stroke();
    } else {
      c.fillStyle = colour;
      c.fill();
      c.beginPath();
      c.ellipse(-r * 0.25, -r * 0.34, r * 0.62, r * 0.24, 0, 0, 7);
      c.fillStyle = '#ffffff55';
      c.fill();
    }
    c.restore();
  }
  /** A whole figure: head, stem, flags and dot, by what it lasts */
  private figure(x: number, y: number, r: number, colour: string, d: number) {
    const c = this.c,
      [base, dot] = written(d);
    this.head(x, y, r, colour, base >= 2);
    c.strokeStyle = c.fillStyle = colour;
    if (base < 4) {
      const sx = x + r * 1.1,
        top = y - r * 3.9;
      c.lineWidth = Math.max(1.2, r * 0.24);
      c.beginPath();
      c.moveTo(sx, y - r * 0.3);
      c.lineTo(sx, top);
      c.stroke();
      for (let i = 0, f = base; f < 1; f *= 2, i++) {
        const t = top + i * r * 1.15;
        c.beginPath();
        c.moveTo(sx, t);
        c.bezierCurveTo(sx + r * 0.3, t + r * 1.1, sx + r * 2, t + r * 1.3, sx + r * 1.3, t + r * 3);
        c.bezierCurveTo(sx + r * 1.5, t + r * 1.9, sx + r * 0.5, t + r * 1.4, sx, t + r * 1.2);
        c.fill();
      }
    }
    if (dot) {
      c.beginPath();
      c.arc(x + r * 2, y - r * 0.3, r * 0.3, 0, 7);
      c.fill();
    }
  }
  draw(run: Run, now: number, beats: number[], dt: number) {
    const { c, W, H } = this,
      n = this.look.lanes,
      near = this.at(-0.12),
      far = this.at(1),
      side = (s: number, k: number) => W / 2 + k * (this.wide / 2) * s,
      z = (t: number) => (t - now) / run.rate / AHEAD;
    c.setTransform(this.k, 0, 0, this.k, 0, 0);
    c.clearRect(0, 0, W, H);

    /* The road */
    const g = c.createLinearGradient(0, far.y, 0, near.y);
    g.addColorStop(0, '#04121900');
    g.addColorStop(0.25, '#041219aa');
    g.addColorStop(1, '#041219e6');
    c.fillStyle = g;
    c.beginPath();
    c.moveTo(side(far.s, -1), far.y);
    c.lineTo(side(far.s, 1), far.y);
    c.lineTo(side(near.s, 1), near.y);
    c.lineTo(side(near.s, -1), near.y);
    c.fill();
    const gold = c.createLinearGradient(0, far.y, 0, near.y);
    gold.addColorStop(0, '#f2cf8800');
    gold.addColorStop(0.35, '#f2cf8866');
    gold.addColorStop(1, '#f2cf88dd');
    /* Each beat */
    for (const b of beats) {
      const k = z(b);
      if (k < -0.1 || k > 1) continue;
      const p = this.at(k);
      c.strokeStyle = `rgb(255 255 255 / ${(0.2 * (1 - k)).toFixed(3)})`;
      c.lineWidth = 1.5 * p.s;
      c.beginPath();
      c.moveTo(side(p.s, -1), p.y);
      c.lineTo(side(p.s, 1), p.y);
      c.stroke();
    }
    for (const k of [-1, 1]) {
      c.strokeStyle = gold;
      c.lineWidth = 4;
      c.beginPath();
      c.moveTo(side(far.s, k), far.y);
      c.lineTo(side(near.s, k), near.y);
      c.stroke();
    }
    c.strokeStyle = gold;
    for (let i = 0; i < n; i++) {
      c.lineWidth = 2;
      c.beginPath();
      c.moveTo(this.x(i, far.s), far.y);
      c.lineTo(this.x(i, near.s), near.y);
      c.stroke();
    }

    /* Where they are tapped */
    const R = Math.min(this.each * 0.4, n === 1 ? 62 : 48, H * 0.1);
    for (let i = 0; i < n; i++) {
      const x = this.x(i, 1),
        p = this.pressed.get(i) ?? 0;
      if (p && p < 1) this.pressed.set(i, Math.max(0, p - dt * 6));
      c.beginPath();
      c.ellipse(x, this.line, R * 1.18, R * 0.82, 0, 0, 7);
      c.fillStyle = `rgb(255 255 255 / ${(0.07 + 0.2 * p).toFixed(3)})`;
      c.fill();
      c.lineWidth = 3;
      c.strokeStyle = `rgb(242 207 136 / ${(0.65 + 0.35 * p).toFixed(3)})`;
      c.stroke();
      if (this.look.keys && H - this.line > 60) {
        const y = this.line + R * 0.82 + 26,
          w = this.look.keys[i] === ' ' ? 46 : 26;
        c.beginPath();
        c.roundRect(x - w / 2, y - 18, w, 26, 7);
        c.fillStyle = '#0a2029';
        c.fill();
        c.lineWidth = 1.5;
        c.strokeStyle = '#ffffff40';
        c.stroke();
        c.font = `600 14px 'Figtree Variable', sans-serif`;
        c.textAlign = 'center';
        c.fillStyle = '#ffffffb0';
        c.fillText(this.look.keys[i], x, y);
      }
    }

    /* The notes, the far ones first */
    for (let i = run.gems.length - 1; i >= 0; i--) {
      const m = run.gems[i],
        k = z(m.at),
        long = m.end > m.at,
        tail = long ? z(m.end) : k;
      if (k > 1 || tail < -0.1) continue;
      const held = m.is === 'hit' && long && run.down.get(m.lane) === m;
      if (m.is === 'hit' && !held) continue;
      const lost = m.is === 'missed',
        colour = lost ? '#5b6d74' : tint(m.midi),
        a = this.at(held ? 0 : k),
        r = R * a.s * 0.92;
      if (long) {
        const b = this.at(Math.min(1, tail)),
          w = R * 0.42;
        c.globalAlpha = lost ? 0.25 : held ? 0.95 : 0.6;
        c.fillStyle = colour;
        c.beginPath();
        c.moveTo(this.x(m.lane, a.s) - w * a.s, a.y);
        c.lineTo(this.x(m.lane, b.s) - w * b.s, b.y);
        c.lineTo(this.x(m.lane, b.s) + w * b.s, b.y);
        c.lineTo(this.x(m.lane, a.s) + w * a.s, a.y);
        c.fill();
      }
      c.globalAlpha = lost ? 0.35 : Math.min(1, (1 - k) * 5);
      if (k < -0.1 && !held) continue;
      const x = this.x(m.lane, a.s);
      if (this.look.name) {
        this.head(x, a.y, r, colour);
        if (r > 9) {
          c.font = `800 ${(r * 0.86).toFixed(1)}px 'Gabarito Variable', sans-serif`;
          c.textAlign = 'center';
          c.fillStyle = '#10181c';
          c.fillText(this.look.name(m.midi), x, a.y + r * 0.3);
        }
      } else this.figure(x, a.y, r * 0.42, colour, m.d);
    }
    c.globalAlpha = 1;

    /* What is hit: a ring that opens and a few sparks. Nothing that covers the road, and no flash. */
    this.rings = this.rings.filter((x) => (x.age += dt) < 0.4);
    for (const x of this.rings) {
      const f = x.age / 0.4;
      c.globalAlpha = (1 - f) * 0.9;
      c.strokeStyle = x.colour;
      c.lineWidth = x.exact ? 5 : 3;
      c.beginPath();
      c.ellipse(this.x(x.lane, 1), this.line, R * (1.18 + f * 0.8), R * (0.82 + f * 0.55), 0, 0, 7);
      c.stroke();
    }
    this.sparks = this.sparks.filter((x) => (x.age += dt) < x.life);
    for (const x of this.sparks) {
      x.vy += 520 * dt;
      x.x += x.vx * dt;
      x.y += x.vy * dt;
      c.globalAlpha = 1 - x.age / x.life;
      c.fillStyle = x.colour;
      c.beginPath();
      c.arc(x.x, x.y, x.size, 0, 7);
      c.fill();
    }
    c.globalAlpha = 1;
  }
}
/** The figure of a length, in quarters, and whether it has a dot; three in the time of two are written as the longer one */
export function written(d: number): [base: number, dot: boolean] {
  for (const b of [4, 2, 1, 0.5, 0.25, 0.125]) {
    if (d >= b * 1.45) return [b, true];
    if (d >= b * 0.97) return [b, false];
    if (d >= b * 0.6 && Math.abs(d - b * 0.75) > 0.02 * b) return [b, false];
  }
  return [0.125, false];
}
export type { Gem };
