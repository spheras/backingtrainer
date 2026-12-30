import type { Health } from '../audio/ear.worker';
import type { Expected, Report } from '../audio/judge';

/**
 * A take that somebody wants to have looked at: what the microphone heard on the left and what the app was playing on the right, moved by what the
 * speaker takes (a Bluetooth one, most of a second) so that whoever listens hears them together, and beside them what was written, what the ear made of it and how the device is. It is a WAV that any player opens, with one more chunk (`tuti`),
 * which tools/bt/recording.py reads. Nothing is sent: whoever records it decides what to do with the file.
 */
export type Told = 'nothing' | 'well' | 'faults' | 'other';
export interface Facts {
  format: 1;
  piece: string;
  title: string;
  at: string;
  /** what is written, with its place in the score. In seconds from the beginning of the file, as the app played it; or in those of the score, if it
   * followed the player (`steps`) */ notes: (Expected & { q: number })[];
  /** where the ear thought that the player was, from each moment on */ steps?: {
    t: number;
    i: number;
    quiet: boolean;
  }[];
  /** the ear; without it, it could not say anything */ report: Report | null;
  /** speed at which it was played */ rate: number;
  a4: number;
  /** what sounded besides the player; null, nothing at all */ sounding: {
    guide: boolean;
    drone: boolean;
    band: number;
    click: number;
  } | null;
  /** the microphone as the browser gives it, whatever it was asked for */ mic: {
    name: string;
    settings: MediaTrackSettings;
  };
  /** the band was already sounding when the microphone was opened: the first seconds are not here */ late?: boolean;
  /** how the clock of the microphone went */ health?: Health;
  /** seconds that the right side has been moved, so that both sound together; what is written keeps the times of the app */ aligned?: number;
  /** what happened with the microphone until then (audio/mic.ts), and how many times the sound of the app was late */ trail?: string[];
  output?: object;
  device: { agent: string; rate: number; lag: number; instrument: string };
  /** by whoever played */ told?: Told;
  where?: 'speaker' | 'headphones';
  words?: string;
}
export interface Raw {
  mic: Int16Array<ArrayBuffer>;
  ref: Int16Array<ArrayBuffer>;
  /** samples in a second */ rate: number;
  /** moment of the audio clock where it begins */ at: number;
}

/** Without `ref`, only the microphone, for whoever wants to hear themselves */
export function wav({ mic, ref, rate }: Omit<Raw, 'ref' | 'at'> & { ref?: Raw['ref'] }, facts: Facts): Blob {
  const text = new TextEncoder().encode(JSON.stringify(facts)),
    pad = text.length % 2,
    n = mic.length,
    wide = ref ? 4 : 2,
    by = Math.round((facts.aligned ?? 0) * rate),
    size = 12 + 24 + 8 + text.length + pad + 8 + n * wide,
    b = new ArrayBuffer(size),
    v = new DataView(b);
  let i = 0;
  const name = (s: string) => {
      for (const c of s) v.setUint8(i++, c.charCodeAt(0));
    },
    long = (x: number) => {
      v.setUint32(i, x, true);
      i += 4;
    },
    short = (x: number) => {
      v.setInt16(i, x, true);
      i += 2;
    };
  name('RIFF');
  long(size - 8);
  name('WAVEfmt ');
  long(16);
  short(1);
  short(wide / 2);
  long(rate);
  long(rate * wide);
  short(wide);
  short(16);
  name('tuti');
  long(text.length);
  new Uint8Array(b, i, text.length).set(text);
  i += text.length + pad;
  name('data');
  long(n * wide);
  for (let k = 0; k < n; k++) {
    short(mic[k]);
    if (ref) short(ref[k - by] ?? 0);
  }
  return new Blob([b], { type: 'audio/wav' });
}
/** “tutti-greensleeves-2026-12-27-1804-well.wav” */
export const fileName = (f: Facts) =>
  `tutti-${f.piece}-${f.at.slice(0, 16).replace('T', '-').replace(':', '')}${f.told ? `-${f.told}` : ''}.wav`.replace(
    /[^\w.-]+/g,
    '-',
  );
