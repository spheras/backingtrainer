import { onBeforeUnmount, watch } from 'vue';
import { settings, toast } from './state';

/** So long without music and without anybody touching anything, and the tablet may rest: it was left on the stand */
const FORGOTTEN = 30 * 60e3;
const reasons = new Set<() => boolean>();
/** Something is sounding, or being played */
export const busy = () => [...reasons].some((f) => f());
let lock: WakeLockSentinel | null = null,
  asking = false,
  told = false,
  last = 0;
/** Something that goes on without touching the screen, for as long as the component that says it is there */
export function useBusy(f: () => boolean) {
  reasons.add(f);
  onBeforeUnmount(() => reasons.delete(f));
}
const wanted = () =>
  settings.keepAwake && document.visibilityState === 'visible' && Date.now() - last < FORGOTTEN;
function drop() {
  void lock?.release().catch(() => {});
  lock = null;
}
async function look() {
  if (busy()) last = Date.now();
  if (!wanted()) return drop();
  if (asking || (lock && !lock.released) || !navigator.wakeLock) return;
  asking = true;
  try {
    lock = await navigator.wakeLock.request('screen');
    if (!wanted()) drop();
  } catch {
    // Leaving the page also ends here: that is not a refusal
    if (!told && wanted()) {
      told = true;
      toast('This device does not let the screen stay on: perhaps it is saving battery');
    }
  }
  asking = false;
}
/** Keeps the screen on while the app is in sight, sounding or not: a score is also read in silence */
export function startAwake() {
  const back = () => void look(),
    touched = () => {
      last = Date.now();
      back();
    };
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') touched();
    else back();
  });
  addEventListener('pointerdown', touched, true);
  addEventListener('keydown', touched, true);
  watch(() => settings.keepAwake, back);
  setInterval(back, 15e3); // the browser lets go of it whenever it likes
  touched();
}
