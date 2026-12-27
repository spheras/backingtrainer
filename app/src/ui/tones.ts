import { onBeforeUnmount } from 'vue';
import { engine } from '../audio/engine';
import { single } from '../audio/voice';
/** Notes that sound at once under a finger: each one is made the first time, and kept while the page is open */
export function tones() {
  const made = new Map<number, Promise<AudioBuffer>>();
  let now: { src: AudioBufferSourceNode; g: GainNode } | null = null,
    gone = false,
    turn = 0;
  const make = (midi: number) => {
    let p = made.get(midi);
    if (!p) {
      const c = engine().ctx;
      p = single(midi, c).then((x) => {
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
    if (!now) return;
    const c = engine().ctx,
      { src, g } = now;
    now = null;
    g.gain.setTargetAtTime(0, c.currentTime, 0.03);
    src.stop(c.currentTime + 0.2);
  }
  /** One takes the place of the one before, as in an instrument that is blown */
  async function touch(midi: number) {
    hush();
    const mine = turn,
      c = engine().ctx;
    void engine().unlock();
    const b = await make(midi).catch(() => null);
    if (!b || gone || mine !== turn) return;
    const src = c.createBufferSource(),
      g = c.createGain();
    src.buffer = b;
    src.connect(g).connect(c.destination);
    src.start();
    now = { src, g };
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
