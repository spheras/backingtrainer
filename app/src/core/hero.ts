/**
 * The game of tapping the melody of a work as it comes (screens/Hero.vue): which notes there are, in which lane, and what each tap is worth. Pure.
 * See docs/design/games.md.
 */
export interface Way {
  id: 'beat' | 'easy' | 'normal' | 'hard';
  name: string;
  says: string;
  /** one is the whole screen: only the rhythm counts */ lanes: 1 | 3 | 4 | 5;
  /** seconds between two notes, at least: the ones between are left to the band */ gap: number;
  /** how far from its moment a note may be tapped, in seconds */ near: number;
}
/** With `t` */
export const WAYS: Way[] = [
  {
    id: 'beat',
    name: 'Only the rhythm',
    says: 'The whole screen is one button: tap every note, as it is written',
    lanes: 1,
    gap: 0.12,
    near: 0.14,
  },
  { id: 'easy', name: 'Easy', says: 'Three lanes, and only the main notes', lanes: 3, gap: 0.5, near: 0.18 },
  {
    id: 'normal',
    name: 'Normal',
    says: 'Four lanes, and nearly all the notes',
    lanes: 4,
    gap: 0.27,
    near: 0.15,
  },
  { id: 'hard', name: 'Hard', says: 'Five lanes, and every note', lanes: 5, gap: 0.12, near: 0.12 },
];
export interface Gem {
  /** seconds of the recording */ at: number;
  /** until when it is held; the same as `at` if it is not */ end: number;
  lane: number;
  midi: number;
  /** what is written, in quarters */ d: number;
  is: 'coming' | 'hit' | 'missed';
  /** how far it was held, in seconds of the recording */ held: number;
}
const /** From this length on, a note is held */ LONG = 0.6,
  /** and it can be let go this much before its end */ AIR = 0.12,
  /** notes that are looked at together, to share the lanes out */ PHRASE = 9;

/** From left to right as from low to high, and a repeated note where it was: what the hand does is what the melody does */
export function lanes(midi: number[], many: number): number[] {
  const out: number[] = [];
  midi.forEach((m, i) => {
    const from = Math.max(0, Math.min(i - (PHRASE >> 1), midi.length - PHRASE)),
      l = midi.slice(from, from + PHRASE),
      lo = Math.min(...l),
      hi = Math.max(...l);
    let x = hi === lo ? (many - 1) / 2 : ((m - lo) / (hi - lo)) * (many - 1);
    x = Math.round(x);
    if (i) {
      const up = Math.sign(m - midi[i - 1]),
        before = out[i - 1];
      if (!up) x = before;
      else if (Math.sign(x - before) !== up) x = before + up;
    }
    out.push(Math.max(0, Math.min(many - 1, x)));
  });
  return out;
}
/** The notes of a work for one of the ways of playing. `sec`: from quarters to seconds; `rate`: how fast it is going to go. */
export function chart(
  solo: readonly (readonly [q: number, d: number, midi: number, v?: number])[],
  sec: (q: number) => number,
  way: Pick<Way, 'lanes' | 'gap'>,
  rate = 1,
): Gem[] {
  const l: { q: number; d: number; midi: number; at: number }[] = [],
    strong = (q: number) =>
      Math.abs(q - Math.round(q)) < 1e-3 ? 2 : Math.abs(q * 2 - Math.round(q * 2)) < 1e-3 ? 1 : 0;
  for (const [q, d, midi] of solo) {
    const x = { q, d, midi, at: sec(q) },
      last = l.at(-1);
    if (last && (x.at - last.at) / rate < way.gap - 1e-6) {
      // The one on the beat is the one that is kept
      if (strong(q) > strong(last.q) && (x.at - (l.at(-2)?.at ?? -9)) / rate >= way.gap) l[l.length - 1] = x;
      continue;
    }
    l.push(x);
  }
  const where = lanes(
    l.map((x) => x.midi),
    way.lanes,
  );
  return l.map((x, i) => {
    const end = Math.min(sec(x.q + x.d), l[i + 1]?.at ?? Infinity) - AIR * rate;
    return {
      at: x.at,
      end: (end - x.at) / rate >= LONG ? end : x.at,
      lane: where[i],
      midi: x.midi,
      d: x.d,
      is: 'coming',
      held: 0,
    };
  });
}

/** Points of a note, by how near it was, and of each second that one is held */
const EXACT = 100,
  FINE = 60,
  HOLD = 60,
  /** each so many in a row, one more is multiplied */ STEP = 10,
  MOST = 4;
export const times = (streak: number) => Math.min(MOST, 1 + Math.floor(streak / STEP));
export interface Best {
  score: number;
  /** share of the notes */ hit: number;
  streak: number;
  stars: number;
  at: number;
}
/** What is known of a work and a way of playing it: “greensleeves:easy” */
export type Scores = Record<string, Best>;
export const starsOf = (hit: number) => (hit >= 0.95 ? 3 : hit >= 0.8 ? 2 : hit >= 0.5 ? 1 : 0);
export const better = (a: Best | undefined, b: Best): Best =>
  !a
    ? b
    : {
        score: Math.max(a.score, b.score),
        hit: Math.max(a.hit, b.hit),
        streak: Math.max(a.streak, b.streak),
        stars: Math.max(a.stars, b.stars),
        at: b.score > a.score ? b.at : a.at,
      };
export function together(a: Scores = {}, b: Scores = {}): Scores {
  const out = { ...a };
  for (const [k, x] of Object.entries(b)) out[k] = better(out[k], x);
  return out;
}

/** One time through a work */
export class Run {
  score = 0;
  streak = 0;
  longest = 0;
  hits = 0;
  gone = 0;
  /** the note that is being held in each lane */ readonly down = new Map<number, Gem>();
  /** how late the taps come as a rule: loudspeakers and fingers have their own delay */ late = 0;
  private first = 0;
  constructor(
    readonly gems: Gem[],
    readonly near: number,
    /** seconds of the recording in a second */ readonly rate = 1,
  ) {}
  /** A tap at a moment of the recording. -> the note it hits, and whether it was exact; null, if there was none there */
  tap(lane: number, at: number): { gem: Gem; exact: boolean } | null {
    let best: Gem | null = null,
      off = Infinity;
    for (let i = this.first; i < this.gems.length; i++) {
      const g = this.gems[i],
        d = (at - g.at) / this.rate - this.late;
      if (d < -this.near) break;
      if (g.is !== 'coming' || g.lane !== lane || Math.abs(d) > this.near) continue;
      if (Math.abs(d) < Math.abs(off)) [best, off] = [g, d];
    }
    if (!best) return null;
    best.is = 'hit';
    this.late = Math.max(-0.06, Math.min(0.2, this.late + off * 0.12));
    this.hits++;
    this.streak++;
    this.longest = Math.max(this.longest, this.streak);
    const exact = Math.abs(off) < this.near * 0.45;
    this.score += (exact ? EXACT : FINE) * times(this.streak);
    if (best.end > best.at) this.down.set(lane, best);
    return { gem: best, exact };
  }
  /** The finger is lifted */
  lift(lane: number) {
    this.down.delete(lane);
  }
  /** Time goes by. -> the notes that got away since the last time */
  pass(at: number): Gem[] {
    for (const [lane, g] of this.down) {
      const to = Math.min(at, g.end) - g.at;
      if (to > g.held) {
        this.score += ((to - g.held) / this.rate) * HOLD * times(this.streak);
        g.held = to;
      }
      if (at >= g.end) this.down.delete(lane);
    }
    const lost: Gem[] = [];
    while (this.first < this.gems.length) {
      const g = this.gems[this.first];
      if (g.is === 'coming') {
        if ((at - g.at) / this.rate - this.late <= this.near) break;
        g.is = 'missed';
        this.gone++;
        this.streak = 0;
        lost.push(g);
      }
      this.first++;
    }
    return lost;
  }
  get share() {
    return this.gems.length ? this.hits / this.gems.length : 0;
  }
  result(now = Date.now()): Best {
    return {
      score: Math.round(this.score),
      hit: this.share,
      streak: this.longest,
      stars: starsOf(this.share),
      at: now,
    };
  }
}
/** The rain of notes keeps the way as it is, and the score in the wind says so first: “greensleeves:wind-gale” */
const gameOf = (way: string): 'rain' | 'wind' => (way.startsWith('wind-') ? 'wind' : 'rain');
/** Each work with which one has played, and with which game: the last ones first, with the most stars that it has */
export function played(s: Scores = {}) {
  const o = new Map<string, { piece: string; game: 'rain' | 'wind'; stars: number; at: number }>();
  for (const [k, x] of Object.entries(s)) {
    const i = k.lastIndexOf(':');
    if (i < 0) continue; // the machine of rhythms
    const piece = k.slice(0, i),
      game = gameOf(k.slice(i + 1)),
      was = o.get(piece + game);
    o.set(piece + game, {
      piece,
      game,
      stars: Math.max(x.stars, was?.stars ?? 0),
      at: Math.max(x.at, was?.at ?? 0),
    });
  }
  return [...o.values()].sort((a, b) => b.at - a.at);
}
