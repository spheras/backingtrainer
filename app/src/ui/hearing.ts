import { computed, onBeforeUnmount, ref } from 'vue';
import { engine } from '../audio/engine';
import { hark } from '../audio/hark';
import { out } from '../audio/out';
import { toHz, toNote } from '../audio/pitch';
import { voice, type Sung } from '../audio/voice';
import { useBusy } from '../core/awake';
import { settings } from '../core/state';
import { instrument } from '../core/teachers';
import { tones } from './tones';

/** How long a note has to hold for it to count, in ms, and how long after it another may be heard */
const HOLD = 450,
  GAP = 700,
  /** and what is left in the room of what was played for them */ ECHOES = 450;

/** For the pages about the instrument: they play a note, and listen whether it comes back. The microphone is closed on leaving. */
export function hearing() {
  const on = ref(false),
    error = ref(''),
    /** the note that sounds now */ note = ref<number | null>(null),
    /** the one that is waited for */ want = ref<number | null>(null),
    /** how much of it has been held, 0 to 1 */ held = ref(0);
  const keys = tones();
  let unhear: (() => void) | null = null,
    gone = false,
    deaf = 0,
    last = 0,
    lost = 0,
    then: (() => void) | null = null,
    each: ((midi: number | null, at: number, dt: number, cents: number, db: number) => void) | null = null,
    src: AudioBufferSourceNode | null = null;
  useBusy(() => on.value);
  function heard(hz: number | null, db: number) {
    const now = performance.now(),
      dt = Math.min(60, now - last);
    last = now;
    if (now < deaf) return;
    const x = hz ? toNote(hz, settings.a4) : null,
      m = x?.midi ?? null;
    each?.(m, now, dt, x?.cents ?? 0, db);
    if (m === null) {
      if ((lost += dt) > 160) {
        note.value = null;
        held.value = 0;
      }
      return;
    }
    lost = 0;
    note.value = m;
    if (m !== want.value) return void (held.value = 0);
    held.value = Math.min(1, held.value + dt / HOLD);
    if (held.value < 1) return;
    const f = then;
    want.value = then = null;
    deaf = now + GAP;
    f?.();
  }
  async function start() {
    if (on.value) return;
    error.value = '';
    try {
      unhear = await hark(heard, toHz(instrument.value.low - 3));
      on.value = true;
      if (gone || document.hidden) stop();
    } catch (x) {
      error.value = (x as Error).message;
    }
  }
  function stop() {
    unhear?.();
    unhear = null;
    on.value = false;
    note.value = null;
    held.value = 0;
  }
  /** Waits for a note. The one before is forgotten. */
  function wait(midi: number | null, f: () => void = () => {}) {
    want.value = midi;
    then = f;
    held.value = 0;
  }
  /** Tells every moment of what is heard, besides the note that is waited for */
  const follow = (f: typeof each) => void (each = f);
  /** Plays a tune, with its times in seconds, as the guide of the stand would, and does not take it for the student. -> when it began and when
   *  it ends, in the time of the page; null, if there is nobody there any more */
  async function sing(notes: Sung[]): Promise<[from: number, to: number] | null> {
    const c = engine().ctx,
      end = Math.max(...notes.map(([q, d]) => q + d));
    deaf = Infinity;
    held.value = 0;
    try {
      await engine().unlock();
      const x = await voice(notes, (q) => q, c, end + 1);
      if (gone) return null;
      src?.stop();
      const b = c.createBuffer(1, x.length, c.sampleRate);
      b.copyToChannel(x, 0);
      src = c.createBufferSource();
      src.buffer = b;
      // As far from concert pitch as the A one tunes to
      src.playbackRate.value = settings.a4 / 440;
      src.connect(out(c));
      src.start();
      const from = performance.now() + 1000 * (c.outputLatency || c.baseLatency || 0);
      deaf = from + end * 1000 + ECHOES;
      return [from, from + end * 1000];
    } catch (e) {
      deaf = 0;
      throw e;
    }
  }
  /** One note at once, for a finger that asks. It is not the student either. */
  const sound = (midi: number) => {
    deaf = Math.max(deaf, performance.now() + 1600 + ECHOES);
    held.value = 0;
    keys.hold(midi, 1.6);
  };
  const hide = () => {
    if (document.hidden) stop();
  };
  document.addEventListener('visibilitychange', hide);
  onBeforeUnmount(() => {
    gone = true;
    stop();
    src?.stop();
    document.removeEventListener('visibilitychange', hide);
  });
  return {
    on,
    error,
    note,
    want,
    held,
    /** what is heard, against what is waited for */ off: computed(() =>
      note.value === null || want.value === null ? null : note.value - want.value,
    ),
    start,
    stop,
    wait,
    follow,
    sing,
    sound,
  };
}
export type Hearing = ReturnType<typeof hearing>;
