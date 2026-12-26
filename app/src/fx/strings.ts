import type { Effect, Look, Staff, Struck } from './types';

/** The lines of the staff are strings: each note plucks the ones it touches. Plain 2D drawing, for any device. */
interface Pluck {
  x: number;
  y: number;
  t: number;
  amp: number;
  seed: number;
}
const LIFE = 2.6,
  STEP = 7;

export class Strings implements Effect {
  private w = 0;
  private h = 0;
  private k = 1;
  private time = 0;
  private plucks: Pluck[] = [];
  private list: Staff[] = [];
  private color = '#1d1815';
  private blow = 0;
  private seen = '';
  static make(cv: HTMLCanvasElement) {
    const g = cv.getContext('2d');
    return g && new Strings(cv, g);
  }
  private constructor(
    private cv: HTMLCanvasElement,
    private g: CanvasRenderingContext2D,
  ) {}
  size(w: number, h: number, scale: number) {
    this.w = w;
    this.h = h;
    this.k = scale;
    this.cv.width = Math.round(w * scale);
    this.cv.height = Math.round(h * scale);
    this.seen = '';
  }
  look(l: Look) {
    this.color = `rgb(${l.ink.map((x) => Math.round(x * 255))})`;
    this.seen = '';
  }
  staffs(s: Staff[]) {
    this.list = s;
  }
  shift(d: number) {
    for (const p of this.plucks) p.y -= d;
  }
  band(f: number) {
    this.blow = Math.min(1, this.blow + f);
  }
  note(n: Struck) {
    this.plucks.push({
      x: n.x,
      y: n.y,
      t: this.time - n.age,
      amp: Math.min(1.25, 0.8 + n.life * 0.22),
      seed: this.plucks.length * 1.7,
    });
    if (this.plucks.length > 10) this.plucks.shift();
  }
  frame(dt: number) {
    this.time += dt;
    this.blow *= Math.exp(-dt * 6);
    this.plucks = this.plucks.filter((p) => this.time - p.t < LIFE);
    const g = this.g,
      live = this.plucks.length > 0 || this.blow > 0.02,
      key = this.list.map((s) => s.y[0].toFixed(1) + s.x1.toFixed(0)).join();
    if (!live && key === this.seen) return;
    this.seen = live ? '' : key;
    g.setTransform(this.k, 0, 0, this.k, 0, 0);
    g.clearRect(0, 0, this.w, this.h);
    g.strokeStyle = this.color;
    g.lineJoin = 'round';
    for (const s of this.list) {
      const gap = (s.y[4] - s.y[0]) / 4 || 8,
        near = this.plucks.filter((p) => p.y > s.y[0] - gap * 5 && p.y < s.y[4] + gap * 5);
      g.lineWidth = s.th;
      g.beginPath();
      if (near.length) this.waves(s, gap, near);
      for (const y of s.y) {
        g.moveTo(s.x0, y);
        if (near.length) {
          const touch = near.map((p) => Math.exp(-(((y - p.y) / (gap * 1.35)) ** 2)) * 0.9 + 0.1);
          for (let k = 1; k < this.n; k++) {
            let v = this.breath[k] * (1 + touch[0]);
            for (let i = 0; i < near.length; i++) v += touch[i] * this.wave[i][k];
            g.lineTo(s.x0 + k * STEP, y + v);
          }
        }
        g.lineTo(s.x1, y);
      }
      g.stroke();
    }
  }
  private n = 0;
  private breath = new Float32Array(0);
  private wave: Float32Array[] = [];
  /** Each note sends a wave to both sides that dies out; the ends of the lines are fixed. The same for the five lines, only weaker or stronger. */
  private waves(s: Staff, gap: number, near: Pluck[]) {
    this.n = Math.ceil((s.x1 - s.x0) / STEP);
    if (this.breath.length < this.n) {
      this.breath = new Float32Array(this.n);
      this.wave = [];
    }
    while (this.wave.length < near.length) this.wave.push(new Float32Array(this.breath.length));
    const fix = (x: number) => Math.min(1, (x - s.x0) / 26, (s.x1 - x) / 26);
    for (let k = 0; k < this.n; k++) {
      const x = s.x0 + k * STEP;
      this.breath[k] = this.blow > 0.02 ? this.blow * 0.3 * Math.sin(x * 0.045 + this.time * 31) * fix(x) : 0;
    }
    near.forEach((p, i) => {
      const a = this.time - p.t,
        front = a * 950,
        reach = 60 + a * 330,
        far = Math.min(front, reach * 2.1),
        size = a < 0 ? 0 : p.amp * gap * 0.42 * Math.exp(-a * 2.1),
        w = this.wave[i].fill(0);
      if (size < 0.08) return;
      for (
        let k = Math.max(0, Math.floor((p.x - far - s.x0) / STEP)),
          end = Math.min(this.n, Math.ceil((p.x + far - s.x0) / STEP));
        k < end;
        k++
      ) {
        const x = s.x0 + k * STEP,
          d = Math.abs(x - p.x);
        w[k] =
          size *
          Math.exp(-((d / reach) ** 2)) *
          Math.sin(d * 0.072 - a * 46 + p.seed) *
          Math.max(0, Math.min(1, (front - d) / 40)) *
          fix(x);
      }
    });
  }
  clear() {
    this.plucks = [];
    this.blow = 0;
    this.seen = '';
    this.g.setTransform(1, 0, 0, 1, 0, 0);
    this.g.clearRect(0, 0, this.cv.width, this.cv.height);
  }
  dispose() {
    this.clear();
    this.list = [];
  }
}
