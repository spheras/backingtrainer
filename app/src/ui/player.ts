import { onBeforeUnmount } from 'vue';
import { engine } from '../audio/engine';
import { out } from '../audio/out';
import { crisp, voice } from '../audio/voice';
import type { Heard } from '../core/exam';

/** One tick of the metronome, as those of the stand */
function tick(x: Float32Array, rate: number, at: number, strong: boolean) {
  const from = Math.round(at * rate),
    n = Math.min(x.length - from, Math.round(0.08 * rate)),
    hz = strong ? 1760 : 1175,
    loud = strong ? 0.42 : 0.26;
  for (let i = 0; i < n; i++) {
    const s = i / rate,
      a = Math.min(1, s / 0.002) * loud * Math.exp(-s * 90),
      p = (s * hz) % 1;
    x[from + i] += a * (p < 0.5 ? 4 * p - 1 : 3 - 4 * p);
  }
}
/** Plays what a question has to be heard, with the instrument of the teacher; or only its ticks (`mute`), for whoever is going to tap it. */
export function player() {
  let src: AudioBufferSourceNode | null = null,
    gone = false,
    last = 0;
  const stop = () => {
    last++;
    src?.stop();
    src = null;
  };
  onBeforeUnmount(() => {
    gone = true;
    stop();
  });
  /** -> when the first tick, the first beat and the end are heard, in the time of the page; null, if it was stopped before */
  async function play(h: Heard, mute = false): Promise<{ count: number; from: number; to: number } | null> {
    stop();
    const mine = last,
      c = engine().ctx,
      q = 60 / h.bpm,
      before = (h.count ?? 0) * (h.ticks ?? 1) * q + 0.06,
      long = Math.max(...h.notes.map(([a, d]) => a + d)) * q,
      notes = h.notes.map(([a, d, m]): [number, number, number] => [before + a * q, d * q, m]);
    await engine().unlock();
    const all = before + long + 1,
      x = mute
        ? new Float32Array(Math.ceil(all * c.sampleRate))
        : h.crisp
          ? await crisp(notes, c, all)
          : await voice(notes, (s) => s, c, all);
    if (gone || mine !== last) return null;
    if (h.ticks)
      for (let k = 0; 0.06 + k * h.ticks * q < before + long - 0.02; k++)
        tick(x, c.sampleRate, 0.06 + k * h.ticks * q, h.bar ? k % h.bar === 0 : !k);
    const b = c.createBuffer(1, x.length, c.sampleRate);
    b.copyToChannel(x as Float32Array<ArrayBuffer>, 0);
    src = c.createBufferSource();
    src.buffer = b;
    src.connect(out(c));
    src.start();
    const now = performance.now() + 1000 * (c.outputLatency || c.baseLatency || 0);
    return { count: now + 60, from: now + before * 1000, to: now + (before + long) * 1000 };
  }
  return { play, stop };
}
