import { restful } from './rest';

/**
 * The way out for what sounds under a finger. The player of the pieces asks for a large cushion (`playback`), so that nothing cuts a work, and a finger
 * needs the smallest one. A sound card that is asleep takes its time to wake up: it is kept awake for as long as there is something to be touched.
 */
let own: AudioContext | null = null,
  users = 0,
  rest = 0;
export const quick = () => (own ??= restful(new AudioContext({ latencyHint: 'interactive' })));
export function wake() {
  clearTimeout(rest);
  if (quick().state !== 'running') void quick().resume();
}
/** There is something to be touched. -> to say that it is gone */
export function touching(): () => void {
  users++;
  wake();
  const cover = () => {
    if (!document.hidden) wake();
  };
  document.addEventListener('visibilitychange', cover);
  return () => {
    document.removeEventListener('visibilitychange', cover);
    if (!--users) rest = window.setTimeout(() => void quick().suspend(), 20_000);
  };
}
