/**
 * The game of tapping the melody of a work as it comes (screens/Hero.vue): which notes there are, in which lane, and what each tap is worth. Pure.
 * See docs/design/games.md.
 */
export interface Way {
  id: 'beat' | 'easy' | 'normal' | 'hard' | 'survival' | 'play';
  name: string;
  says: string;
  /** one is the whole screen: only the rhythm counts */ lanes: 1 | 3 | 4 | 5;
  /** seconds between two notes, at least: the ones between are left to the band */ gap: number;
  /** how far from its moment a note may be tapped, in seconds */ near: number;
  /** there are beats between the notes, and everything is shared between two hands, and it goes on while there are lives left (core/survive.ts) */ endless?: true;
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
  {
    id: 'survival',
    name: 'Survival',
    says: 'The tune goes round and round, harder and harder, with beats for both hands between the notes. What gets away takes a life, and a whole phrase gives one back. How far will you get?',
    lanes: 4,
    gap: 0.12,
    near: 0.12,
    endless: true,
  },
];
/** Nothing is tapped: each note is played, and the microphone listens (`audio/catch.ts`) */
export const PLAY: Way = {
  id: 'play',
  name: 'With your instrument',
  says: 'You play each note on it, along with the band, and the microphone listens',
  lanes: 5,
  gap: 0.1,
  near: 0.22,
};
export interface Gem {
  /** seconds of the recording */ at: number;
  /** until when it is held; the same as `at` if it is not */ end: number;
  lane: number;
  midi: number;
  /** what is written, in quarters */ d: number;
  is: 'coming' | 'hit' | 'missed';
  /** how far it was held, in seconds of the recording */ held: number;
  /** it is no note of the melody: only something to tap in time */ beat?: true;
  /** the note of the page that it is, where the page is played more than once */ of?: Gem;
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
/** The notes that are left when no two may be nearer than `gap` seconds. `sec`: from quarters to seconds; `rate`: how fast it is going to go. */
export function thin(
  solo: readonly (readonly [q: number, d: number, midi: number, v?: number])[],
  sec: (q: number) => number,
  gap: number,
  rate = 1,
) {
  const l: { q: number; d: number; midi: number; at: number }[] = [],
    strong = (q: number) =>
      Math.abs(q - Math.round(q)) < 1e-3 ? 2 : Math.abs(q * 2 - Math.round(q * 2)) < 1e-3 ? 1 : 0;
  for (const [q, d, midi] of solo) {
    const x = { q, d, midi, at: sec(q) },
      last = l.at(-1);
    if (last && (x.at - last.at) / rate < gap - 1e-6) {
      // The one on the beat is the one that is kept
      if (strong(q) > strong(last.q) && (x.at - (l.at(-2)?.at ?? -9)) / rate >= gap) l[l.length - 1] = x;
      continue;
    }
    l.push(x);
  }
  return l;
}
/** The notes of a work for one of the ways of playing */
export function chart(
  solo: readonly (readonly [q: number, d: number, midi: number, v?: number])[],
  sec: (q: number) => number,
  way: Pick<Way, 'lanes' | 'gap'>,
  rate = 1,
): Gem[] {
  const l = thin(solo, sec, way.gap, rate);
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
  /** a long note that is held to its end, and a phrase without a gap */ WHOLE = 50,
  PHRASED = 500,
  /** each so many in a row, one more is multiplied */ STEP = 10,
  MOST = 4;
export const TOP = MOST;
/** How much there is of the next multiplication, from 0 to 1 */
export const towards = (streak: number) => (times(streak) === MOST ? 1 : (streak % STEP) / STEP);
export const times = (streak: number) => Math.min(MOST, 1 + Math.floor(streak / STEP));
export interface Best {
  score: number;
  /** share of the notes */ hit: number;
  streak: number;
  stars: number;
  at: number;
  /** up to where it got, in the way that goes up */ level?: number;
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
        ...((a.level || b.level) && { level: Math.max(a.level ?? 0, b.level ?? 0) }),
      };
export function together(a: Scores = {}, b: Scores = {}): Scores {
  const out = { ...a };
  for (const [k, x] of Object.entries(b)) out[k] = better(out[k], x);
  return out;
}

/** How a tap was: the ones that are only just in time say to which side they went, which is what helps to get the next one */
export type How = 'perfect' | 'good' | 'early' | 'late';
/** What deserves to be told, besides each tap */
export type News =
  | { is: 'whole'; gem: Gem; points: number }
  | { is: 'times'; times: number; row: number }
  | { is: 'phrase'; n: number; points: number }
  | { is: 'level'; level: number };
interface Phrase {
  from: number;
  all: number;
  hit: number;
  won: boolean;
}
/** One time through a work */
export class Run {
  score = 0;
  streak = 0;
  longest = 0;
  hits = 0;
  gone = 0;
  /** the note that is being held in each lane */ readonly down = new Map<number, Gem>();
  /** how late the taps come as a rule: loudspeakers and fingers have their own delay. Whoever has said what the speaker takes is believed, and it stays at 0 */ late = 0;
  /** where the points come from: `row` is what the multiplications add */ readonly won = {
    notes: 0,
    row: 0,
    held: 0,
    phrases: 0,
  };
  /** long notes that were held to their end */ ends = 0;
  readonly said: Record<How, number> = { perfect: 0, good: 0, early: 0, late: 0 };
  readonly phrases: Phrase[];
  private news: News[] = [];
  private first = 0;
  constructor(
    readonly gems: Gem[],
    readonly near: number,
    /** seconds of the recording in a second */ readonly rate = 1,
    /** when each phrase begins, in seconds of the recording */ cuts: number[] = [],
    /** seconds that the news of a note may take to come: a microphone needs to hear some of it */ public wait = 0,
    /** it gets used to the delay of the taps */ private learns = true,
    /** the notes of the melody that may come, also those that are not in it yet */ readonly tune = gems,
  ) {
    this.phrases = cuts.map((from) => ({ from, all: 0, hit: 0, won: false }));
    for (const g of gems) {
      const p = this.phraseOf(g);
      if (p) p.all++;
    }
  }
  private phraseOf(g: Gem) {
    return this.phrases.findLast((p) => p.from <= g.at + 0.02);
  }
  private win(what: 'notes' | 'held' | 'phrases', points: number, many = 1) {
    this.score += points * many;
    this.won[what] += points;
    this.won.row += points * (many - 1);
  }
  /** A phrase more, from a moment that is still to come: a work that goes round has no end. What went by long ago is forgotten. */
  extend(from: number, next: Gem[]) {
    const old = this.gems.findIndex((g, i) => i >= this.first || g.end > from - 12);
    if (old > 0) {
      this.gems.splice(0, old);
      this.first -= old;
    }
    // What is still held when it begins would be in the way
    for (const g of this.gems) if (g.end > g.at && g.end > from - 0.15) g.end = Math.max(g.at, from - 0.15);
    this.gems.push(...next);
    this.phrases.push({ from, all: next.length, hit: 0, won: false });
    this.endless = true;
  }
  private endless = false;
  say(n: News) {
    this.news.push(n);
  }
  /** What has happened since the last time that it was asked */
  told(): News[] {
    return this.news.splice(0);
  }
  /** A tap at a moment of the recording. -> the note it hits, and how; null, if there was none there */
  tap(lane: number, at: number): { gem: Gem; exact: boolean; how: How; points: number } | null {
    let best: Gem | null = null,
      off = Infinity;
    for (let i = this.first; i < this.gems.length; i++) {
      const g = this.gems[i],
        d = (at - g.at) / this.rate - this.late;
      if (d < -this.near) break;
      if (g.is !== 'coming' || g.lane !== lane || Math.abs(d) > this.near) continue;
      if (Math.abs(d) < Math.abs(off)) [best, off] = [g, d];
    }
    return best && this.hit(best, off);
  }
  /** This very note has sounded, at a moment of the recording */
  strike(g: Gem, at: number) {
    return g.is === 'coming' ? this.hit(g, (at - g.at) / this.rate - this.late) : null;
  }
  /** The clock was wrong, and what got away may have sounded: it is as if it were still to come */
  back() {
    for (const g of this.gems)
      if (g.is === 'missed') {
        g.is = 'coming';
        this.gone--;
      }
    this.first = 0;
  }
  private hit(best: Gem, off: number) {
    best.is = 'hit';
    if (best.of) best.of.is = 'hit';
    if (this.learns) this.late = Math.max(-0.06, Math.min(0.2, this.late + off * 0.12));
    this.hits++;
    this.streak++;
    this.longest = Math.max(this.longest, this.streak);
    const exact = Math.abs(off) < this.near * 0.45;
    const how: How = exact
        ? 'perfect'
        : Math.abs(off) < this.near * 0.75
          ? 'good'
          : off < 0
            ? 'early'
            : 'late',
      many = times(this.streak),
      points = (exact ? EXACT : FINE) * many;
    this.said[how]++;
    this.win('notes', exact ? EXACT : FINE, many);
    if (many > times(this.streak - 1)) this.news.push({ is: 'times', times: many, row: this.streak });
    const p = this.phraseOf(best);
    if (p && ++p.hit === p.all && p.all > 2) {
      p.won = true;
      this.win('phrases', PHRASED);
      this.news.push({ is: 'phrase', n: this.phrases.indexOf(p), points: PHRASED });
    }
    if (best.end > best.at) this.down.set(best.lane, best);
    return { gem: best, exact, how, points };
  }
  /** The finger is lifted */
  lift(lane: number) {
    const g = this.down.get(lane);
    if (!g) return;
    this.down.delete(lane);
    // Nobody lets go at the very end
    if (g.held > (g.end - g.at) * 0.9) this.whole(g);
  }
  private whole(gem: Gem) {
    const points = WHOLE * times(this.streak);
    this.win('held', WHOLE, times(this.streak));
    this.ends++;
    this.news.push({ is: 'whole', gem, points });
  }
  /** Time goes by. -> the notes that got away since the last time */
  pass(at: number): Gem[] {
    for (const [lane, g] of this.down) {
      const to = Math.min(at, g.end) - g.at;
      if (to > g.held) {
        this.win('held', ((to - g.held) / this.rate) * HOLD, times(this.streak));
        g.held = to;
      }
      if (at >= g.end) {
        this.down.delete(lane);
        this.whole(g);
      }
    }
    const lost: Gem[] = [];
    while (this.first < this.gems.length) {
      const g = this.gems[this.first];
      if (g.is === 'coming') {
        if ((at - g.at) / this.rate - this.late <= this.near + this.wait) break;
        g.is = 'missed';
        if (g.of) g.of.is = 'missed';
        this.gone++;
        this.streak = 0;
        lost.push(g);
      }
      this.first++;
    }
    return lost;
  }
  get share() {
    const all = this.endless ? this.hits + this.gone : this.gems.length;
    return all ? this.hits / all : 0;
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
