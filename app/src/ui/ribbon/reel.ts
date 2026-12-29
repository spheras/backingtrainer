import { onBeforeUnmount, onMounted, ref, shallowRef, triggerRef } from 'vue';
import { heldWell, LONG } from '../../core/rhythm';
import type { Bar, Ribbon } from '../../core/ribbon';
import { settings } from '../../core/state';
import { pulse, type Tick } from '../pulse';

export type Is = 'ready' | 'count' | 'on' | 'paused' | 'over';
/** What the drum has to say of a stroke (ui/Drum.vue) */
export interface Says {
  hit: (r: ReturnType<Ribbon['down']>, streak: number) => void;
  missed: () => void;
  freed: (x: { well: boolean; short: boolean } | null) => void;
}
/**
 * A ribbon of rhythm that goes by (core/ribbon.ts), with its metronome, its count and its rests. It is drawn by Reel.vue; the machine of rhythms and the
 * lessons say what is played on it, and what comes of it.
 */
export function reel(make: () => Ribbon, told: { over?: (bars: Bar[]) => void; dead?: () => void } = {}) {
  const is = ref<Is>('ready'),
    game = shallowRef(make()),
    /** the bar that goes by */ cur = ref(0),
    /** the beat that is counted */ n = ref(0),
    clock = pulse();
  let drum: Says | undefined,
    frame = 0,
    held: { bar: Bar; at: number; long: number } | null = null,
    roll: (at: number) => void = () => {};
  const beatsIn = (b: Bar) => Math.round((b.of.meter[0] * 4) / b.of.meter[1] / b.of.beat);
  function halt() {
    clock.halt();
    cancelAnimationFrame(frame);
  }
  /** Another one, before beginning: it is the one that will be played */
  function renew() {
    game.value = make();
    cur.value = 0;
  }
  async function begin(from = 0) {
    halt();
    if (from) game.value.restart(from);
    else if (is.value !== 'ready') renew();
    const g = game.value,
      first = g.bar(from),
      beats = beatsIn(first),
      /** a bar of ticks, and two if they are short */ count = beats < 3 ? beats * 2 : beats;
    cur.value = from;
    n.value = 0;
    held = null;
    is.value = 'count';
    let to = from,
      beat = -count;
    const ok = await clock.start((): Tick => {
      const b = g.bar(to),
        l = beatsIn(b),
        tick: Tick = { at: b.from + beat * b.beat, how: beat % l === 0 ? 'first' : 'beat' };
      if (++beat === l) {
        to++;
        beat = 0;
      }
      return tick;
    });
    if (!ok) return;
    /* for the automatic checks */ (window as unknown as { __ribbon: object }).__ribbon = {
      game: g,
      now: () => clock.now(),
    };
    const follow = () => {
      frame = requestAnimationFrame(follow);
      clock.tune();
      const at = clock.now();
      if (is.value === 'count') {
        const k = Math.floor((at - first.from) / first.beat + count + 1e-3);
        n.value = Math.max(0, (k % beats) + 1);
        if (at > first.from - 0.3) is.value = 'on';
      }
      const now = Math.max(from, g.now(Math.max(0, at)));
      if (now !== cur.value) cur.value = now;
      roll(at);
      const { missed, over } = g.pass(at);
      if (missed) drum?.missed();
      if (missed || over.length) triggerRef(game);
      if (over.length) told.over?.(over);
      if (g.lives <= 0) {
        halt();
        is.value = 'over';
        told.dead?.();
      }
    };
    frame = requestAnimationFrame(follow);
  }
  function pause() {
    if (is.value !== 'on' && is.value !== 'count') return;
    halt();
    is.value = 'paused';
  }
  function press(stamp: number) {
    if (is.value === 'ready') return void begin();
    if (is.value !== 'on') return;
    const at = clock.now(stamp),
      r = game.value.down(at);
    held = r && { bar: r.bar, at, long: r.long };
    drum?.hit(r, game.value.streak);
    triggerRef(game);
  }
  /** Only for whoever wants the length to count */
  function lift(stamp: number) {
    const h = held;
    held = null;
    if (!h || !settings.lengths || h.long < LONG) return;
    const stayed = clock.now(stamp) - h.at,
      well = heldWell(h.long, stayed);
    if (!well && !h.bar.won) h.bar.extra++;
    drum?.freed({ well, short: stayed < h.long });
  }
  const hidden = () => document.hidden && pause();
  onMounted(() => document.addEventListener('visibilitychange', hidden));
  onBeforeUnmount(() => {
    halt();
    document.removeEventListener('visibilitychange', hidden);
  });
  return {
    is,
    game,
    cur,
    n,
    begin,
    renew,
    pause,
    press,
    lift,
    /** what each stroke is told to */ drums: (d?: Says) => void (drum = d),
    /** who moves the paper */ rolls: (f: typeof roll) => void (roll = f),
  };
}
export type Reel = ReturnType<typeof reel>;
