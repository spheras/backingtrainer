/**
 * Another way out for the sound, for what is short and has to be on the beat: the lessons, the rhythms and the exams. The one of the pieces (`Engine`)
 * may have a time-stretcher or the microphone in it, and from the first of them the browser makes all its sound in a thread that anything holds up: on a
 * slow device a bit of silence gets in here and there, and a metronome slows down, hurries or loses a tick. Nothing of that kind is ever put in this one.
 */
import { engine } from './engine';
import { restful } from './rest';

let own: AudioContext | null = null,
  users = 0,
  rest = 0;
/** Some browsers only let one begin while a finger is there: in them, the one of the pieces, which has begun already */
export async function calm(): Promise<AudioContext> {
  own ??= restful(new AudioContext({ latencyHint: 'playback' }));
  if (own.state !== 'running')
    await Promise.race([own.resume().catch(() => {}), new Promise((ok) => setTimeout(ok, 400))]);
  if ((own.state as string) === 'running') return own;
  const e = engine();
  await e.unlock();
  return e.ctx;
}
/** It is put to rest when nobody has needed it for a while. -> to say that one is gone */
export function calming(): () => void {
  users++;
  clearTimeout(rest);
  return () => {
    if (!--users) rest = window.setTimeout(() => void own?.suspend(), 20_000);
  };
}
