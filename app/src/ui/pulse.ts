import { onBeforeUnmount } from 'vue';
import { breath, sleepy } from '../audio/breath';
import { calm, calming } from '../audio/calm';
import { out } from '../audio/out';
import { speaker } from '../core/state';

export interface Tick {
  /** seconds, on the clock of the game */ at: number;
  how: 'first' | 'beat' | 'last';
}
/** The metronome of a game that has no end: its ticks are written a little before they sound, for the pace may change on the way. And its clock, in the time in which touches come. */
export function pulse() {
  let ctx: AudioContext | null = null,
    /** where the game begins, in the time of the page, and in that of the sound; seconds */ t0 = 0,
    a0 = 0,
    /** how much later than it is told the sound is heard */ late = 0,
    sent: AudioScheduledSourceNode[] = [],
    timer = 0,
    asked = 0,
    quiet: (() => void) | null = null;
  const leave = calming();
  function tick(t: Tick) {
    const c = ctx!,
      o = c.createOscillator(),
      g = c.createGain(),
      when = Math.max(c.currentTime, a0 + t.at);
    o.type = 'triangle';
    o.frequency.value = t.how === 'first' ? 1760 : t.how === 'last' ? 1480 : 1175;
    g.gain.setValueAtTime(0, when);
    g.gain.linearRampToValueAtTime(t.how === 'first' ? 0.5 : 0.32, when + 0.002);
    g.gain.exponentialRampToValueAtTime(0.0005, when + 0.09);
    o.connect(g).connect(out(c));
    o.start(when);
    o.stop(when + 0.1);
    o.onended = () => {
      g.disconnect();
      sent = sent.filter((x) => x !== o);
    };
    sent.push(o);
  }
  /** The clock of the sound and that of the page drift apart, and the first one goes in steps: they are brought together little by little */
  function tune(share = 0.02) {
    if (!ctx) return;
    const real = performance.now() / 1000 - ctx.currentTime + a0 + late;
    t0 = share === 1 ? real : t0 + (real - t0) * share;
  }
  function halt() {
    asked++;
    clearInterval(timer);
    sent.forEach((x) => x.stop());
    sent = [];
  }
  /** From the first tick that `next` gives, as soon as it can be. -> false, if it was stopped before it began */
  async function start(next: () => Tick): Promise<boolean> {
    halt();
    const mine = asked,
      c = await calm();
    if (mine !== asked) return false;
    ctx = c;
    const waking = !quiet && sleepy(c);
    if (waking) quiet = breath(c);
    late = speaker.value.delay ?? (c.outputLatency || c.baseLatency || 0);
    let t = next();
    a0 = c.currentTime + (waking ? 0.7 : 0.15) - t.at;
    tune(1);
    const ahead = () => {
      while (a0 + t.at < c.currentTime + 0.4) {
        tick(t);
        t = next();
      }
    };
    ahead();
    timer = window.setInterval(ahead, 60);
    return true;
  }
  onBeforeUnmount(() => {
    halt();
    leave();
    quiet?.();
  });
  return {
    start,
    halt,
    tune,
    /** seconds of the game, now or when a touch came */ now: (ms = performance.now()) => ms / 1000 - t0,
  };
}
