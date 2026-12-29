import { onBeforeUnmount } from 'vue';
import { breath, sleepy } from '../audio/breath';
import { calm, calming } from '../audio/calm';
import { out } from '../audio/out';
import { closed, crisp, voice, type Sung } from '../audio/voice';
import type { Heard } from '../core/exam';
import { speaker } from '../core/state';

/** One tick of the metronome, as those of the stand */
function tick(x: Float32Array, rate: number, at: number, strong: boolean) {
  const from = Math.round(at * rate),
    n = Math.min(x.length - from, Math.round(0.12 * rate)),
    hz = strong ? 1760 : 1175,
    loud = strong ? 0.42 : 0.26;
  for (let i = 0; i < n; i++) {
    const s = i / rate,
      a = Math.min(1, s / 0.002) * loud * Math.exp(-s * 55),
      p = (s * hz) % 1;
    x[from + i] += a * (p < 0.5 ? 4 * p - 1 : 3 - 4 * p);
  }
}
/** How long a wireless speaker is given to wake up before the first tick: it would eat it */
const WAKE = 0.6;
/** Plays what a question has to be heard, with the instrument of the teacher; or only its ticks (`mute`), for whoever is going to tap it. */
export function player() {
  let src: AudioBufferSourceNode | null = null,
    gone = false,
    last = 0,
    /** the speaker is kept awake from the first time to the last: between two ticks there is nothing, and it would eat the next one */ quiet:
      (() => void) | null = null;
  const stop = () => {
    last++;
    src?.stop();
    src = null;
  };
  const leave = calming();
  onBeforeUnmount(() => {
    leave();
    gone = true;
    stop();
    quiet?.();
  });
  /** -> when the first tick, the first beat and the end are heard, in the time of the page; null, if it was stopped before */
  async function play(h: Heard, mute = false): Promise<{ count: number; from: number; to: number } | null> {
    stop();
    const mine = last,
      c = await calm(),
      q = 60 / h.bpm,
      before = (h.clicks ? Math.max(0, -h.clicks[0][0]) : (h.count ?? 0) * (h.ticks ?? 1)) * q + 0.06,
      counted = !!(h.clicks || h.ticks),
      exact = counted || !!h.exact,
      sung = Math.max(...h.notes.map(([a, d]) => a + d)) * q,
      long = sung + (exact ? (h.rest ?? 0) * q : 0),
      notes = (h.crisp || !h.played ? h.notes : h.played).map(
        ([a, d, m, ...how]) => [before + a * q, d * q, m, ...how] as Sung,
      );
    const all = before + long + 1,
      x = mute
        ? new Float32Array(Math.ceil(all * c.sampleRate))
        : h.crisp
          ? await crisp(notes, c, all)
          : await voice(notes, (s) => s, c, all);
    if (gone || mine !== last) return null;
    if (exact && !mute) closed(x, c.sampleRate, before + sung, counted ? 0.09 : 0.25);
    for (const [at, strong] of h.clicks ?? []) tick(x, c.sampleRate, before + at * q, strong);
    if (h.ticks)
      for (let k = 0; 0.06 + k * h.ticks * q < before + long - 0.02; k++) {
        const at = (k - (h.count ?? 0)) * h.ticks;
        if (h.hush && at >= h.hush[0] - 1e-6 && at < h.hush[1] - 1e-6) continue;
        tick(x, c.sampleRate, 0.06 + k * h.ticks * q, h.bar ? (h.strong ?? [0]).includes(k % h.bar) : !k);
      }
    const b = c.createBuffer(1, x.length, c.sampleRate);
    b.copyToChannel(x as Float32Array<ArrayBuffer>, 0);
    src = c.createBufferSource();
    src.buffer = b;
    src.connect(out(c));
    const lead = !quiet && sleepy(c) ? WAKE : 0;
    if (lead) quiet = breath(c);
    src.start(c.currentTime + lead);
    // As late as the speaker was set to be, as everywhere
    const late = speaker.value.delay ?? (c.outputLatency || c.baseLatency || 0),
      now = performance.now() + 1000 * (lead + late);
    return { count: now + 60, from: now + before * 1000, to: now + (before + long) * 1000 };
  }
  /** A piece of a recording, until it ends */
  async function real(data: ArrayBuffer): Promise<{ from: number; to: number } | null> {
    stop();
    const mine = last,
      c = await calm(),
      b = await c.decodeAudioData(data.slice(0));
    if (gone || mine !== last) return null;
    src = c.createBufferSource();
    src.buffer = b;
    src.connect(out(c));
    const lead = !quiet && sleepy(c) ? WAKE : 0.05;
    if (lead === WAKE) quiet = breath(c);
    src.start(c.currentTime + lead);
    const late = speaker.value.delay ?? (c.outputLatency || c.baseLatency || 0),
      from = performance.now() + 1000 * (lead + late);
    return { from, to: from + b.duration * 1000 };
  }
  return { play, real, stop };
}
