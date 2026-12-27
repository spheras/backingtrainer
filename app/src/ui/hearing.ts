import { computed, onBeforeUnmount, ref } from 'vue';
import { engine } from '../audio/engine';
import { hark } from '../audio/hark';
import { toHz, toNote } from '../audio/pitch';
import { voice } from '../audio/voice';
import { useBusy } from '../core/awake';
import { settings } from '../core/state';
import { instrument } from '../core/teachers';

/** How long a note has to hold for it to count, in ms, and how long after it another may be heard */
const HOLD = 450,
  GAP = 700;

/** For the pages about the instrument: they play a note, and listen whether it comes back. The microphone is closed on leaving. */
export function hearing() {
  const on = ref(false),
    error = ref(''),
    /** the note that sounds now */ note = ref<number | null>(null),
    /** the one that is waited for */ want = ref<number | null>(null),
    /** how much of it has been held, 0 to 1 */ held = ref(0);
  let unhear: (() => void) | null = null,
    gone = false,
    deaf = 0,
    last = 0,
    lost = 0,
    then: (() => void) | null = null,
    src: AudioBufferSourceNode | null = null;
  useBusy(() => on.value);
  function heard(hz: number | null) {
    const now = performance.now(),
      dt = Math.min(60, now - last);
    last = now;
    if (now < deaf) return;
    const m = hz ? toNote(hz, settings.a4).midi : null;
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
  /** Plays it, as the guide of the stand would, and does not take it for the student */
  async function sound(midi: number) {
    const c = engine().ctx;
    await engine().unlock();
    const x = await voice([[0, 1.6, midi]], (q) => q, c, 2.6);
    if (gone) return;
    src?.stop();
    const b = c.createBuffer(1, x.length, c.sampleRate);
    b.copyToChannel(x, 0);
    src = c.createBufferSource();
    src.buffer = b;
    // As far from concert pitch as the A one tunes to
    src.playbackRate.value = settings.a4 / 440;
    src.connect(c.destination);
    src.start();
    deaf = performance.now() + 2300;
    held.value = 0;
  }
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
    sound,
  };
}
export type Hearing = ReturnType<typeof hearing>;
