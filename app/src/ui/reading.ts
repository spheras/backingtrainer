import { reactive, ref } from 'vue';
import type { PassPlan } from '../audio/engine';
import { t, tone } from '../core/i18n';
import type { Ladder } from '../core/ladder';
import { cleanly, right } from '../core/ladder';
import { rungIn, climbed, climbOf, rungOf } from '../core/training';
import { route } from '../core/nav';
import { settings } from '../core/state';
import type { Grade } from '../core/exam';
import { partIn } from '../core/exam/course';
import { handIn, SPEED } from '../core/theory';
import { InTime, Waiting, type Read, type Sign } from '../core/reader';
import type { Lead } from '../core/trail';
import type { How } from '../core/rhythm';
import type Drum from './Drum.vue';
import type OctaveKeys from './OctaveKeys.vue';
import { tones } from './tones';

/** How late the touches come on this device: what has been learnt of it goes on to the next score */
let usual = 0;
interface Desk {
  /** the piece */ id: string;
  /** the notes of the player */ tune: () => Lead[];
  /** what the instrument of the reader is written above its sound */ up: () => number;
  /** seconds after the first note of the pass that is heard, at a moment of the page */ when: (
    stamp: number,
  ) => number | null;
  /** the name of the note that is written there, “F♯”, and whether it is the signature that says so */ named: (
    q: number,
  ) => {
    name: string;
    signed: boolean;
  } | null;
  /** draws on the page how each note went */ stain: (how: Map<number, How>) => void;
}
/**
 * The stand, when a score is read with a finger instead of being played: its rhythm on a drum, in time with the music, or its notes on a keyboard,
 * and then the score waits for each one. What is right is decided by core/reader.ts; here is what the page knows of it.
 */
export function reading(hand: Ladder | null, desk: Desk) {
  const rung = rungIn((route.train ?? '').replace(/\.leap$/, '')),
    /** a part of the exam of a course */ trial = partIn((route.train ?? '').replace(/^exam\./, 'course.')),
    r = reactive({
      /** the rung that is being climbed, if one came from there, and whether this is the test to go up at once */ rung,
      leap: !!route.train?.endsWith('.leap'),
      /** it is an exam: how this part went, and whether with it the course is over */ trial: trial?.part
        ? { grade: trial.grade, passed: false, slow: false, over: false }
        : null,
      /** the notes too, in time with the music */ strict: hand === 'reading' && trial?.grade === 5,
      /** without anybody who plays, the metronome is what one leans on */ tick: true,
      result: null as Read | null,
      /** only a passage, the one that resisted */ part: false,
      counted: false,
      up: false,
      /** how much has been read, from 0 to 1 */ read: 0,
      /** the key that it is, when it has to be told */ lit: undefined as number | undefined,
      clue: '',
    }),
    drum = ref<InstanceType<typeof Drum>>(),
    board = ref<InstanceType<typeof OctaveKeys>>(),
    sounds = hand === 'reading' ? tones() : null;
  let beats: InTime | null = null,
    spelt: Waiting | null = null,
    how = new Map<number, How>(),
    /** the laps of a passage that came out, one after another, and the last one */ well = 0,
    lap: Read | null = null,
    /** how fast it goes, against what is written */ speed = 1,
    /** notes one after another that came out at the first touch */ row = 0;
  const key = (midi: number) => (((midi + desk.up()) % 12) + 12) % 12,
    paint = (signs: Sign[], l: How[]) => {
      how = new Map(signs.flatMap((x, i) => (l[i] ? [[x.q, l[i]] as const] : [])));
      desk.stain(how);
      r.read = how.size / Math.max(1, signs.length);
    },
    /** what the note that is written there is called */ called = (q: number) =>
      tone(desk.named(q)?.name ?? '');
  function clear() {
    r.result = null;
    r.clue = '';
    r.lit = undefined;
    row = 0;
    paint([], []);
  }
  return {
    r,
    drum,
    board,
    /** the music goes on, whatever happens */ timed: () => hand === 'rhythm' || r.strict,
    clear,
    repaint: () => desk.stain(how),
    /** The notes of a time through the piece, or through a passage, begin to be waited for */
    begin(p: PassPlan, pace: number) {
      const signs = desk
        .tune()
        .filter((n) => n.t0 >= p.from - 0.02 && n.t0 < p.to - 0.02)
        .map((n) => ({
          q: n.q,
          at: (n.t0 - p.from) / pace,
          long: (n.t1 - n.t0) / pace,
          pc: key(n.midi),
        }));
      spelt = null;
      speed = pace;
      beats = new InTime(signs, hand === 'reading', usual);
      paint([], []);
    },
    /** The notes, one by one: the score waits. From which one */
    spell(i: number, to: number) {
      beats = null;
      spelt = new Waiting(
        desk.tune().map((n) => ({ q: n.q, at: n.t0, long: n.t1 - n.t0, pc: key(n.midi) })),
        i,
        to,
      );
      paint([], []);
    },
    go: (i: number) => spelt?.go(i),
    /** With each picture */
    pass(stamp: number) {
      const at = beats && desk.when(stamp);
      if (at === null || !beats!.pass(at)) return;
      drum.value?.missed();
      board.value?.missed();
      paint(beats!.signs, beats!.live.how);
    },
    /** On the drum */
    down(stamp: number) {
      const at = desk.when(stamp);
      // What comes long before the first note is only a foot that is counting
      if (!beats || at === null || at < -0.3) return;
      const x = beats.down(at);
      drum.value?.hit(x, beats.live.streak);
      paint(beats.signs, beats.live.how);
    },
    lift(stamp: number) {
      const at = desk.when(stamp);
      if (settings.lengths) drum.value?.freed((at !== null && beats?.up(at)) || null);
    },
    /** On the keyboard. The note that was read, if it was that one: only when the score waits */
    key(pc: number, stamp: number): number | null {
      if (beats) {
        const at = desk.when(stamp);
        if (at === null || at < -0.3) return null;
        const x = beats.down(at, pc);
        if (x) board.value?.right(pc, called(beats.signs[x.i].q), beats.live.streak, x.far);
        else board.value?.wrong(pc);
        paint(beats.signs, beats.live.how);
        return null;
      }
      const x = spelt?.now;
      if (!spelt || !x) return null;
      const n = spelt.i,
        want = desk.tune()[n].midi,
        /** in the octave that is written */ off = ((pc - x.pc + 18) % 12) - 6;
      sounds?.touch(want + off);
      if (spelt.down(stamp / 1000, pc)) {
        r.lit = undefined;
        r.clue = '';
        row = spelt.how[n] === 'exact' ? row + 1 : 0;
        board.value?.right(pc, called(x.q), row);
        // One that was put right is green too; which ones resisted is told at the end
        paint(
          spelt.signs,
          spelt.how.map((h) => (h === 'no' ? 'good' : h)),
        );
        return n;
      }
      board.value?.wrong(pc);
      row = 0;
      const w = desk.named(x.q),
        name = called(x.q);
      // First, where to look; and then, which one it is
      if (spelt.tries > 1) {
        r.lit = x.pc;
        r.clue = t('It is {0}.', name);
      } else
        r.clue =
          w && w.name.length > 1 && Math.abs(off) === 1
            ? w.signed
              ? t('Look at the signature: here it is {0}.', name)
              : t('Look at the signs of the bar: here it is {0}.', name)
            : t('Not that one. Look at its line or its space.');
      return null;
    },
    /** What is asked for, and when it begins on the clock of the page: for the automatic checks */
    want() {
      const now = performance.now(),
        at = desk.when(now);
      return beats && at !== null
        ? { from: now - at * 1000, want: beats.signs.map((x) => [x.at, x.long]) }
        : null;
    },
    /** All its notes have been read */ read: () => !!spelt?.over,
    /** A passage was gone through once more. Whether it is enough: twice well, one after another */
    lap(): boolean {
      if (!beats) return false;
      lap = beats.end();
      usual = (lap as ReturnType<InTime['end']>).late || usual;
      well = right(lap, 0.85) ? well + 1 : 0;
      return r.part && well > 1;
    },
    /** `last`: it was read up to its last note */
    async end(last: boolean, stamp = performance.now()) {
      let x: Read | null = null,
        all = false;
      if (beats) {
        const at = desk.when(stamp) ?? 0,
          y = beats.end(last ? Infinity : at);
        all = last && beats.signs.length === desk.tune().length;
        // A passage that was left in the middle of a lap: the one before is what counts
        if (r.part && lap && y.of < beats.signs.length * 0.7) x = lap;
        else {
          x = y;
          usual = y.late || usual;
          paint(beats.signs, y.how);
        }
      } else if (spelt) {
        x = spelt.end();
        paint(spelt.signs, spelt.how);
        all = spelt.whole;
      }
      beats = spelt = lap = null;
      well = 0;
      r.lit = undefined;
      r.clue = '';
      if (!x || x.of < 3) return;
      if (r.trial && trial?.part) {
        r.trial.slow = hand === 'rhythm' && speed < SPEED[trial.grade as Grade] - 0.01;
        r.trial.passed =
          all && !r.trial.slow && cleanly(hand!, x) && (hand === 'rhythm' || trial.grade < 5 || r.strict);
        r.trial.over = await handIn(trial.grade, trial.part, x.ok, x.of, r.trial.passed);
        r.result = x;
        return;
      }
      const at = hand && climbOf(hand).at,
        is = (hand && rungOf(desk.id, hand)) ?? 0;
      // A good stretch of a long work is a page too
      r.counted = !!hand && !r.part && (all || x.of >= 32) && is >= at!;
      r.up = r.counted && (await climbed(hand!, x, r.leap));
      r.result = x;
    },
  };
}
