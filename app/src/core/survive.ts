/**
 * The way of the rain of notes that has no end: the work goes round and round, a life is lost when something gets away, and for as long as there are any,
 * it gets harder: the dance does (core/dance.ts), each turn is a little faster than the one before, and when there is no harder dance, a good deal faster. Pure.
 *
 * Its time is that of the player, in seconds since the first note, and not that of the recording: this one begins again in each turn, and goes at another speed.
 */
import { cutsOf, dance, LEVELS, type Work } from './dance';
import type { Gem, Run } from './hero';

export const LIVES = 5;
/** Seconds after a life is lost in which nothing else is: whoever trips has time to get in again */
const GRACE = 1.5,
  /** a level lasts at least this, and it only goes up in the middle of a turn if there is as much left */ STAY = 25,
  /** what each level adds to the speed of the next turn; and each one after the last dance */ FAST = 0.03,
  FASTER = 0.06,
  FASTEST = 1.5;
export interface Turn {
  /** when it begins */ from: number;
  to: number;
  /** seconds of the recording in each second */ rate: number;
}
export class Survival {
  lives = LIVES;
  /** from 1, and without an end */ level = 1;
  readonly turns: Turn[];
  /** the notes of the melody, once: whoever draws the score follows these, and they begin again in each turn */ readonly tune: Gem[];
  /** the phrases of the page that are whole, by the moment of the recording where they begin */ readonly phrases: {
    from: number;
    won: boolean;
  }[];
  /** the recording can go faster */ quick = false;
  private cuts: number[];
  private long: number;
  private next: [turn: number, phrase: number] = [0, 0];
  /** the level of what comes, which is not yet the one that is heard */ private coming = 1;
  private since = 0;
  private gone = 0;
  private safe = -9;
  private steps: { at: number; level: number }[] = [];
  private made: Gem[][] = [];
  private known = new Map<number, Gem>();
  constructor(private w: Work) {
    this.long = w.sec(w.end);
    this.cuts = cutsOf(w).map((q, i) => (i ? w.sec(q) : 0));
    this.phrases = this.cuts.map((from) => ({ from, won: false }));
    this.turns = [{ from: 0, to: this.long / w.rate, rate: w.rate }];
    // The last level has them all, or nearly
    for (let i = LEVELS.length - 1; i >= 0; i--)
      for (const g of this.of(i)) if (!g.beat && !this.known.has(g.at)) this.known.set(g.at, { ...g });
    this.tune = [...this.known.values()].sort((a, b) => a.at - b.at);
  }
  private of(level: number) {
    return (this.made[level] ??= dance(this.w, level));
  }
  /** The most that there may be at once, to get it ready */
  most(): Gem[] {
    return this.of(LEVELS.length - 1).map((g) => (g.beat ? g : { ...g, of: this.known.get(g.at) }));
  }
  /** The turn of a moment, with its number */
  at(now: number): Turn & { n: number } {
    const n = Math.max(
      0,
      this.turns.findLastIndex((x) => x.from <= now),
    );
    return { ...this.turns[n], n };
  }
  /** From a second of the recording, in a turn, to the time of the player; and back */
  time(n: number, sec: number) {
    const x = this.turn(n);
    return x.from + sec / x.rate;
  }
  sec(now: number) {
    const x = this.at(now);
    return Math.min(this.long, (now - x.from) * x.rate);
  }
  turn(n: number): Turn {
    while (this.turns.length <= n) {
      const x = this.turns.at(-1)!,
        rate = this.quick
          ? this.w.rate *
            Math.min(
              FASTEST,
              1 +
                FAST * (Math.min(this.coming, LEVELS.length) - 1) +
                FASTER * Math.max(0, this.coming - LEVELS.length),
            )
          : this.w.rate;
      this.turns.push({ from: x.to, to: x.to + this.long / rate, rate });
    }
    return this.turns[n];
  }
  /** Puts in the run what comes until `ahead` seconds from now, phrase by phrase, and says what has changed */
  look(run: Run, now: number, ahead: number) {
    for (;;) {
      const [n, i] = this.next,
        // The next turn is not known until this one is about to end: its speed hangs from the level
        at = i ? this.time(n, this.cuts[i]) : n ? this.turns[n - 1].to : 0;
      if (at > now + ahead) break;
      if (n || i) this.climb(run, at, !i);
      this.put(run, n, i);
      this.next = i + 1 < this.cuts.length ? [n, i + 1] : [n + 1, 0];
    }
    while (this.steps.length && this.steps[0].at <= now) {
      this.level = this.steps.shift()!.level;
      run.say({ is: 'level', level: this.level });
    }
  }
  /** It goes up, if this one has lasted enough: two at once if nothing has got away */
  private climb(run: Run, at: number, turns: boolean) {
    const lasted = at - this.since,
      top = LEVELS.length;
    if (turns ? lasted < STAY : lasted < STAY * 1.6 || this.turns.at(-1)!.to - at < STAY) return;
    // Past the last one only the speed is left, and that changes with the turn
    if (!turns && this.coming >= top) return;
    const clean = run.gone === this.gone && run.hits > 0;
    this.coming = clean && this.coming + 2 <= top ? this.coming + 2 : this.coming + 1;
    this.since = at;
    this.gone = run.gone;
    this.steps.push({ at, level: this.coming });
  }
  private put(run: Run, n: number, i: number) {
    const x = this.turn(n),
      a = this.cuts[i],
      b = this.cuts[i + 1] ?? Infinity,
      time = (s: number) => x.from + s / x.rate;
    run.extend(
      time(a),
      this.of(Math.min(LEVELS.length, this.coming) - 1)
        .filter((g) => g.at >= a - 1e-3 && g.at < b - 1e-3)
        .map((g) => ({
          ...g,
          at: time(g.at),
          end: time(g.end),
          of: g.beat ? undefined : this.known.get(g.at),
        })),
    );
  }
  /** Something got away. -> it has cost a life */
  fail(now: number): boolean {
    if (now < this.safe || !this.lives) return false;
    this.safe = now + GRACE;
    this.lives--;
    return true;
  }
  /** A whole phrase gives one back. -> there was one to give back */
  whole(from: number): boolean {
    const x = this.at(from + 0.01),
      p = this.phrases.find((y) => Math.abs(x.from + y.from / x.rate - from) < 0.02);
    if (p) p.won = true;
    if (this.lives >= LIVES) return false;
    this.lives++;
    return true;
  }
  /** The page is clean again, for another turn */
  clean() {
    for (const g of this.tune) g.is = 'coming';
    for (const p of this.phrases) p.won = false;
  }
}
/** The stars of having got to a level */
export const starsAt = (level: number) => (level >= 7 ? 3 : level >= 5 ? 2 : level >= 3 ? 1 : 0);
