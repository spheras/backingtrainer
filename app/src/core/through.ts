import type { Speaker } from './types';

/**
 * Which speaker is sounding. A browser does not say it, and the one that was chosen the last time may be switched off by now: then the score, the lights and
 * the games wait for a sound that has already been heard. So whoever has one that is late is asked where the sound comes out.
 */
export const LATE = 0.1;
/** No device takes this long by itself, or hardly any: what was set is the delay of a wireless speaker, without saying that it was one */
const WIRELESS = 0.15;
export const isLate = (s: Speaker) => (s.delay ?? 0) >= LATE;
/**
 * Whether it is worth saying that the sound takes `real` and not `believed`. Whoever has several speakers has said that it sounds through the device itself:
 * what is measured has the microphone in it, and is not a reason to contradict them, nor to talk of a delay to somebody who has no speaker. With only one,
 * a lot more than what a device takes is most likely a wireless one that nobody has named.
 */
export const worthSaying = (l: Speaker[], chosen: Speaker, real: number, believed: number) =>
  chosen.id !== 'device' || (l.length < 2 && real - believed >= WIRELESS);
/** The delay of a speaker that was put down to the device goes to a speaker of its own. Only once: whoever sets the device again does mean the device. */
export function apart(l: Speaker[], chosen: string): { speakers: Speaker[]; speaker: string } {
  const d = l.find((s) => s.id === 'device');
  if (!d || d.own || (d.delay ?? 0) < WIRELESS) return { speakers: l, speaker: chosen };
  const other: Speaker = { ...d, id: 'wireless', name: 'Bluetooth speaker' };
  return {
    speakers: [
      ...l.map((s) => (s === d ? { ...s, delay: null, byEar: false, doubted: false, own: true } : s)),
      other,
    ],
    speaker: chosen === 'device' ? other.id : chosen,
  };
}
