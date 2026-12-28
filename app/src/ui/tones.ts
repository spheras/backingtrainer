import { onBeforeUnmount } from 'vue';
import { out } from '../audio/out';
import { plain, sampled } from '../audio/voice';
import { settings } from '../core/state';

/**
 * Notes that sound at once under a finger. Three things made them late, half a second in all, and none of them is here: the player of the pieces
 * asks for a large cushion (`playback`), so that nothing cuts a work, and a finger needs the smallest one; a note was made before it was heard,
 * and now it is played straight from the notes of the teacher; and it began with its breath, and now with its sound.
 */
let quick: AudioContext | null = null,
  users = 0,
  rest = 0;
const context = () => (quick ??= new AudioContext({ latencyHint: 'interactive' }));
/** A sound card that is asleep takes its time to wake up: it is kept awake for as long as there is something to be touched */
function wake() {
  clearTimeout(rest);
  if (context().state !== 'running') void context().resume();
}
type Ready = Awaited<ReturnType<typeof sampled>>;
const HELD = 1.1,
  RISE = 0.004,
  FALL = 0.22;

export function tones() {
  const plains = new Map<number, AudioBuffer>(),
    now: { src: AudioBufferSourceNode; cut: GainNode }[] = [];
  let gone = false,
    turn = 0,
    has: Ready | undefined;
  users++;
  wake();
  const load = async () => (has ??= await sampled(context()).catch(() => null));
  void load();
  const cover = () => {
    if (!document.hidden) wake();
  };
  document.addEventListener('visibilitychange', cover);
  function hush() {
    turn++;
    const c = context();
    for (const { src, cut } of now.splice(0)) {
      cut.gain.setTargetAtTime(0, c.currentTime, 0.012);
      src.stop(c.currentTime + 0.1);
    }
  }
  function sound(midi: number, loud: number, long: number) {
    const c = context(),
      src = c.createBufferSource(),
      env = c.createGain(),
      cut = c.createGain(),
      at = c.currentTime;
    let from = 0;
    if (has) {
      const x = has.tones.reduce((m, z) => (Math.abs(z.midi - midi) < Math.abs(m.midi - midi) ? z : m)),
        zero = has.zero + x.at;
      src.buffer = has.buffer;
      src.playbackRate.value = 2 ** ((midi - x.midi) / 12);
      src.loop = true;
      src.loopStart = zero + x.loop[0];
      src.loopEnd = zero + x.loop[1];
      from = zero + x.atk;
    } else {
      let b = plains.get(midi);
      if (!b) {
        const y = plain([[0, HELD + FALL, midi]], (q) => q, c.sampleRate, HELD + FALL);
        b = c.createBuffer(1, y.length, c.sampleRate);
        b.copyToChannel(y, 0);
        plains.set(midi, b);
      }
      src.buffer = b;
    }
    src.playbackRate.value *= settings.a4 / 440;
    env.gain.setValueAtTime(0, at);
    env.gain.linearRampToValueAtTime(loud, at + RISE);
    env.gain.setTargetAtTime(loud * 0.7, at + RISE, 0.06);
    env.gain.setTargetAtTime(0, at + long, FALL / 3);
    src.connect(env).connect(cut).connect(out(c));
    src.start(0, from);
    src.stop(at + long + FALL * 2);
    now.push({ src, cut });
  }
  function play(l: number[], long: number) {
    hush();
    const mine = turn;
    wake();
    const all = () => l.forEach((m) => sound(m, 0.95 / Math.sqrt(l.length), long));
    // Nothing is waited for if it is here already
    if (has !== undefined) all();
    else void load().then(() => !gone && mine === turn && all());
  }
  onBeforeUnmount(() => {
    gone = true;
    hush();
    document.removeEventListener('visibilitychange', cover);
    if (!--users) rest = window.setTimeout(() => void context().suspend(), 20_000);
  });
  return {
    /** One takes the place of the one before, as in an instrument that is blown; several, on a keyboard, sound together */
    touch: (...l: number[]) => play(l, HELD),
    /** one note, for longer */ hold: (midi: number, long: number) => play([midi], long),
    hush,
  };
}
