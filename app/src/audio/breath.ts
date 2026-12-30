import { settings, speaker } from '../core/state';

/**
 * A Bluetooth speaker falls asleep when nothing at all comes to it, and wakes up with a crackle, or late: a knock on its own is eaten, and in the
 * count before a piece there is a noise around each one. So there is always something: a tone too low to be heard. No air: however faint, it is heard
 * as a hiss when the volume is high and nothing else sounds, and it was.
 * It goes straight to the speaker, and what the app says that it plays (`Engine.output`) does not have it. -> to stop it
 */
export function breath(c: AudioContext): () => void {
  const low = c.createOscillator(),
    out = c.createGain(),
    now = c.currentTime;
  low.frequency.value = 28;
  out.gain.setValueAtTime(0, now);
  out.gain.linearRampToValueAtTime(0.012, now + 0.2);
  low.connect(out).connect(c.destination);
  low.start();
  low.onended = () => out.disconnect();
  return () => {
    const t = c.currentTime;
    out.gain.setTargetAtTime(0, t, 0.05);
    low.stop(t + 0.4);
  };
}
/** Whether the speaker is one of those: a wireless one, that somebody has said is being used. Not by what the browser says that it takes: a phone alone may take as long, and in its own speaker the tone clicks. */
export const sleepy = () => settings.speaker !== 'device' && (speaker.value.delay ?? 0) >= 0.1;
/** Whether what sounds comes too late to be under a finger, whatever the reason */
export const tardy = (c: AudioContext) => Math.max(speaker.value.delay ?? 0, c.outputLatency || 0) >= 0.1;
