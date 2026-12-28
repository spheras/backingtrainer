import type { How } from '../core/phrasing';

/*
 * An instrument of breath that phrases (tools/bt/line.py prepares its notes). The breath is
 * one for the whole line: strength, brightness and air are curves that go through all its notes. The pitch is not: a finger does not slide, it
 * opens a hole, and for some 20 ms the note that goes and the one that comes sound together, each in its place. So there are two oscillators that
 * take turns, a note each. With only one, whose pitch went from note to note, it was the glide of a synthesizer.
 */
/** What a teacher says of line.mp3 */
export interface Line {
  /** `at`, in seconds; `cycle`, samples of one, at 44100 a second */ tones: {
    midi: number;
    at: number;
    cycle: number;
    cycles: number;
    /** how strong its fundamental is, if it is not 1: a reed, or a low flute, has more of the others */ first?: number;
  }[];
  /** the ups and downs of a real vibrato, a hundred a second */ vibrato: number[];
}
/** From when to when, in seconds; how strongly; the quarter it is on, to know if it is on the beat */
export type Phrased = [from: number, to: number, midi: number, v: number, how: How, q: number];
export interface Ready {
  tones: {
    midi: number;
    /** samples in a cycle: not a whole number, if the player has another rate */ cycle: number;
    cycles: number;
    first: number;
    /** three for each sample: harmonics, those over AIR, and the air of the breath */ x: Float32Array;
  }[];
  vibrato: number[];
}
/** Points of the curves in a second */
const POINTS = 44100 / 64,
  MARK = 0.1,
  AIR = 2500,
  SIZE = Math.SQRT2 / 8;

/** The two channels of line.mp3, ready to be read: what is over AIR, apart, because it grows more when one blows harder */
export function ready(left: Float32Array, right: Float32Array, rate: number, says: Line): Ready {
  let mark = 0;
  for (let i = 0; i < 0.4 * rate; i++) if (Math.abs(left[i]) > Math.abs(left[mark])) mark = i;
  const half = 31,
    h = Float32Array.from({ length: 2 * half + 1 }, (_, i) => {
      const x = ((i - half) * 2 * AIR) / rate;
      return (
        (x ? Math.sin(Math.PI * x) / (Math.PI * x) : 1) *
        (0.54 + 0.46 * Math.cos((Math.PI * (i - half)) / half))
      );
    }),
    sum = h.reduce((a, b) => a + b, 0);
  return {
    vibrato: says.vibrato,
    tones: says.tones.map(({ midi, at, cycle, cycles, first = 1 }) => {
      const from = mark + (at - MARK) * rate,
        a = Math.floor(from),
        u = from - a,
        c = (cycle * rate) / 44100,
        n = Math.ceil(c * cycles) + 256,
        x = new Float32Array(3 * n),
        l = (i: number) => (left[i] ?? 0) + ((left[i + 1] ?? 0) - (left[i] ?? 0)) * u;
      for (let i = 0; i < n; i++) {
        let low = h[half] * l(a + i);
        for (let k = 1; k <= half; k++) low += h[half + k] * (l(a + i - k) + l(a + i + k));
        low = (2 * low) / sum;
        x[3 * i] = low;
        x[3 * i + 1] = 2 * l(a + i) - low;
        x[3 * i + 2] = ((right[a + i] ?? 0) + ((right[a + i + 1] ?? 0) - (right[a + i] ?? 0)) * u) / 4;
      }
      return { midi, cycle: c, cycles, first, x };
    }),
  };
}

const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x)),
  smooth = (x: number) => {
    const u = clamp(x, 0, 1);
    return u * u * (3 - 2 * u);
  },
  sq = (x: number) => x * x;
/** The same chance every time: a piece sounds twice alike */
function dice(seed: number) {
  const one = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
    return (seed >>> 0) / 2 ** 32;
  };
  return () => Math.sqrt(-2 * Math.log(one() + 1e-12)) * Math.cos(2 * Math.PI * one());
}
/** A bell-shaped average of a curve, some `s` points wide */
function blur(x: Float32Array, s: number) {
  const r = Math.ceil(3 * s),
    w = Array.from({ length: r + 1 }, (_, k) => Math.exp(-sq(k / s) / 2)),
    sum = w.reduce((a, b, k) => a + (k ? 2 * b : b), 0),
    out = new Float32Array(x.length),
    n = x.length - 1;
  for (let i = 0; i <= n; i++) {
    let y = w[0] * x[i];
    for (let k = 1; k <= r; k++) y += w[k] * (x[Math.max(0, i - k)] + x[Math.min(n, i + k)]);
    out[i] = y / sum;
  }
  return out;
}

/** The hands and the breath: pitch (midi) and opening of each oscillator, and strength, brightness and air of both, in decibels */
export function curves(notes: Phrased[], seconds: number, wave: number[], chance = true) {
  const N = notes.filter((n) => n[1] > n[0]).sort((a, b) => a[0] - b[0]),
    n_ = Math.floor(seconds * POINTS) + 2,
    rnd = chance ? dice(3) : () => 0,
    pitch = [new Float32Array(n_), new Float32Array(n_)],
    gate = [new Float32Array(n_), new Float32Array(n_)],
    loud = new Float32Array(n_),
    bright = new Float32Array(n_),
    puff = new Float32Array(n_),
    depth = new Float32Array(n_),
    A = [...N.map((n) => n[0]), 1e9],
    B = N.map((n) => n[1]),
    force = N.map((n) => 20 * Math.log10(Math.max(1e-3, n[3]))),
    usual = [...force].sort((a, b) => a - b)[N.length >> 1] ?? 0,
    slurred = [
      ...N.map((n, k) => n[4].includes('s') && k > 0 && A[k] - B[k - 1] < 0.03 + 0.12 * (A[k] - A[k - 1])),
      false,
    ];
  /** Goes through the points between two moments */
  const span = (a: number, b: number, f: (t: number, i: number) => void) => {
    const z = Math.min(n_, Math.ceil(b * POINTS));
    for (let i = Math.max(0, Math.ceil(a * POINTS)); i < z; i++) f(i / POINTS, i);
  };
  /** How long the change of note lasts: the bigger the leap, the sooner the air lets go; never most of a quick note */
  const change = (k: number) => {
    const leap = Math.abs(N[k][2] - N[k - 1][2]);
    return Math.min(
      leap < 3 ? 0.024 : leap < 8 ? 0.02 : 0.016,
      0.35 * (A[k + 1] - A[k]),
      0.35 * (A[k] - A[k - 1]),
    );
  };

  // The arch of each slur: its highest note is the summit, a little after the middle if there is no other reason
  const arch = new Float32Array(N.length);
  for (let i = 0, j; i < N.length; i = j + 1) {
    j = i;
    while (slurred[j + 1]) j++;
    if (j - i < 2) continue;
    let top = i,
      best = -Infinity;
    for (let k = i; k <= j; k++) {
      const x = N[k][2] - 5 * Math.abs((k - i) / (j - i) - 0.55);
      if (x > best) [best, top] = [x, k];
    }
    for (let k = i; k <= j; k++)
      arch[k] =
        1 - 2.2 * (k < top ? (top - k) / Math.max(1, top - i) : (k - top) / Math.max(1, j - top)) ** 1.5;
  }

  const starts = N.map((_, k) => (k ? A[k] - Math.min(0.05, 0.5 * (A[k] - A[k - 1])) : 0)),
    level: number[] = [];
  N.forEach(([, , m, , how, q], k) => {
    const a = A[k],
      nx = A[k + 1],
      last = k + 1 === N.length;
    let b = Math.min(Math.max(B[k], a + 0.03), nx);
    // The length of what was played is not that of what is written: here the way of playing says it
    if (!last && nx - b < 0.12 * (nx - a) + 0.02 && !how.includes(',')) b = nx;
    const long = b - a,
      goes = slurred[k + 1],
      rest = nx - b > 0.04 || last,
      mine = k % 2,
      P = pitch[mine],
      dot = how.includes('.'),
      hit = /[>^]/.test(how),
      off = Math.abs(q - Math.round(q)) < 0.02 ? 0 : Math.abs(2 * q - Math.round(2 * q)) < 0.04 ? 0.5 : 0.8;
    level.push(force[k] + arch[k] - off + 0.3 * rnd() - (dot ? 0.5 : 0));
    // -- pitch: at once in its place, on the oscillator that is not sounding
    const tune = m + clamp(1.6 * rnd(), -3, 3) / 100;
    span(k < 2 ? 0 : starts[k], starts[k + 2] ?? seconds + 1, (_, i) => (P[i] = tune));
    if (slurred[k]) {
      const leap = Math.abs(m - N[k - 1][2]),
        // The air loses its hold while the fingers move: the two notes, one over the other, already lose 3 dB
        dip = Math.min(5, 0.3 + 0.4 * leap) * Math.min(1, (nx - a) / 0.16) ** 0.5,
        w = 0.009 + 0.0008 * Math.min(12, leap);
      span(a - 4 * w, a + 0.25, (t, i) => {
        const hole = Math.exp(-sq((t - a) / w) / 2);
        loud[i] -= dip * hole;
        bright[i] -= (1.2 + 0.7 * dip) * hole;
        puff[i] += 2.5 * hole;
        // the high harmonics come last
        if (t > a - 0.004)
          bright[i] -= (1.5 + 0.2 * Math.min(leap, 8)) * Math.exp(-Math.max(0, t - a) / 0.03);
      });
    }
    // -- how it begins
    const gap = k ? a - B[k - 1] : 9;
    let up = slurred[k] ? change(k) : 0;
    if (!slurred[k]) {
      const fresh = gap > 0.2 && long > 0.5 && force[k] < usual + 1 && !/[.>^]/.test(how), // after a breath, softly
        low = clamp((74 - m) / 14, 0, 1), // the low notes take longer to speak
        tongue = fresh ? 0.35 : how.includes('r') ? 0.3 : 1;
      up = Math.min(fresh ? 0.085 : how.includes('r') ? 0.05 : hit ? 0.022 : 0.03 + 0.014 * low, 0.4 * long);
      span(a - 0.1, a + 0.7, (t, i) => {
        const on = Math.max(0, t - a);
        if (t > a - up / 2) bright[i] += (1.5 + 2.5 * low) * tongue * Math.exp(-on / 0.03); // the high harmonics speak before the fundamental
        puff[i] += (tongue === 1 ? 11 : 6) * Math.exp(-sq((t - a + up * 0.45) / 0.016) / 2);
        if (tongue === 1 && t > a - up)
          loud[i] +=
            (how.includes('>') ? 3 : how.includes('^') ? 4 : 0.9) *
            Math.exp(-Math.max(0, on - up / 2) / (hit ? 0.11 : 0.045)); // "t": a little more at first
      });
    }
    // -- how it ends
    let stop = nx,
      out = 0;
    if (!goes) {
      const phrase = last || rest || /[,|]/.test(how);
      if (dot || how.includes('^')) {
        const body = dot ? Math.min(0.55 * long, 0.2) : 0.75 * long;
        out = long > 0.15 ? 0.075 : 0.05;
        stop = a + Math.max(0.05, body - out * 0.5);
      } else if (last) {
        out = Math.min(0.9, 0.5 + 0.2 * long);
        stop = b - 0.1;
      } else if (phrase) {
        out = Math.min(0.26, 0.09 + 0.12 * long);
        stop = b - out * (rest ? 0.55 : 0.95);
      } else if (how.includes('r') || N[k + 1][4].includes('r')) {
        out = 0.035;
        stop = b - 0.045;
      } else {
        // the tongue closes the note just before the next: the shorter it is, the sooner it opens again
        out = clamp(0.18 * long, 0.022, 0.045);
        stop = b - clamp(0.2 * long, 0.022, 0.05) * (how.includes('-') ? 0.5 : 1) - out * 0.6;
      }
      // the end of a slur gives way, the end of a phrase dies: strength, and a hint of pitch
      const group = slurred[k],
        fall = last
          ? 9
          : phrase && long > 0.35
            ? 5.5
            : group && long > 1.3
              ? 3.5
              : group && long > 0.2
                ? 2
                : 0;
      if (fall && !dot) {
        const wide = Math.min(0.55 * long, last ? 1.4 : 0.8);
        span(Math.max(a, stop - wide), nx - 0.04, (t, i) => {
          loud[i] -= fall * clamp((t - stop + wide) / wide, 0, 1) ** 1.7;
          if (phrase) P[i] -= 0.07 * clamp((t - stop + 0.12) / (0.12 + out), 0, 1) ** 1.5;
        });
      }
      if (phrase && !dot)
        // the air goes on for a moment after the sound
        span(
          stop - 0.2,
          stop + 0.4,
          (t, i) => (puff[i] += 5 * Math.exp(-sq((t - stop - out * 0.4) / 0.05) / 2)),
        );
    }
    const w = goes ? change(k + 1) : 0;
    span(a - 0.06, goes ? nx + 0.03 : Math.min(nx, stop + 1.2), (t, i) => {
      const here = smooth((t - a) / up + 0.5),
        there = goes ? 1 - smooth((t - nx) / w + 0.5) : (1 - smooth((t - stop) / out)) ** (last ? 1.6 : 1);
      gate[mine][i] = Math.max(gate[mine][i], here * there);
    });
    // -- a long note is born, opens and goes
    if (long > 0.6) {
      const opens = Math.min(2.6, 1.2 + long * 0.6);
      span(a, b, (t, i) => {
        loud[i] +=
          opens *
          (Math.sin(Math.PI * ((t - a) / long) ** 0.75) - 0.62) *
          smooth(Math.min(t - a, b - t) / 0.12);
      });
    }
    // -- the vibrato comes late and grows; in the middle of a slur it does not begin again
    if (how.includes('n')) return;
    if (long > 0.42) {
      const wait = a + (slurred[k] ? 0.12 : 0.28),
        want = Math.min(1, (long - 0.3) / 0.9);
      span(a, nx, (t, i) => (depth[i] = t > wait ? want : slurred[k] ? 0.3 * want : 0));
    } else if (slurred[k] && long > 0.2) span(a, nx, (_, i) => (depth[i] = 0.22));
  });

  // Strength: from one note to the next in 40 ms inside a slur, at once where the tongue is
  const steps = new Float32Array(n_);
  level.forEach((L, k) => {
    const turn = A[k] - (slurred[k] ? 0.02 : 0.046),
      wide = slurred[k] ? 0.04 : 0.002,
      was = k ? level[k - 1] : L;
    span(
      k ? turn : 0,
      k + 1 < N.length ? A[k + 1] - (slurred[k + 1] ? 0.02 : 0.046) : seconds + 1,
      (t, i) => {
        steps[i] = was + (L - was) * clamp((t - turn) / wide, 0, 1);
      },
    );
  });
  const even = blur(steps, 3),
    lag = 1 / (0.16 * POINTS),
    // nobody holds a pipe still: slow wandering, a couple of cents and of tenths of a decibel
    wander = (wide: number, size: number) => {
      const step = 2.2 * wide * POINTS;
      let i0 = 0,
        a = rnd(),
        b = rnd();
      return (i: number) => {
        while (i - i0 >= step) {
          i0 += step;
          a = b;
          b = rnd();
        }
        return (a + (b - a) * smooth((i - i0) / step)) * size * 1.2;
      };
    },
    ofPitch = wander(0.25, 1.1),
    ofLoud = wander(0.12, 0.2),
    ofBright = wander(0.1, 0.4);
  for (let i = 0, d1 = 0, d2 = 0; i < n_; i++) {
    d1 += lag * (depth[i] - d1);
    d2 += lag * (d1 - d2);
    const at = ((i / POINTS) * 100) % wave.length,
      j = at | 0,
      v = wave.length ? (wave[j] + (wave[(j + 1) % wave.length] - wave[j]) * (at - j)) * d2 : 0,
      p = (ofPitch(i) + 4.5 * v) / 100;
    pitch[0][i] += p;
    pitch[1][i] += p;
    loud[i] += even[i] + ofLoud(i) + 0.6 * v;
    bright[i] += ofBright(i) + 1.7 * v;
  }
  return { pitch, gate, loud, bright, puff, usual };
}

const TABLE = 8192;
let sine: Float32Array | null = null;
const db = (x: number) => 10 ** (x / 20);

/** The line, without the hall. All that is inside a sample costs: one sine, six readings of the notes and a few products. */
export function dry(
  notes: Phrased[],
  seconds: number,
  rate: number,
  { tones, vibrato: wave }: Ready,
  tell: (f: number) => void = () => {},
  chance = true,
): Float32Array<ArrayBuffer> {
  const n = Math.ceil(seconds * rate),
    out = new Float32Array(n);
  if (!notes.length) return out;
  const { pitch, gate, loud, bright, puff, usual } = curves(notes, seconds, wave, chance),
    all = loud.length,
    hop = rate / POINTS;
  sine ??= Float32Array.from({ length: TABLE + 1 }, (_, i) => Math.cos((2 * Math.PI * i) / TABLE + 0.9));
  for (let lane = 0; lane < 2; lane++) {
    const G = gate[lane],
      P = pitch[lane],
      late = blur(G, 0.012 * POINTS),
      g = new Float32Array(4 * all); // fundamental, harmonics, those over AIR, and air
    for (let i = 0; i < all; i++) {
      if (G[i] > 2e-4) {
        const L = loud[i] + 20 * Math.log10(G[i]),
          // louder is brighter: the harmonics gain about a decibel and a half for each one of the fundamental, and those on top two and a half
          over = clamp(L - usual, -24, 7),
          one = db(L) * SIZE;
        g[4 * i] = one;
        g[4 * i + 1] = one * db(0.45 * over + bright[i]);
        g[4 * i + 2] = one * db(1.3 * over + 1.5 * bright[i]);
      }
      const open = Math.max(G[i], 0.6 * late[i]); // the air does not close as soon as the sound does
      if (open > 1e-5) g[4 * i + 3] = open * db(usual + 0.6 * (loud[i] - usual) + puff[i]) * SIZE;
    }
    let turn = 0;
    for (let i = 0; i + 1 < all; i++) {
      if (!(i & 4095)) tell((lane + i / all) / 2);
      const c = 4 * i,
        d = c + 4;
      if (g[c + 3] < 1e-7 && g[d + 3] < 1e-7) continue;
      const s0 = Math.ceil(i * hop),
        s1 = Math.min(n, Math.ceil((i + 1) * hop));
      // Between two points it does not travel from the note before to this one: it waits
      const p = P[i],
        p1 = Math.abs(P[i + 1] - p) > 0.3 ? p : P[i + 1],
        f0 = (440 * 2 ** ((p - 69) / 12)) / rate,
        f1 = (440 * 2 ** ((p1 - 69) / 12)) / rate;
      // Between which two notes of the pack it is, and how much of each
      let k = 0;
      while (k + 2 < tones.length && tones[k + 1].midi <= p) k++;
      const T = tones[k],
        U = tones[Math.min(k + 1, tones.length - 1)],
        w = T === U ? 0 : clamp((p - T.midi) / (U.midi - T.midi), 0, 1),
        v = 1 - w,
        va = Math.sqrt(v),
        wa = Math.sqrt(w),
        x = T.x,
        y = U.x,
        r0 = (turn - T.cycles * Math.floor(turn / T.cycles)) * T.cycle,
        z0 = (turn - U.cycles * Math.floor(turn / U.cycles)) * U.cycle,
        one = v * T.first + w * U.first,
        n1 = 1 / hop;
      let gone = 0;
      for (let s = s0; s < s1; s++) {
        const u = (s - i * hop) * n1,
          a = turn + gone,
          e = (a - Math.floor(a)) * TABLE,
          r = r0 + gone * T.cycle,
          z = z0 + gone * U.cycle,
          j = r | 0,
          q = z | 0,
          ru = r - j,
          zu = z - q,
          J = 3 * j,
          Q = 3 * q;
        out[s] +=
          one * (g[c] + (g[d] - g[c]) * u) * sine[(e + 0.5) | 0] +
          (g[c + 1] + (g[d + 1] - g[c + 1]) * u) *
            (v * (x[J] + (x[J + 3] - x[J]) * ru) + w * (y[Q] + (y[Q + 3] - y[Q]) * zu)) +
          (g[c + 2] + (g[d + 2] - g[c + 2]) * u) *
            (v * (x[J + 1] + (x[J + 4] - x[J + 1]) * ru) + w * (y[Q + 1] + (y[Q + 4] - y[Q + 1]) * zu)) +
          (g[c + 3] + (g[d + 3] - g[c + 3]) * u) *
            (va * (x[J + 2] + (x[J + 5] - x[J + 2]) * ru) + wa * (y[Q + 2] + (y[Q + 5] - y[Q + 2]) * zu));
        gone += f0 + (f1 - f0) * u;
      }
      turn += gone;
    }
  }
  return out;
}
