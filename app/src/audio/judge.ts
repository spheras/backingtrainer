import { FFT, hann } from './fft';

/**
 * Listens to what was played, when it is over. It does not transcribe: it knows which note is written at each moment and what the
 * speaker was playing, so it only has to check. In doubt it says so: marking a good note as wrong is the worst it could do.
 */
export interface Expected {
  t0: number;
  t1: number;
  midi: number;
} // seconds from the start of the recording
export type Verdict = 'ok' | 'wrong' | 'missing' | 'doubt';
export interface Heard {
  v: Verdict;
  /** what sounded instead */ midi?: number;
  /** seconds after its moment, against the player's own usual */ off?: number;
  /** how far from the pitch that sounded (`midi`, or the written one) at A 440, in cents; only when it could be read */ cents?: number;
}
/** Notes of a passage too short for the written ones to say by themselves whether somebody plays */
const FEW = 12;
export interface Report {
  notes: Heard[];
  ok: number;
  wrong: number;
  missing: number;
  doubt: number;
  /** 0 to 1 of the notes that could be judged */ accuracy: number;
  /** too little was heard to say anything */ deaf: boolean;
  /** nothing says that anybody played: what sounded does not change with the notes that are written */ nobody: boolean;
  /** the speaker reached the microphone */ leak: boolean;
  /** seconds from leaving the app until being recorded; without a leak it is seen in the playing, so the player's habit is in it, and 0 is not known */ delay: number;
  /** seconds the player tends to come after (or before, negative) the band; null when it cannot be known */ lean:
    number | null;
  /** cents against the band */ tuning: number | null;
}
const median = (a: ArrayLike<number>) => {
  if (!a.length) return 0;
  const s = Float64Array.from(a as number[]).sort(),
    m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};
const WEIGHT = [1, 0.8, 0.6, 0.35];

/** Delay of the speaker in the microphone, by the phase of both. `sure`: how far the peak stands out. */
export function echo(
  mic: ArrayLike<number>,
  ref: ArrayLike<number>,
  sr: number,
  max = 1.2,
): { delay: number; sure: number } {
  const n = sr > 16000 ? 65536 : 32768,
    f = new FFT(n),
    sumR = new Float32Array(n),
    sumI = new Float32Array(n),
    re = new Float32Array(n),
    im = new Float32Array(n),
    w = hann(n),
    blocks = Math.max(1, Math.min(24, Math.floor(mic.length / (n / 2)) - 1)),
    hop = Math.max(1, Math.floor((mic.length - n) / blocks));
  let used = 0;
  for (let b = 0; b <= blocks; b++) {
    const at = Math.max(0, b * hop);
    if (b && at + n > mic.length) break;
    let e = 0;
    for (let i = 0; i < n; i++) {
      re[i] = (mic[at + i] ?? 0) * w[i];
      im[i] = (ref[at + i] ?? 0) * w[i];
      e += im[i] * im[i];
    }
    if (e < 1e-4) continue;
    f.run(re, im);
    used++;
    for (let k = 1; k < n / 2; k++) {
      if (k * sr < 150 * n || k * sr > Math.min(7000, sr * 0.45) * n) continue;
      const j = n - k,
        mr = (re[k] + re[j]) / 2,
        mi = (im[k] - im[j]) / 2,
        rr = (im[k] + im[j]) / 2,
        ri = (re[j] - re[k]) / 2,
        x = mr * rr + mi * ri,
        y = mi * rr - mr * ri,
        m = Math.sqrt(x * x + y * y) + 1e-9;
      sumR[k] += x / m;
      sumI[k] += y / m;
    }
  }
  if (!used) return { delay: 0, sure: 0 };
  for (let k = 1; k < n / 2; k++) {
    sumR[n - k] = sumR[k];
    sumI[n - k] = -sumI[k];
  }
  f.run(sumR, sumI, 1);
  const top = Math.min(n / 2, Math.round(max * sr));
  let best = 0,
    e = 0;
  for (let i = 0; i < top; i++) {
    e += sumR[i] * sumR[i];
    if (sumR[i] > sumR[best]) best = i;
  }
  return { delay: best / sr, sure: sumR[best] / (Math.sqrt(e / top) + 1e-9) };
}

/** How far the peak of the speaker stands out when it is heard, and when it may be */
export const CLEAR = 9;
const HINT = 5;
/** A Bluetooth speaker lets the delay wander some milliseconds, and along a whole piece the peak is blurred: whether it is clear, and at the same
 * place, in some stretch of it */
function somewhere(mic: ArrayLike<number>, ref: ArrayLike<number>, sr: number, delay: number) {
  const LONG = 12 * sr,
    a = Float32Array.from(mic),
    b = Float32Array.from(ref),
    n = Math.min(8, Math.floor(a.length / LONG));
  for (let i = 0; i < n; i++) {
    const at = Math.floor(((a.length - LONG) * i) / Math.max(1, n - 1)),
      e = echo(a.subarray(at, at + LONG), b.subarray(at, at + LONG), sr);
    if (e.sure > CLEAR && Math.abs(e.delay - delay) < 0.03) return true;
  }
  return false;
}

export function judge(
  mic: ArrayLike<number>,
  ref: ArrayLike<number>,
  sr: number,
  expected: Expected[],
  progress: (p: number) => void = () => {},
): Report {
  const N = sr > 16000 ? 4096 : 2048,
    HOP = N / 8,
    SHORT = N / 4; // about 170 ms: enough to tell two semitones apart from the lowest note
  const frames = Math.max(0, Math.floor((mic.length - N) / HOP) + 1),
    bins = N / 2,
    empty = (): Report => ({
      notes: expected.map(() => ({ v: 'doubt' })),
      ok: 0,
      wrong: 0,
      missing: 0,
      doubt: expected.length,
      accuracy: 0,
      deaf: true,
      nobody: false,
      leak: false,
      delay: 0,
      lean: null,
      tuning: null,
    });
  if (!frames || !expected.length) return empty();
  const { delay, sure } = echo(mic, ref, sr),
    leak = sure > CLEAR || (sure > HINT && somewhere(mic, ref, sr, delay));
  progress(0.1);

  // Up to 7 kHz, or as far as the recording goes
  const top = Math.min(bins, Math.ceil((7000 * N) / sr), Math.floor(bins * 0.93)),
    M: Float32Array[] = [],
    B: Float32Array[] = [],
    f = new FFT(N),
    w = hann(N),
    X = new Float32Array(bins),
    Y = new Float32Array(bins),
    late = leak ? Math.round(delay * sr) : 0;
  const slice = new Float32Array(N),
    other = new Float32Array(N);
  for (let i = 0; i < frames; i++) {
    const at = i * HOP;
    for (let k = 0; k < N; k++) {
      slice[k] = mic[at + k];
      other[k] = ref[at + k - late] ?? 0;
    }
    f.pair(slice, other, 0, w, X, Y);
    M.push(X.slice(0, top));
    B.push(Y.slice(0, top));
    if (i % 200 === 0) progress(0.1 + (0.6 * i) / frames);
  }

  /** How much of a note there is in a spectrum */
  let tune = 0;
  const strength = (P: Float32Array, m: number, wide = 0.35) => {
    const f0 = 440 * 2 ** ((m - 69 + tune) / 12);
    let s = 0;
    for (let h = 0; h < 4; h++) {
      const c = (f0 * (h + 1) * N) / sr,
        a = Math.floor(c * 2 ** (-wide / 12)),
        b = Math.ceil(c * 2 ** (wide / 12));
      if (b >= top) break;
      let x = 0;
      for (let k = a; k <= b; k++) if (P[k] > x) x = P[k];
      s += WEIGHT[h] * x;
    }
    return s;
  };

  // What the player adds to the music, moment by moment: with the speaker away, all of it; otherwise what the speaker does not explain
  const P: Float32Array[] = [],
    L: Float32Array[] = [];
  const busy = new Uint8Array(frames),
    D0 = leak ? delay : 0;
  for (const e of expected)
    for (
      let i = Math.max(0, Math.floor(((e.t0 + D0 - 0.1) * sr - N) / HOP));
      i < frames && i * HOP < (e.t1 + D0 + 0.45) * sr;
      i++
    )
      busy[i] = 1;
  const quiet: number[] = [];
  for (let i = 0; i < frames; i++) if (!busy[i]) quiet.push(i);
  const H = new Float32Array(top);
  if (leak) {
    const raw = new Float32Array(top).fill(-1),
      few = quiet.length >= 30,
      all = few ? quiet : Array.from({ length: frames }, (_, i) => i),
      use =
        all.length > 260
          ? Array.from({ length: 260 }, (_, i) => all[Math.floor((i * all.length) / 260)])
          : all,
      b = new Float32Array(use.length),
      r: number[] = [];
    for (let k = 1; k < top; k++) {
      r.length = 0;
      for (let j = 0; j < use.length; j++) b[j] = B[use[j]][k];
      const sorted = b.slice().sort(),
        floor = Math.max(1e-4, sorted[Math.floor(sorted.length * 0.6)]);
      for (let j = 0; j < use.length; j++) if (b[j] >= floor) r.push(M[use[j]][k] / b[j]);
      if (r.length >= 6) {
        r.sort((x, y) => x - y);
        raw[k] = Math.min(10, r[Math.floor(r.length * (few ? 0.6 : 0.25))] * (few ? 1 : 1.5));
      }
    }
    let lastGood = 0;
    for (let k = 0; k < top; k++)
      if (raw[k] < 0) raw[k] = lastGood;
      else lastGood = raw[k];
    for (let k = 0; k < top; k++) {
      let s = 0,
        n = 0;
      for (let j = Math.max(0, k - 7); j <= Math.min(top - 1, k + 7); j++) {
        s += raw[j];
        n++;
      }
      H[k] = s / n;
    }
  }
  // Room: some of what the speaker played a moment ago is still there
  const past = new Float32Array(top);
  for (let i = 0; i < frames; i++) {
    const p = new Float32Array(top),
      l = new Float32Array(top);
    for (let k = 0; k < top; k++) {
      past[k] = Math.max(B[i][k], past[k] * 0.86);
      l[k] = leak ? H[k] * past[k] : 0;
      p[k] = Math.max(0, M[i][k] - 1.5 * l[k]);
    }
    P.push(p);
    L.push(l);
  }
  progress(0.8);

  // When the speaker is not heard (headphones), the delay is the one that makes the written notes appear
  const at = (t: number) => Math.max(0, Math.min(frames - 1, Math.round((t * sr - N / 2) / HOP)));
  const some =
    expected.length > 160 ? expected.filter((_, i) => i % Math.ceil(expected.length / 160) === 0) : expected;
  /** How many of the written notes are there, that much later: near where they start and near where they end, as the middle of a long
   * note says little about its moment */
  const found = (d: number) => {
    let s = 0;
    for (const e of some) {
      const edge = Math.min(0.1, (e.t1 - e.t0) / 2);
      for (const t of [e.t0 + edge, e.t1 - edge]) {
        const p = P[at(t + d)],
          o = Math.max(...[-2, -1, 1, 2].map((c) => strength(p, e.midi + c)));
        if (strength(p, e.midi) > o * 1.2) s += 0.5;
      }
    }
    return s;
  };
  /** The delay, and all the others that would explain the playing almost as well: a little earlier or later, or a whole note away when
   * they all last the same. With few notes one of them more or less means nothing: a delay counts for as much as the ones around it,
   * and going away from the speaker's has to be worth it. */
  const fit = (from: number, to: number) => {
    const STEP = 0.02,
      ds = Array.from({ length: Math.round((to - from) / STEP) + 1 }, (_, i) => from + i * STEP),
      raw = ds.map(found),
      v = raw.map((_, i) => {
        const l = raw.slice(Math.max(0, i - 2), i + 3);
        return l.reduce((a, x) => a + x, 0) / l.length - (leak ? Math.abs(ds[i] - D0) * 10 : 0);
      }),
      most = Math.max(...v);
    let a = v.indexOf(most),
      b = a;
    while (a > 0 && v[a - 1] >= most - 0.5) a--;
    while (b < v.length - 1 && v[b + 1] >= most - 0.5) b++;
    const best = (ds[a] + ds[b]) / 2,
      slack = Math.max(1.5, some.length * 0.03),
      also = ds.filter((d, i) => v[i] >= most - slack && Math.abs(d - best) > 0.03);
    return { best, all: [best - 0.03, best, best + 0.03, ...also] };
  };
  const when = leak ? fit(Math.max(0, D0 - 0.12), D0 + 0.2) : fit(0, 0.6),
    D = when.best, // most people play a little behind or ahead
    soonest = Math.min(...when.all),
    latest = Math.max(...when.all);

  /** Cents from a pitch to the peak between `lo` and `hi`, in the middle of what sounded. Read on the first harmonic high enough to be
   * measured with care, and straight from the microphone; null where the band could be what is read. */
  const read = (e: Expected, midi: number, lo: number, hi: number): number | null => {
    const mid = (e.t0 + e.t1) / 2 + D,
      reach = Math.max(0, (e.t1 - e.t0) / 2 - N / sr / 2),
      f0 = 440 * 2 ** ((midi - 69) / 12),
      h = Math.max(1, Math.ceil(700 / f0)),
      c = (f0 * h * N) / sr,
      a = Math.floor(c * 2 ** (lo / 1200)),
      b = Math.ceil(c * 2 ** (hi / 1200)),
      l: number[] = [];
    if (b + 1 >= top) return null;
    for (let i = at(mid - reach); i <= at(mid + reach); i++) {
      const m = M[i];
      let k = a;
      for (let j = a; j <= b; j++) if (m[j] > m[k]) k = j;
      if (k === a || k === b || m[k] < 5 * L[i][k] || m[k] < 1e-3) continue;
      const y0 = Math.log(m[k - 1] + 1e-9),
        y1 = Math.log(m[k]),
        y2 = Math.log(m[k + 1] + 1e-9);
      l.push(1200 * Math.log2(((k + (y0 - y2) / (2 * (y0 - 2 * y1 + y2) || 1)) * sr) / N / h / f0));
    }
    return l.length ? median(l) : null;
  };
  // A flute is rarely at exactly 440. The short notes say it worse, but without them a fast passage would not be tuned
  const tones = (from: number, to: number) =>
    expected
      .filter((e) => e.t1 - e.t0 >= from && e.t1 - e.t0 < to)
      .map((e) => read(e, e.midi, -60, 60))
      .filter((c) => c !== null);
  let cents = tones(0.2, Infinity);
  const steady = cents.length >= 8;
  if (cents.length < 4) cents = [...cents, ...tones(0.12, 0.2)];
  const tuned = cents.length >= 4;
  if (tuned) tune = Math.max(-45, Math.min(45, median(cents))) / 100;

  // Every note: what is there against what should be there
  const CAND = [-12, -3, -2, -1, 0, 1, 2, 3, 12, -4, 4],
    spec = new Float32Array(top),
    pred = new Float32Array(top);
  const look = (e: Expected, n: number, D: number) => {
    const len = e.t1 - e.t0,
      edge = Math.min(0.06, len * 0.2),
      a = e.t0 + D + edge,
      b = e.t1 + D - edge,
      half = (N / 2 / sr) * 0.62;
    let i = at(a + half),
      j = at(b - half);
    if (j < i) i = j = at((a + b) / 2);
    const mid = (l: Float32Array[], to: Float32Array) => {
      const c = j - i + 1,
        v: number[] = [];
      for (let k = 0; k < top; k++) {
        if (c < 3) {
          let s = 0;
          for (let x = i; x <= j; x++) s += l[x][k];
          to[k] = s / c;
        } else {
          v.length = 0;
          for (let x = i; x <= j; x += Math.max(1, Math.floor(c / 9))) v.push(l[x][k]);
          v.sort((x, y) => x - y);
          to[k] = v[v.length >> 1];
        }
      }
    };
    mid(P, spec);
    mid(L, pred);
    const s = CAND.map((c) => strength(spec, e.midi + c)),
      own = s[4],
      hide = CAND.map((c) => strength(pred, e.midi + c));
    const f0 = 440 * 2 ** ((e.midi - 69 + tune) / 12),
      peak = (h: number, by = 0) => {
        const c = (f0 * 2 ** (by / 12) * h * N) / sr;
        let x = 0;
        for (let k = Math.floor(c * 0.985); k <= Math.ceil(c * 1.015) && k < top; k++)
          x = Math.max(x, spec[k]);
        return x;
      };
    return {
      e,
      n,
      len,
      s,
      own,
      hide,
      /** whether that other pitch has its own first harmonics, or only one that may belong to another note */
      real: CAND.map((c) => Math.max(peak(1, c), peak(2, c)) > 0.3 * Math.max(peak(3, c), peak(4, c))),
      odd: peak(1) + peak(3),
      even: peak(2) + peak(4),
      sub: Math.min(peak(0.5), peak(1.5)), // both, as one of them alone may be a neighbour
    };
  };
  type Look = ReturnType<typeof look>;
  // Every pitch there may be, also those of the mistakes
  const lowest = Math.min(...expected.map((e) => e.midi)) - 4,
    pitches = Array.from(
      { length: Math.max(...expected.map((e) => e.midi)) + 5 - lowest },
      (_, i) => lowest + i,
    ),
    seen = expected.map((e, n) => ({ ...look(e, n, D), all: pitches.map((m) => strength(spec, m)) }));
  const near = [1, 2, 3, 5, 6, 7],
    loud = median(seen.map((x) => Math.max(x.own, ...near.map((k) => x.s[k])))),
    noise =
      quiet.length > 20
        ? [...quiet.map((i) => strength(P[i], expected[0].midi))].sort((a, b) => a - b)[
            Math.floor(quiet.length * 0.9)
          ]
        : 0,
    floor = Math.max(0.2 * loud, noise * 1.6, N * 1e-5); // the last one, for a microphone that gives nothing
  /** Whether somebody plays at all. A drone, a hum or what is left of the band may have something of a written note in it all the time:
   * whoever plays it makes it stand out when it is written, against when others are. In logarithms; the usual with somebody is above 2. */
  const least = Math.max(0.05 * median(seen.map((x) => Math.max(...x.s))), N * 1e-5),
    /** `what`: the pitch of each note */ apart = (what: number[]) =>
      seen.flatMap((x) => {
        const m = what[x.n],
          k = m - lowest,
          rest = seen.filter((y) => Math.abs(y.n - x.n) > 1 && (what[y.n] - m) % 12);
        return rest.length && pitches[k]
          ? [Math.log((x.all[k] + least) / (median(rest.map((y) => y.all[k])) + least))]
          : [];
      }),
    stands = apart(expected.map((e) => e.midi));
  const rivalOf = (x: Look) => near.reduce((k, c) => (x.s[c] > x.s[k] ? c : k));
  /** Whether what sounded is a written note so close that the window reaches it: a late change, or the room still ringing. In a short
   * note its octaves count too, and so does what is beside it if that sounds as well: it is the same note, sharp or flat. */
  const nearby = (x: Look, midi: number) =>
    expected.slice(Math.max(0, x.n - 4), x.n + 5).some((e) => {
      const far = Math.abs(e.midi - midi);
      return (
        e !== x.e &&
        e.t1 > x.e.t0 - 0.1 &&
        e.t0 < x.e.t1 + 0.1 &&
        (!far ||
          (x.len < 0.45 && far === 12) ||
          (x.len < N / sr &&
            far === 1 &&
            x.s[CAND.indexOf(e.midi - x.e.midi)] > 0.4 * x.s[CAND.indexOf(midi - x.e.midi)]))
      );
    });
  const first = (x: Look, pure = 0.03): Heard => {
    const k = rivalOf(x),
      rival = x.s[k],
      who = x.e.midi + CAND[k];
    if (x.own < floor && rival < floor) {
      if (x.own > 0.7 * floor && x.own > 3 * rival) return { v: 'ok' }; // soft, as the lowest notes are, and nothing else sounds
      // The band may be covering it, or it was too soft or too short to say
      const unsure = x.hide[4] > 0.3 * loud || x.len < 0.2 || x.own > floor * 0.25;
      return { v: unsure ? 'doubt' : 'missing' };
    }
    if (x.own >= rival * 0.92) {
      const octave = (by: number): Heard =>
        x.len < 0.45 && nearby(x, x.e.midi + by) ? { v: 'doubt' } : { v: 'wrong', midi: x.e.midi + by };
      if (
        x.len > 0.2 &&
        x.odd < pure * x.even &&
        x.s[8] > x.own &&
        x.hide[8] < 0.3 * x.s[8] &&
        x.hide[4] < x.own
      )
        return octave(12);
      if (x.len > 0.2 && x.sub > 0.3 * x.odd && x.hide[0] < 0.15 * x.s[0]) return octave(-12);
      return { v: x.own >= floor ? 'ok' : 'doubt' };
    }
    if (
      x.len < 0.14 ||
      !x.real[k] ||
      rival < x.own * 2.2 || // the written note sounds too
      rival < floor * 1.3 ||
      x.hide[k] > 0.6 * rival ||
      x.hide[4] > 5 * rival
    )
      return { v: 'doubt' };
    if ((x.len < 0.45 || x.own > floor * 0.8) && nearby(x, who)) return { v: 'doubt' };
    return { v: 'wrong', midi: who };
  };
  /** A mistake is only one if nothing else explains it, at any of the delays that are possible */
  const excused = (x: Look, h: Heard) => {
    const { e } = x,
      a = Math.round((e.t0 + soonest) * sr),
      b = Math.round((e.t1 + latest) * sr);
    if (a < 0 || b > mic.length) return true; // it was not recorded whole
    for (let i = a, still = 0; i < b; i++) {
      still = mic[i] ? 0 : still + 1;
      if (still > 0.05 * sr) return true; // no microphone is that silent: it was cut off
    }
    const by = h.midi === undefined ? 0 : h.midi - e.midi;
    if (Math.abs(by) === 1) {
      // sharp or flat, or with vibrato, is not another note
      const c = read(e, e.midi, by > 0 ? -60 : -160, by > 0 ? 160 : 60);
      if (c === null ? !tuned : (c - tune * 100) * by < 65) return true;
    }
    for (const d of when.all) {
      const y = look(e, x.n, d);
      if (Math.abs(by) === 12) {
        if (first(y, 0.06).midi !== h.midi) return true;
      } else if (y.own >= floor && y.own >= y.s[rivalOf(y)] * 0.92) return true;
    }
    return false;
  };
  const out: Heard[] = seen.map((x) => {
    const mid = ((x.e.t0 + x.e.t1) / 2 + D) * sr;
    if (mid < 0 || mid > mic.length) return { v: 'doubt' };
    const h = first(x);
    if ((h.v === 'wrong' || h.v === 'missing') && excused(x, h)) return { v: 'doubt' };
    const c = h.v === 'ok' || h.v === 'wrong' ? read(x.e, h.midi ?? x.e.midi, -80, 80) : null;
    return c === null ? h : { ...h, cents: Math.round(c) };
  });

  // Moments: when the written pitch comes in, seen with a short window
  const hs = hann(SHORT),
    offs: { n: number; off: number }[] = [];
  for (const x of seen) {
    if (out[x.n].v !== 'ok' || x.len < 0.16 || x.hide[4] > 0.25 * x.own) continue;
    const prev = expected[x.n - 1];
    if (prev && prev.midi === x.e.midi && x.e.t0 - prev.t1 < 0.08) continue;
    const f0 = 440 * 2 ** ((x.e.midi - 69 + tune) / 12),
      from = x.e.t0 + D - 0.24,
      step = 0.008,
      lv: number[] = [];
    for (let t = from; t < x.e.t0 + D + Math.min(0.36, x.len); t += step) {
      const a = Math.round(t * sr) - SHORT / 2;
      let p = 0;
      for (const h of [1, 2]) {
        const w = (2 * Math.PI * f0 * h) / sr,
          c = 2 * Math.cos(w);
        let s1 = 0,
          s2 = 0;
        for (let i = 0; i < SHORT; i++) {
          const s0 = (mic[a + i] ?? 0) * hs[i] + c * s1 - s2;
          s2 = s1;
          s1 = s0;
        }
        p += Math.sqrt(Math.max(0, s1 * s1 + s2 * s2 - c * s1 * s2));
      }
      lv.push(p);
    }
    const high = [...lv].sort((a, b) => a - b)[Math.floor(lv.length * 0.8)],
      low = lv.slice(0, 31).findLastIndex((v) => v < high * 0.35),
      i = lv.findIndex((v, k) => k > low && v > high * 0.5 && (lv[k + 4] ?? v) > high * 0.5);
    if (
      i < 2 || // what sounds and stops before its moment is the note before
      lv[0] > high * 0.35
    )
      continue;
    offs.push({ n: x.n, off: from + i * step - x.e.t0 });
  }
  const usual = offs.length >= 6 ? median(offs.map((o) => o.off)) : null;
  if (usual !== null) for (const o of offs) out[o.n].off = o.off - usual;
  /** In a passage of a few notes, two wrong ones hide the rest: there it is also asked whether what was heard stands out where it was */
  const nobody =
    stands.length >= 4 &&
    median(stands) < 1 &&
    (expected.length > FEW || median(apart(out.map((h, n) => h.midi ?? expected[n].midi))) < 1);
  const count = (v: Verdict) => out.filter((x) => x.v === v).length,
    ok = count('ok'),
    wrong = count('wrong'),
    missing = count('missing'),
    doubt = count('doubt'),
    sure2 = ok + wrong + missing;
  progress(1);
  return {
    notes: out,
    ok,
    wrong,
    missing,
    doubt,
    accuracy: sure2 ? ok / sure2 : 0,
    nobody,
    deaf: nobody || ok < Math.max(3, 0.2 * out.length) || sure2 < 0.4 * out.length,
    leak,
    delay: leak ? delay : (usual ?? (latest - soonest < 0.15 ? D : 0)),
    lean: leak && usual !== null ? usual - delay : null,
    tuning: steady ? Math.round(tune * 100) : null,
  };
}
