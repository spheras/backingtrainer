/**
 * The look back: once a month, the same three things are recorded, and heard beside those of before. Here is when it is time, what is kept, and the
 * few facts that a microphone can say of a take. No clock, no storage and no sound. See docs/design/growth.md.
 */
export type What = 'note' | 'scale' | 'bars';
export interface Thing {
  what: What;
  /** the note, as it sounds */ note?: number;
  /** the exercise, or the work */ piece?: string;
}
export interface Take extends Thing {
  audio: ArrayBuffer;
  type: string;
  /** what it sounded, without the silence before and after */ seconds: number;
  /** cents that a long note went up and down */ sway?: number;
}
export type Best = 'now' | 'then' | 'alike';
export interface Look {
  day: number;
  takes: Take[];
  /** which one the player liked more, of this one and the one before */ best?: Best;
  /** what has changed, in their words */ words?: string;
}
export const L = {
  /** days between one and the next */ every: 28,
  /** days of playing before the first */ days: 3,
  /** the first of all is kept for ever, and the last ones up to these */ keep: 12,
  /** how long a take may last, in seconds */ most: { note: 25, scale: 60, bars: 90 } as Record<What, number>,
  /** and the silence that ends it, in ms */ rest: { note: 1500, scale: 3000, bars: 4000 } as Record<
    What,
    number
  >,
  /** a note held at least this long has something to be said of */ held: 2,
  /** cents under which it did not move */ still: 9,
};
export const due = (last: number | undefined, today: number, played: number) =>
  last === undefined ? played >= L.days : today - last >= L.every;
export const kept = (l: Look[], now: Look): Look[] => {
  const all = [...l.filter((x) => x.day !== now.day), now];
  return all.length > L.keep ? [all[0], ...all.slice(1 - L.keep)] : all;
};

/** Listens to a take while it is recorded: when it began to sound and when it is over, and how a long note was held */
export class Hears {
  /** ms from the first sound to the last one */ sounded = 0;
  private at = 0;
  private from = -1;
  private quiet = 0;
  /** the note that sounds: its height, in cents, and for how long; and how long there has been something else */ private run: number[] =
    [];
  private long = 0;
  private odd = 0;
  /** the longest note there has been */ private best: { ms: number; cents: number[] } = { ms: 0, cents: [] };
  constructor(readonly what: What) {}
  /** `midi`: null, nothing clear sounds. -> whether it is over */
  hear(midi: number | null, cents: number, dt: number): boolean {
    this.at += dt;
    if (midi === null) this.quiet += dt;
    else {
      if (this.from < 0) this.from = this.at - dt;
      this.quiet = 0;
      this.sounded = this.at - this.from;
    }
    const x = midi === null ? null : midi * 100 + cents,
      last = this.run.at(-1);
    // One that is out of tune is not two notes, and an instant without a clear height does not cut it
    if (x !== null && (last === undefined || Math.abs(x - last) < 70)) {
      this.run.push(x);
      this.long += dt + this.odd;
      this.odd = 0;
      if (this.long > this.best.ms) this.best = { ms: this.long, cents: this.run };
    } else if (last !== undefined && (this.odd += dt) > 200) {
      this.run = x === null ? [] : [x];
      this.long = this.odd = 0;
    }
    return (
      this.lost || this.at > L.most[this.what] * 1000 || (this.from >= 0 && this.quiet > L.rest[this.what])
    );
  }
  /** nobody has played anything for a long while */
  get lost() {
    return this.from < 0 && this.at > 15_000;
  }
  get facts(): { seconds: number; sway?: number } {
    const { ms, cents } = this.best,
      long = this.what === 'note';
    // Neither the beginning nor the end of a note is ever still
    const mid = cents.slice(Math.round(cents.length * 0.12), Math.round(cents.length * 0.92)),
      mean = mid.reduce((a, b) => a + b, 0) / (mid.length || 1),
      sway = Math.sqrt(mid.reduce((a, b) => a + (b - mean) ** 2, 0) / (mid.length || 1));
    return {
      seconds: Math.round((long ? ms : this.sounded) / 100) / 10,
      ...(long && ms >= L.held * 1000 && { sway: Math.round(sway) }),
    };
  }
}

/** Some bars of the first part of a score, as a score of its own: from the first bar that sounds on. Those before it say which key and which beat. */
export function excerpt(xml: string, bars: number): string {
  const a = xml.indexOf('<part '),
    b = xml.indexOf('</part>', a);
  if (a < 0 || b < 0) return xml;
  const all = xml.slice(a, b).split(/(?=<measure\s)/),
    head = all.shift()!,
    from = Math.max(
      0,
      all.findIndex((m) => m.includes('<pitch')),
    ),
    // A bar that is only an upbeat is one more
    upbeat = /^<measure[^>]*implicit="yes"/.test(all[from] ?? ''),
    some = all
      .slice(from, from + bars + +upbeat)
      .map((m) => m.replace(/<print\b(?:[^>]*\/>|[^]*?<\/print>)/g, ''));
  if (from && some.length) {
    const had = ['divisions', 'key', 'time', 'clef']
      .map((tag) => {
        const re = new RegExp(`<${tag}\\b[^>]*>[^]*?</${tag}>`, 'g');
        // What the bar itself says comes after, and counts
        return some[0].match(re) ? '' : (all.slice(0, from).join('').match(re)?.at(-1) ?? '');
      })
      .join('');
    if (had) some[0] = some[0].replace(/<measure\b[^>]*>/, (m) => `${m}<attributes>${had}</attributes>`);
  }
  const first = /<score-part\b[^]*?<\/score-part>/.exec(xml)?.[0] ?? '';
  return (
    xml.slice(0, a).replace(/<part-list>[^]*<\/part-list>/, `<part-list>${first}</part-list>`) +
    head +
    some.join('') +
    '</part></score-partwise>'
  );
}
