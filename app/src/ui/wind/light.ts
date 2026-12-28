import { seeded } from './paper';

/**
 * The light of the room: a window that nobody sees, its bars, and the leaves of the tree outside. It is painted small, on a canvas of its own, and
 * stretched over the floor, the folder and the papers, that is where the soft edges come from. White is sun, and black is shade.
 */
export interface Room {
  /** colour of the sky on everything, and of the sun where it comes in */ sky: [number, number, number];
  sun: [number, number, number];
}
/** Morning, for the light backgrounds of the app; the last sun of the afternoon, for the dark ones */
export const MORNING: Room = { sky: [0.66, 0.68, 0.73], sun: [0.44, 0.4, 0.32] },
  EVENING: Room = { sky: [0.53, 0.49, 0.51], sun: [0.51, 0.42, 0.28] };
const r = seeded(41),
  LEAVES = Array.from({ length: 30 }, () => ({
    x: r() * 1.05,
    y: r() * 1.15,
    s: 0.45 + r() * 0.75,
    a: r() * 6.3,
    v: 0.5 + r(),
  }));
export const SUN = 160;
/** `along`: how far the work has got: the sun moves with it. `sway`: 0, still. */
export function shine(
  c: CanvasRenderingContext2D,
  wide: number,
  high: number,
  t: number,
  along: number,
  gust: number,
  sway: number,
) {
  const D = Math.max(wide, high),
    k = SUN / D,
    w = wide * k,
    h = high * k;
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.fillStyle = '#000';
  c.fillRect(0, 0, SUN, SUN);
  // The window falls aslant on the floor, and moves to the right as the sun goes down
  c.transform(1, 0.09, -0.4, 1, w * (0.1 + 0.2 * along) + h * 0.27, -h * 0.06);
  const pw = SUN * 0.21,
    ph = SUN * 0.25,
    bar = SUN * 0.018;
  c.fillStyle = '#fff';
  c.shadowColor = '#fff';
  c.shadowBlur = 2.5;
  for (let i = -1; i < 3; i++) for (let j = 0; j < 5; j++) c.fillRect(i * (pw + bar), j * (ph + bar), pw, ph);
  c.shadowBlur = 0;
  const go = sway * (Math.sin(t * 0.8) * 0.012 + Math.sin(t * 1.9 + 1) * 0.006 + gust * 0.045);
  c.fillStyle = 'rgba(0,0,0,.62)';
  for (const l of LEAVES) {
    c.save();
    c.translate((l.x * 0.95 - 0.2 + go * l.v) * SUN * 0.85, (l.y + go * 0.6 * l.v) * SUN);
    c.rotate(l.a + sway * (Math.sin(t * l.v * 1.3 + l.a) * 0.13 + gust * 0.35));
    c.beginPath();
    // A leaf: two arcs that meet in a point
    const L = SUN * 0.062 * l.s,
      W = SUN * 0.024 * l.s;
    c.moveTo(-L, 0);
    c.quadraticCurveTo(0, -W * 1.7, L, 0);
    c.quadraticCurveTo(0, W * 1.7, -L, 0);
    c.fill();
    c.restore();
  }
  // Two thin branches
  c.strokeStyle = 'rgba(0,0,0,.5)';
  c.lineWidth = 1.6;
  c.beginPath();
  for (const [x, b] of [
    [0.16, 0.3],
    [0.5, -0.22],
  ]) {
    c.moveTo((x + go) * SUN, -SUN * 0.05);
    c.quadraticCurveTo((x + b * 0.2 + go) * SUN, SUN * 0.5, (x + b + go * 1.5) * SUN, SUN * 1.2);
  }
  c.stroke();
}
