/**
 * The sound of whoever plays, as a ribbon over a string. The string is the note in tune; above it, sharp, and below it, flat. The ribbon is as wide as
 * the sound is loud and takes its colour from how far it is, so that a swell that goes sharp, a tired end or a vibrato are seen as they are heard.
 */
import { GLYPHS } from '../ribbon/glyphs';

/** Within these cents a note is in tune, for any ear */
export const FAIR = 6;
export interface Point {
  /** seconds */ t: number;
  /** cents; null, silence */ c: number | null;
  /** 0 to 1 */ loud: number;
  /** the name of the note, where one begins */ name?: string;
}
/** Small mistakes are seen, and big ones do not leave the drawing */
export const lift = (cents: number) => Math.tanh(cents / 24) / Math.tanh(50 / 24);
const TEAL = [95, 208, 184],
  AMBER = [255, 180, 84],
  CORAL = [255, 122, 89];
export function tint(cents: number, alpha = 1) {
  const x = Math.abs(cents),
    [a, b, k] = x < 14 ? [TEAL, AMBER, Math.max(0, x - 4) / 10] : [AMBER, CORAL, Math.min(1, (x - 14) / 20)];
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(' ')} / ${alpha})`;
}
const head = typeof Path2D === 'undefined' ? null : new Path2D(GLYPHS.black);
/** The sound cut where a note ends or another one begins, from a moment on */
function runs(l: readonly Point[], from: number) {
  const out: Point[][] = [];
  for (const p of l) {
    if (p.t < from) continue;
    const run = out.at(-1),
      last = run?.at(-1);
    if (p.c === null) out.push([]);
    else if (run && p.name === undefined && (!last || p.t - last.t < 0.2)) run.push(p);
    else out.push([p]);
  }
  return out.filter((r) => r.length > 1);
}
/** Pixels a second that the ribbon goes by */
const PACE = 95;
/**
 * `glow`: from 0 to 1, how long the note has been in tune: the string lights up little by little, and never at once.
 * `still`: nothing moves by itself, for whoever has asked for it.
 */
export function paint(
  g: CanvasRenderingContext2D,
  w: number,
  h: number,
  l: readonly Point[],
  now: number,
  glow: number,
  still = false,
) {
  const x0 = Math.round(w * 0.76),
    mid = h * 0.6,
    tall = h * 0.27,
    Y = (c: number) => mid - lift(c) * tall,
    X = (t: number) => x0 - (now - t) * PACE;
  g.clearRect(0, 0, w, h);
  g.lineCap = g.lineJoin = 'round';
  // Where one is in tune, and two paler steps on each side
  for (const [c, a] of [
    [25, 0.035],
    [12, 0.05],
    [FAIR, 0.1 + glow * 0.12],
  ]) {
    g.fillStyle = `rgb(95 208 184 / ${a})`;
    g.fillRect(0, Y(c), w, Y(-c) - Y(c));
  }
  // The string: it moves as one that is played when the note is in tune
  const sway = still ? 0 : glow * 5;
  for (const [wide, a] of [
    [9, glow * 0.22],
    [2, 0.4 + glow * 0.6],
  ]) {
    if (a < 0.02) continue;
    g.strokeStyle = `rgb(95 208 184 / ${a})`;
    g.lineWidth = wide;
    g.beginPath();
    for (let x = 0; x <= w; x += 6)
      g.lineTo(x, mid + Math.sin((x / w) * Math.PI) * Math.sin(now * 9) * sway * Math.cos(x / 60));
    g.stroke();
  }
  // The ribbon, in a piece for each note. Twice: its light, and itself
  for (const run of runs(l, now - (x0 + 20) / PACE)) {
    const x = run.map((p) => X(p.t)),
      from = x[0],
      long = Math.max(1, x.at(-1)! - from),
      wide = run.map((p, i) => (2 + p.loud * 9) * Math.min(1, (i + 1) / 6)); // it begins thin, like a brush
    for (const light of [true, false]) {
      const paintOf = g.createLinearGradient(from, 0, from + long, 0),
        each = Math.max(1, Math.floor(run.length / 24));
      for (let i = 0; i < run.length; i += each)
        paintOf.addColorStop(
          Math.min(1, Math.max(0, (x[i] - from) / long)),
          tint(run[i].c!, (light ? 0.2 : 1) * Math.min(1, Math.max(0, x[i] / (w * 0.3)))),
        );
      g.fillStyle = paintOf;
      const k = light ? 2.3 : 1;
      g.beginPath();
      run.forEach((p, i) => g.lineTo(x[i], Y(p.c!) - wide[i] * k));
      for (let i = run.length - 1; i >= 0; i--) g.lineTo(x[i], Y(run[i].c!) + wide[i] * k);
      g.fill();
    }
  }
  // The name of each note where it begins, and it goes away with it
  g.font = '700 15px Figtree, system-ui, sans-serif';
  g.textAlign = 'left';
  for (const p of l)
    if (p.name !== undefined) {
      const x = X(p.t);
      if (x < 4) continue;
      g.fillStyle = `rgb(255 255 255 / ${0.55 * Math.min(1, x / (w * 0.3))})`;
      g.fillText(p.name, x, h - 12);
      g.fillRect(x - 6, h - 24, 1.5, 14);
    }
  const p = l.at(-1);
  if (!p || p.c === null || !head) return;
  // The note itself, that goes up and down
  const y = Y(p.c),
    k = Math.min(0.17, h / 2300);
  if (glow > 0.05) {
    const r = 30 + glow * 22 + (still ? 0 : Math.sin(now * 3) * 3 * glow),
      o = g.createRadialGradient(x0, y, 4, x0, y, r * 1.6);
    o.addColorStop(0, `rgb(95 208 184 / ${glow * 0.5})`);
    o.addColorStop(1, 'rgb(95 208 184 / 0)');
    g.fillStyle = o;
    g.fillRect(x0 - r * 2, y - r * 2, r * 4, r * 4);
  }
  g.save();
  g.translate(x0, y);
  g.scale(k, -k);
  g.translate(-157, 0);
  g.fillStyle = '#fff6e6';
  g.fill(head);
  g.lineWidth = 22;
  g.strokeStyle = tint(p.c);
  g.stroke(head);
  g.restore();
}

/** What is learnt of each note: its cents without the attack, which always wanders */
export interface Known {
  midi: number;
  cents: number;
  /** seconds */ time: number;
}
const ATTACK = 0.15,
  ENOUGH = 0.6;
export class Notes {
  private all = new Map<number, { sum: number; time: number }>();
  private at = 0;
  private begun = 0;
  private midi = -1;
  hear(midi: number | null, cents: number, t: number) {
    const dt = t - this.at;
    this.at = t;
    if (midi === null) this.midi = -1;
    else if (midi !== this.midi) {
      this.midi = midi;
      this.begun = t;
    } else if (t - this.begun > ATTACK && dt < 0.2) {
      const n = this.all.get(midi) ?? { sum: 0, time: 0 };
      n.sum += cents * dt;
      n.time += dt;
      this.all.set(midi, n);
    }
  }
  /** Those held long enough to say something about them, from the lowest one */
  get known(): Known[] {
    return [...this.all]
      .filter(([, n]) => n.time >= ENOUGH)
      .map(([midi, n]) => ({ midi, cents: n.sum / n.time, time: n.time }))
      .sort((a, b) => a.midi - b.midi);
  }
}
