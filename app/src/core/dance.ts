/**
 * What the fingers dance over a melody, in the hard ways of the rain of notes (core/hero.ts). A tune that is lovely to play on an instrument may be dull to
 * tap: a note each half a second, and nothing between them. So beats are put in the gaps, on the fractions of the bar where the band plays, and everything
 * is shared between two hands in figures that come back: a trill, a stair, a zigzag. What is fun is to see the figure coming, and to get it into the hands.
 *
 * A phrase of four bars has one rhythm and one figure: it is seen, it comes again, it comes the other way round, and then something breaks it.
 * There are six levels, and `Climb` goes from one to the next at the end of a phrase, if what has been tapped deserves it.
 * The same work has always the same dance: it is learnt. Pure.
 */
import { thin, type Gem, type Run } from './hero';

export interface Dance {
  /** seconds between two taps, at least */ gap: number;
  /** and between two notes of the melody */ notes: number;
  /** how much of the grid is filled, from 0 to 1 */ fill: number;
  /** seconds between two taps of the same hand, at least */ hand: number;
  /** how often both hands come down together: once in so many bars */ both: number;
}
export const LEVELS: Dance[] = [
  { gap: 0.32, notes: 0.24, fill: 0.4, hand: 0.36, both: Infinity },
  { gap: 0.25, notes: 0.18, fill: 0.55, hand: 0.32, both: Infinity },
  { gap: 0.19, notes: 0.12, fill: 0.6, hand: 0.28, both: 8 },
  { gap: 0.17, notes: 0.12, fill: 0.7, hand: 0.25, both: 4 },
  { gap: 0.14, notes: 0.12, fill: 0.76, hand: 0.22, both: 2 },
  { gap: 0.115, notes: 0.11, fill: 0.84, hand: 0.19, both: 1 },
];
export interface Work {
  id: string;
  solo: readonly (readonly [q: number, d: number, midi: number, v?: number])[];
  /** when something else sounds, in quarters: the band, or the other voice */ band: readonly number[];
  /** where each bar begins */ bars: readonly number[];
  /** quarters in a beat */ beat: number;
  end: number;
  sec: (q: number) => number;
  rate: number;
}

/** Always the same numbers for the same words */
function dice(seed: string) {
  let h = 2166136261;
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => {
    h = (h + 0x6d2b79f5) | 0;
    let t = Math.imul(h ^ (h >>> 15), 1 | h);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ── The rhythm ── */
const SMALL: Record<number, string[]> = {
  1: ['x', '.'],
  2: ['x.', 'xx', '.x'],
  3: ['x..', 'x.x', 'xx.', 'xxx', '.xx'],
  4: ['x...', 'x.x.', 'x.xx', 'xxx.', 'xx.x', 'x..x', '..xx', 'xxxx'],
};
/** The ways of filling a beat that has been cut in so many */
function cells(n: number): string[] {
  if (SMALL[n]) return SMALL[n];
  const half = cells(n / 2);
  return half.flatMap((a) => half.map((b) => a + b)).filter((x) => x.includes('x'));
}
/** Into how many a beat is cut: in halves of halves, or first in three if that is how it is felt */
function cuts(beat: number, seconds: number, gap: number): number {
  const three = Math.abs((beat / 1.5) % 1) < 1e-6 && beat % 1 !== 0;
  let n = 1;
  for (const k of three ? [3, 6, 12] : [2, 4, 8]) if (seconds / k >= gap * 0.97) n = k;
  return n;
}
const near = (l: readonly number[], q: number, by: number) => {
  let a = 0,
    b = l.length;
  while (a < b) {
    const m = (a + b) >> 1;
    if (l[m] < q - by) a = m + 1;
    else b = m;
  }
  return a < l.length && l[a] <= q + by;
};
/** It is counted in three: something sounds on its thirds, and nothing on its halves */
const triple = (l: readonly number[], q: number, beat: number) =>
  [1, 2].some((k) => near(l, q + (beat * k) / 3, 0.03)) &&
  ![0.25, 0.5, 0.75].some((k) => near(l, q + beat * k, 0.03));

/* ── The figures ── */
/** Lanes, from the left: 0 and 1 are of a hand, and 2 and 3 of the other. The first ones never ask a hand for two in a row, and can go fast. */
const FIGURES: number[][] = [
  [1, 2], // a trill
  [0, 3], // a wide one
  [0, 2, 1, 3], // a zigzag
  [1, 2, 0, 3], // it opens
  [0, 3, 1, 2], // it closes
  [1, 2, 1, 3], // a hand stays, and the other one goes
  [0, 2, 0, 3],
  [0, 3, 1, 3, 1, 2, 0, 2],
  [0, 1, 2, 3], // a stair
  [0, 1, 2, 3, 2, 1],
  [1, 1, 2, 2], // two and two
  [0, 1, 3, 2],
  [1, 1, 1, 1, 2, 2, 2, 2], // a row, and change
  [0, 0, 1, 1, 2, 2, 3, 3],
  [0, 1, 0, 1, 2, 3, 2, 3],
];
const hand = (lane: number) => lane >> 1;

interface Tap {
  q: number;
  at: number;
  /** it is the same as `at` if it is not held */ end: number;
  /** nothing, if it is only a beat */ midi?: number;
  d: number;
  lane: number;
  bar: number;
}
/** Bars that go together, and beats of a bar that go together */
const PHRASE = 4;

/** Where each bar begins, and how many of them are before the first whole one */
function lines(w: Pick<Work, 'bars' | 'end'>): { starts: number[]; ends: number[]; first: number } {
  const starts = w.bars.filter((q) => q < w.end - 1e-6);
  if (!starts.length || starts[0] > 1e-6) starts.unshift(0);
  const ends = starts.map((_, i) => starts[i + 1] ?? w.end);
  // A first bar that is short belongs to nobody
  return { starts, ends, first: ends.length > 1 && ends[0] - starts[0] < ends[1] - starts[1] - 1e-6 ? 1 : 0 };
}
/** Where each phrase begins, in quarters: the bars that are before the first one go with it */
export function cutsOf(w: Pick<Work, 'bars' | 'end'>): number[] {
  const { starts, first } = lines(w);
  return starts.filter((_, i) => i >= first && (i - first) % PHRASE === 0).map((q, i) => (i ? q : 0));
}
/** `of`: from 0 to the last of `LEVELS` */
export function dance(w: Work, of: number): Gem[] {
  const { sec, rate, beat } = w,
    { fill, both, gap, hand: HAND } = LEVELS[of],
    roll = dice(`${w.id}/${of}`),
    notes = thin(w.solo, sec, LEVELS[of].notes, rate),
    band = [...new Set(w.band)].sort((a, b) => a - b);
  if (!notes.length) return [];
  const tune = notes.map((n) => n.q),
    all = [...new Set([...band, ...tune])].sort((a, b) => a - b),
    last = notes.at(-1)!,
    { starts, ends, first } = lines(w),
    barOf = (q: number) =>
      Math.max(
        0,
        starts.findLastIndex((b) => b <= q + 1e-4),
      );

  /* What is tapped */
  const taps: Tap[] = [],
    level: number[] = [];
  let before = '';
  const phraseOf = (bar: number) => Math.max(0, Math.floor((bar - first) / PHRASE)),
    phrases = phraseOf(starts.length - 1) + 1;
  for (let p = 0; p < phrases; p++) {
    // It grows and takes a breath, and the last one is the one with the most
    const want = fill * (p === 0 ? 0.75 : p === phrases - 1 ? 1.2 : ([1, 0.85, 1.2, 0.7][p % 4] ?? 1));
    level.push(want / fill);
    const beats: { q: number; long: number; k: number; bar: number; of: number }[] = [];
    for (
      let b = p === 0 ? 0 : first + p * PHRASE;
      b < Math.min(starts.length, first + (p + 1) * PHRASE);
      b++
    ) {
      const n = (ends[b] - starts[b]) / beat,
        // The beats of a first bar that is short are counted from its end
        from = b < first ? starts[b] + (n - Math.floor(n + 1e-6)) * beat : starts[b],
        of = Math.max(1, Math.floor(n + 1e-6));
      for (let k = 0; k < of; k++)
        beats.push({ q: from + k * beat, long: Math.min(beat, ends[b] - from - k * beat), k, bar: b, of });
    }
    if (!beats.length) continue;
    const mid = beats[beats.length >> 1].q,
      n = cuts(beat, (sec(mid + beat) - sec(mid)) / rate, gap);
    /** How much a way of filling the beat goes with what sounds there in the whole phrase */
    const suits = (cell: string, group: typeof beats) => {
      let sum = 0,
        full = 0;
      for (const b of group)
        for (let i = 0; i < n; i++) {
          const q = b.q + (b.long * i) / n,
            mine = near(tune, q, 0.03),
            sounds = near(band, q, 0.03);
          if (cell[i] === 'x' || mine) full++;
          if (mine) continue;
          // With nobody else, the beat itself is what there is to go by
          sum += cell[i] === 'x' ? (sounds ? 1 : band.length ? -0.45 : i ? 0.1 : 0.5) : sounds ? -0.35 : 0;
        }
      const slots = group.length * n;
      return sum / slots - 1.6 * Math.abs(full / slots - Math.min(1, want));
    };
    const pick = (group: typeof beats, not: string) =>
      cells(n)
        .map((c) => ({ c, s: suits(c, group) - (c === not ? 0.25 : 0) + 0.22 * roll() }))
        .reduce((a, b) => (b.s > a.s ? b : a)).c;
    const even = (b: (typeof beats)[number]) => (b.of === 1 ? (b.bar - first) % 2 === 0 : b.k % 2 === 0),
      a = pick(beats.filter(even), before),
      odd = beats.filter((b) => !even(b)),
      z = odd.length ? pick(odd, a) : a,
      // What breaks it at the end: a run, or a breath
      over = p % 2 === 0 || p === phrases - 1 ? 'x'.repeat(n) : 'x'.padEnd(n, '.');
    before = a;
    for (const b of beats) {
      const closes = b.bar === first + p * PHRASE + PHRASE - 1 && b.k >= b.of / 2,
        cell = closes ? over : even(b) ? a : z,
        three = n % 3 !== 0 && triple(all, b.q, beat),
        m = three ? ((sec(b.q + beat) - sec(b.q)) / rate / 3 >= gap * 0.97 ? 3 : 1) : n;
      for (let i = 0; i < m; i++) {
        const q = b.q + (b.long * i) / m,
          at = sec(q);
        if (three ? i && cell.indexOf('x', 1) < 0 : cell[i] !== 'x') continue;
        if (at > last.at - 1e-3) break;
        // Before the melody comes in, only with the band
        if (q < tune[0] && band.length && !near(band, q, 0.03)) continue;
        taps.push({ q, at, end: at, d: 0, lane: -1, bar: b.bar });
      }
    }
  }
  const keep = gap * 0.9 * rate,
    said = notes.map((x, i): Tap => {
      const next = notes[i + 1]?.at ?? Infinity,
        till = Math.min(sec(x.q + x.d), next) - 0.12 * rate,
        bar = barOf(x.q),
        long = (till - x.at) / rate;
      // While a hand holds, the other one is alone: not always, or they would never play together
      return {
        ...x,
        end: long >= 1.7 || (long >= 0.75 && phraseOf(bar) % 2 === 1) ? till : x.at,
        lane: -1,
        bar,
      };
    }),
    free = taps.filter(
      (t) =>
        !near(
          said.map((x) => x.at),
          t.at,
          keep,
        ),
    ),
    l = [...said, ...free]
      .sort((a, b) => a.at - b.at)
      .filter((t, i, s) => t.midi !== undefined || !i || t.at - s[i - 1].at >= keep);

  /* Where: a figure for each bar, and the same one for what is the same */
  const lastOf = [-9, -9],
    until = [-9, -9],
    used: number[] = [];
  let known = new Map<string, [f: number, flip: boolean]>(),
    phrase = -1,
    pitch = 0,
    lane = 1;
  const lay = (bar: Tap[], f: number, flip: boolean): { lanes: number[]; cost: number } => {
    const was = [...lastOf],
      busy = [...until],
      fig = FIGURES[f],
      lanes: number[] = [];
    let cost = 0,
      m = pitch,
      x = lane;
    bar.forEach((t, i) => {
      let to = fig[i % fig.length];
      if (flip) to = 3 - to;
      // The other hand is holding something: this one does it all
      const taken = busy.findIndex((u) => u > t.at - 0.05 * rate);
      if (taken === hand(to)) to = (1 - taken) * 2 + (to % 2);
      const h = hand(to),
        dt = (t.at - was[h]) / rate;
      if (dt < HAND) cost += 3 + (6 * (HAND - dt)) / HAND;
      if (to === x && dt < HAND * 1.3) cost += 1;
      if (t.midi !== undefined) {
        if (m && Math.sign(t.midi - m) * Math.sign(to - x) < 0) cost += 0.45;
        m = t.midi;
      }
      was[h] = Math.max(t.at, t.end);
      if (t.end > t.at) busy[h] = t.end;
      lanes.push((x = to));
    });
    return { lanes, cost: cost / Math.max(1, bar.length) };
  };
  for (let b = 0; b < starts.length; b++) {
    const bar = l.filter((t) => t.bar === b);
    if (phraseOf(b) !== phrase) {
      phrase = phraseOf(b);
      known = new Map();
    }
    if (!bar.length) continue;
    const looks = bar.map((t) => (t.q - starts[b]).toFixed(2)).join(),
      same = known.get(looks),
      turn = (b - first) % PHRASE === 2;
    let best: [number, boolean] | undefined, lanes: number[] | undefined;
    if (same) {
      best = [same[0], same[1] !== turn];
      const x = lay(bar, ...best);
      // What cannot be done from here is not repeated
      if (x.cost < 1) lanes = x.lanes;
    }
    if (!lanes) {
      let low = Infinity;
      for (let f = 0; f < FIGURES.length; f++)
        for (const flip of [false, true]) {
          const x = lay(bar, f, flip),
            c = x.cost + 0.12 * used.slice(-6).filter((u) => u === f).length + 0.3 * roll();
          if (c < low) [low, best, lanes] = [c, [f, flip], x.lanes];
        }
      known.set(looks, best!);
      used.push(best![0]);
    }
    bar.forEach((t, i) => {
      t.lane = lanes![i];
      const h = hand(t.lane);
      lastOf[h] = Math.max(t.at, t.end);
      if (t.end > t.at) until[h] = t.end;
      if (t.midi !== undefined) pitch = t.midi;
      lane = t.lane;
    });
  }
  return finish(l, HAND, rate, (bar) => {
    const p = phraseOf(bar);
    return level[p] >= 1 || (bar - first) % PHRASE === 0 ? both : Infinity;
  });
}

/** What two hands cannot do is put right, and here and there both come down at once */
function finish(l: Tap[], HAND: number, rate: number, both: (bar: number) => number): Gem[] {
  const out: Tap[] = [],
    was = [-9, -9],
    until = [-9, -9];
  for (const t of l) {
    const can = (h: number) => until[h] < t.at - 0.05 * rate && (t.at - was[h]) / rate >= HAND * 0.93;
    let h = hand(t.lane);
    if (!can(h)) {
      if (can(1 - h)) t.lane = 3 - t.lane;
      else if (t.midi === undefined) continue;
      // A note is never left out: it goes to the hand that is the least busy, and nothing else is held
      else {
        if (until[h] >= t.at - 0.05 * rate || was[1 - h] < was[h]) t.lane = 3 - t.lane;
        const o = out.findLast((x) => hand(x.lane) === hand(t.lane));
        if (o && o.end > t.at - 0.1 * rate) o.end = o.at;
      }
    }
    h = hand(t.lane);
    was[h] = Math.max(t.at, t.end);
    if (t.end > t.at) until[h] = t.end;
    out.push(t);
  }
  let bar = -99;
  const more: Tap[] = [];
  out.forEach((t, i) => {
    const every = both(t.bar),
      h = 1 - hand(t.lane),
      apart = Math.max(0.3, HAND * 1.15) * rate;
    if (t.midi === undefined || t.bar - bar < every || Math.abs(t.q - Math.round(t.q)) > 1e-3) return;
    if (i && t.at - out[i - 1].at < HAND * 0.93 * rate) return;
    if (out[i + 1] && out[i + 1].at - t.at < HAND * 0.93 * rate) return;
    // The other hand has to be free, before and after
    for (let j = i - 1; j >= 0 && j > i - 12; j--)
      if (hand(out[j].lane) === h && Math.max(out[j].at, out[j].end) > t.at - apart) return;
    for (let j = i + 1; j < out.length && out[j].at < t.at + apart; j++) if (hand(out[j].lane) === h) return;
    more.push({ ...t, midi: undefined, d: 0, end: t.at, lane: 3 - t.lane });
    bar = t.bar;
  });
  return [...out, ...more]
    .sort((a, b) => a.at - b.at)
    .map((t) => ({
      at: t.at,
      end: t.end,
      lane: t.lane,
      midi: t.midi ?? 0,
      d: t.d,
      is: 'coming',
      held: 0,
      ...(t.midi === undefined && { beat: true as const }),
    }));
}

/** What has to be hit to go up a level, two levels, or down one */
const UP = 0.88,
  TWO = 0.97,
  DOWN = 0.6;
/** One time through a work that gets harder as it is done well: at the end of each phrase, the next one is chosen */
export class Climb {
  /** from 0 */ level = 0;
  top = 0;
  /** where the phrases begin, in seconds of the recording */ readonly cuts: number[];
  /** the melody, with the very notes that will be in the run at any level: whoever draws them knows them by themselves */ readonly tune: Gem[];
  private next = 1;
  private hits = 0;
  private gone = 0;
  private made: Gem[][] = [];
  private known = new Map<number, Gem>();
  constructor(private w: Work) {
    this.cuts = cutsOf(w).map((q) => w.sec(q));
    // The last level has them all, or nearly
    for (let i = LEVELS.length - 1; i >= 0; i--)
      for (const g of this.of(i)) if (!g.beat && !this.known.has(g.at)) this.known.set(g.at, { ...g });
    this.tune = [...this.known.values()].sort((a, b) => a.at - b.at);
  }
  private of(level: number) {
    return (this.made[level] ??= dance(this.w, level));
  }
  /** What comes from one moment to another, at a level */
  private from(level: number, a: number, b = Infinity): Gem[] {
    return this.of(level)
      .filter((g) => g.at >= a - 1e-3 && g.at < b - 1e-3)
      .map((g) => (g.beat ? { ...g } : Object.assign(this.known.get(g.at)!, { lane: g.lane, end: g.end })));
  }
  begin(): Gem[] {
    return this.from(0, -Infinity);
  }
  /** The most that there may be at once, to get it ready */
  most(): Gem[] {
    return this.of(LEVELS.length - 1);
  }
  /** `now` and `ahead`, in seconds of the recording: what is nearer than that is already seen, and does not change */
  look(run: Run, now: number, ahead: number) {
    while (this.next < this.cuts.length && this.cuts[this.next] <= now + ahead) {
      const at = this.cuts[this.next++],
        hits = run.hits - this.hits,
        all = hits + run.gone - this.gone;
      if (all < 5) continue;
      [this.hits, this.gone] = [run.hits, run.gone];
      const share = hits / all,
        by = share >= TWO ? 2 : share >= UP ? 1 : share < DOWN ? -1 : 0,
        to = Math.max(0, Math.min(LEVELS.length - 1, this.level + by));
      if (to === this.level) continue;
      const up = to > this.level;
      this.level = to;
      this.top = Math.max(this.top, to);
      // What is still held when the phrase begins would be in the way
      for (const g of run.gems)
        if (g.at < at && g.end > at - 0.15 * run.rate) g.end = Math.max(g.at, at - 0.15 * run.rate);
      run.swap(at, this.from(to, at));
      run.say({ is: 'level', level: to + 1, up });
    }
  }
}
