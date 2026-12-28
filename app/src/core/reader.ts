import type { Outcome } from './ladder';
import { judge, Live, type How } from './rhythm';
import type { Bar } from './types';

/**
 * A whole score that is read with a finger instead of being played: its rhythm, on a drum and in time with the music, or its notes, on a keyboard, and
 * then the score waits. Here is only what is right and what is not; the page and the sound are in screens/Stand.vue. Pure.
 */
export interface Sign {
  /** where it is, in quarters */ q: number;
  /** seconds from the beginning of the pass, and how long it lasts */ at: number;
  long: number;
  /** the key where it is */ pc: number;
}
export interface Read extends Outcome {
  /** the notes that went wrong */ bad: number[];
}
/** What a touch may be away from its note, in seconds: less where they come close together */
export const nearOf = (l: Sign[]) => {
  const gaps = l
      .slice(1)
      .map((x, i) => x.at - l[i].at)
      .sort((a, b) => a - b),
    tight = gaps[Math.floor(gaps.length * 0.2)] ?? 1;
  return Math.max(0.09, Math.min(0.18, tight * 0.5));
};

/** In time: the music does not wait. `keys`: which key it was counts too. */
export class InTime {
  readonly live: Live;
  private got: [at: number, i: number][] = [];
  private wrong = new Set<number>();
  private near: number;
  constructor(
    readonly signs: Sign[],
    private keys: boolean,
    shift = 0,
  ) {
    this.near = nearOf(signs);
    this.live = new Live(
      signs.map((x) => [x.at, x.long]),
      this.near,
      shift,
    );
  }
  down(at: number, pc?: number) {
    const r = this.live.down(at);
    this.got.push([at, r?.i ?? -1]);
    if (!r || !this.keys || pc === this.signs[r.i].pc) return r;
    this.wrong.add(r.i);
    this.live.how[r.i] = 'no';
    this.live.streak = 0;
    return null;
  }
  up(at: number) {
    return this.live.up(at);
  }
  /** Whether some note went by without anybody */
  pass(at: number) {
    return this.live.pass(at).length > 0;
  }
  /** `until`: what comes later was not reached */
  end(until = Infinity): Read & { late: number; how: How[] } {
    const l = this.signs.filter((x) => x.at + this.near < until),
      x = judge(
        l.map((n) => n.at),
        this.got.map((g) => g[0]),
        this.near,
      ),
      each = x.each.map((ok, i) => ok && !this.wrong.has(i)),
      how = this.signs.map((_, i): How => {
        const was = this.live.how[i];
        if (i >= l.length) return '';
        if (each[i]) return was === 'exact' ? was : 'good';
        return x.astray[i] >= 0 && !this.wrong.has(i) ? 'off' : 'no';
      });
    return {
      ok: each.filter(Boolean).length,
      of: l.length,
      extra: x.extra,
      rushed: x.rushed,
      dragged: x.dragged,
      late: x.ok > x.of / 2 ? x.late : 0,
      bad: l.flatMap((n, i) => (each[i] ? [] : [n.q])),
      how,
    };
  }
}

/** Without hurry: the score waits for each note, and it is told how many were read in a minute */
export class Waiting {
  readonly how: How[];
  /** touches for this note that were not it */ tries = 0;
  private began = 0;
  private last = 0;
  private slips = new Set<number>();
  private first: number;
  constructor(
    readonly signs: Sign[],
    /** the note that is asked for */ public i = 0,
    /** and where one stops */ private to = signs.length,
  ) {
    this.how = signs.map(() => '');
    this.first = i;
  }
  get now(): Sign | undefined {
    return this.over ? undefined : this.signs[this.i];
  }
  /** `t`: seconds. Whether it was that one. */
  down(t: number, pc: number): boolean {
    const x = this.now;
    if (!x) return false;
    this.began ||= t;
    if (x.pc !== pc) {
      this.tries++;
      this.slips.add(this.i);
      return false;
    }
    // Whoever goes to open the door has not been reading
    if (this.last && t - this.last > 12) this.began += t - this.last - 12;
    this.last = t;
    this.how[this.i] = this.slips.has(this.i) ? 'no' : 'exact';
    this.i++;
    this.tries = 0;
    return true;
  }
  /** On to another place of the page */
  go(i: number) {
    this.i = Math.max(0, Math.min(this.signs.length - 1, i));
    this.tries = 0;
  }
  end(): Read {
    const read = this.signs.filter((_, i) => this.how[i]),
      bad = this.signs.flatMap((x, i) => (this.how[i] === 'no' ? [x.q] : [])),
      took = this.last - this.began;
    return {
      ok: read.length - bad.length,
      of: read.length,
      bad,
      ...(took > 0 && read.length > 1 && { pace: ((read.length - 1) * 60) / took }),
    };
  }
  /** Everything up to the last note */
  get over() {
    return this.i >= this.to;
  }
  /** It was read from its first note */
  get whole() {
    return this.over && this.first === 0 && this.how.every(Boolean);
  }
}

/** The bars that resisted most: some that are together, to go over them */
export function stretch(bars: Bar[], bad: number[], most = 4): [number, number] | null {
  const n = bars.map((b) => bad.filter((q) => q >= b.q - 1e-6 && q < b.end - 1e-6).length);
  let best: [number, number] | null = null,
    many = 0;
  for (let a = 0; a < n.length; a++)
    for (let z = a; z < Math.min(n.length, a + most); z++) {
      const x = n.slice(a, z + 1).reduce((s, y) => s + y, 0);
      // The same faults in fewer bars is a better passage
      if (n[a] && n[z] && x > many) [best, many] = [[a, z], x];
    }
  return best;
}
