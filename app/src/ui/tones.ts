import { onBeforeUnmount } from 'vue';
import { engine } from '../audio/engine';
import { crisp, single } from '../audio/voice';
/** Notes that sound at once under a finger: each one is made the first time, and kept while the page is open */
/** `long`: how much each one lasts, in seconds, for those that are held; they begin at once, as a rhythm does */
export function tones(long?: number) {
  const made = new Map<number, Promise<AudioBuffer>>(),
    now: { src: AudioBufferSourceNode; g: GainNode }[] = [];
  let gone = false,
    turn = 0;
  const make = (midi: number) => {
    let p = made.get(midi);
    if (!p) {
      const c = engine().ctx;
      p = (long ? crisp([[0, long, midi]], c, long + 0.1) : single(midi, c)).then((x) => {
        const b = c.createBuffer(1, x.length, c.sampleRate);
        b.copyToChannel(x, 0);
        return b;
      });
      made.set(midi, p);
    }
    return p;
  };
  function hush() {
    turn++;
    const c = engine().ctx;
    for (const { src, g } of now.splice(0)) {
      g.gain.setTargetAtTime(0, c.currentTime, 0.03);
      src.stop(c.currentTime + 0.2);
    }
  }
  /** One takes the place of the one before, as in an instrument that is blown; several, on a keyboard, sound together */
  async function touch(...l: number[]) {
    hush();
    const mine = turn,
      c = engine().ctx;
    void engine().unlock();
    const all = await Promise.all(l.map(make)).catch(() => null);
    if (!all || gone || mine !== turn) return;
    for (const b of all) {
      const src = c.createBufferSource(),
        g = c.createGain();
      src.buffer = b;
      g.gain.value = 1 / Math.sqrt(l.length);
      src.connect(g).connect(c.destination);
      src.start();
      now.push({ src, g });
    }
  }
  onBeforeUnmount(() => {
    gone = true;
    hush();
  });
  return {
    touch,
    hush,
    /** so that the first one is not late */ ready: (l: number[]) => l.forEach((n) => void make(n)),
  };
}
