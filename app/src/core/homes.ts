/** The libraries of our teachers, each with the music for their instrument. They are brought by themselves, their pieces are among ours, and they
 *  can be turned off or removed like any other. The first one is where everybody comes from, before there was a choice. */
export const HOMES = [
  { id: 'btmusicbooks', name: 'Tutti Flute', url: 'https://tutti-academy.github.io/tutti-flute/' },
  { id: 'tuttirecorde', name: 'Tutti Recorder', url: 'https://tutti-academy.github.io/tutti-recorder/' },
  { id: 'tuttimelodic', name: 'Tutti Melodica', url: 'https://tutti-academy.github.io/tutti-melodica/' },
];
export const OURS = HOMES[0];
export const ours = (l: { id: string; url: string }) => HOMES.some((h) => h.id === l.id && h.url === l.url);
