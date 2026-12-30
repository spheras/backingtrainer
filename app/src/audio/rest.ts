/**
 * With the screen off, or with another app in front, nothing sounds and nothing listens: every way out for the sound is stopped, and goes on when the page
 * is seen again. Stopping the music is not enough: one that is open keeps the device awake even in silence, and more so with the tone that keeps a
 * speaker from falling asleep (./breath.ts). A tablet that was left like that with its screen off had no battery at night.
 */
const slept = new Set<AudioContext>();
/** Every `AudioContext` that is made goes through here */
export function restful(c: AudioContext): AudioContext {
  const look = () => {
    if (document.hidden) {
      if (c.state !== 'running') return;
      slept.add(c);
      void c.suspend().catch(() => {});
    } else if (slept.delete(c)) void c.resume().catch(() => {}); // if a finger is asked for, the next `play` has one
  };
  document.addEventListener('visibilitychange', look);
  c.addEventListener('statechange', () => document.hidden && look()); // something was about to begin
  return c;
}
