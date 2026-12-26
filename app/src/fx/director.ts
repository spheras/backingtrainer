import { EFFECTS, effect } from './index';
import type { Effect, EffectInfo, Look, Staff, Struck } from './types';

export type Quality = 'auto' | 'low' | 'mid' | 'high';
/** Canvas pixels per screen pixel */
const DETAIL: Record<Exclude<Quality, 'auto'>, number> = { low: 0.42, mid: 0.7, high: 1 };
/** How automatic goes down */
const STEPS = [1, 0.7, 0.5, 0.36, 0.26];

/**
 * Between the stand and the effects. It keeps one effect running, gives it as many pixels as the device can afford
 * and takes it away before it can disturb the music. A failure here never reaches the score.
 */
export class Director {
  info: EffectInfo | null = null;
  fps = 0;
  onLevel: (detail: number) => void = () => {};
  onGiveUp: () => void = () => {};
  private fx: Effect | null = null;
  private cv: HTMLCanvasElement | null = null;
  private w = 0;
  private h = 0;
  private lk: Look | null = null;
  private quality: Quality = 'auto';
  private step = 0;
  private turn = 0;
  private seen = 0;
  private late = 0;
  private sum = 0;
  private bad = 0;

  constructor(private host: HTMLElement) {}
  get detail() {
    return this.quality === 'auto' ? STEPS[this.step] : DETAIL[this.quality];
  }
  get on() {
    return !!this.fx;
  }

  /** false: this device cannot run it */
  async use(id: string): Promise<boolean> {
    if (this.info?.id === id && this.fx) return true;
    const turn = ++this.turn;
    this.drop();
    const info = effect(id);
    if (!info) return true;
    const cv = document.createElement('canvas');
    let fx: Effect | null = null;
    try {
      fx = await info.make(cv);
    } catch (e) {
      console.warn('Sin efectos:', e);
    }
    if (turn !== this.turn) {
      fx?.dispose();
      return true;
    }
    if (!fx) return false;
    this.host.append(cv);
    this.cv = cv;
    this.fx = fx;
    this.info = info;
    this.seen = this.late = this.sum = this.bad = 0;
    this.resize();
    if (this.lk) fx.look(this.lk);
    return true;
  }
  private drop() {
    const f = this.fx;
    this.fx = null;
    this.info = null;
    try {
      f?.dispose();
    } catch {
      /* gone anyway */
    }
    this.cv?.remove();
    this.cv = null;
  }
  private do(f: (x: Effect) => void) {
    if (this.fx)
      try {
        f(this.fx);
      } catch (e) {
        console.warn('El efecto ha fallado:', e);
        this.turn++;
        this.drop();
        this.onGiveUp();
      }
  }

  size(w: number, h: number) {
    if (w === this.w && h === this.h) return;
    this.w = w;
    this.h = h;
    this.resize();
  }
  private resize() {
    if (this.w && this.h)
      this.do((x) => x.size(this.w, this.h, Math.min(2, devicePixelRatio || 1) * this.detail));
  }
  /** `known`: the detail this device could afford last time */
  grade(q: Quality, known = 1) {
    const was = this.detail;
    this.quality = q;
    if (q === 'auto')
      this.step = Math.max(
        0,
        STEPS.findIndex((s) => s <= known + 1e-6),
      );
    this.bad = 0;
    if (this.detail !== was) this.resize();
  }
  look(l: Look) {
    this.lk = l;
    this.do((x) => x.look(l));
  }
  note(n: Struck) {
    this.do((x) => x.note(n));
  }
  band(f: number) {
    this.do((x) => x.band?.(f));
  }
  shift(d: number) {
    this.do((x) => x.shift?.(d));
  }
  staffs(s: Staff[]) {
    this.do((x) => x.staffs?.(s));
  }
  clear() {
    this.do((x) => x.clear());
  }
  frame(dt: number) {
    this.do((x) => x.frame(dt));
  }

  /** Milliseconds since the last frame. In automatic, late frames cost pixels at once; pixels never come back by themselves. */
  watch(ms: number) {
    if (ms > 250) return;
    this.sum += ms;
    this.seen++;
    if (ms > 26) this.late++; // sixty a second is enough, also on faster screens
    if (this.seen < 60) return;
    const mean = this.sum / this.seen,
      rough = this.late / this.seen;
    this.fps = Math.round(1000 / mean);
    this.seen = this.late = this.sum = 0;
    if (!this.fx || this.quality !== 'auto') return;
    if (rough < 0.12 && mean < 19) {
      this.bad = 0;
      return;
    }
    if (++this.bad < 2) return;
    this.bad = 0;
    if (this.step < STEPS.length - 1) {
      this.step++;
      this.resize();
      this.onLevel(this.detail);
    } else if (mean > 28) {
      this.turn++;
      this.drop();
      this.onGiveUp();
    }
  }
  stop() {
    this.turn++;
    this.drop();
  }
}
export { EFFECTS };
