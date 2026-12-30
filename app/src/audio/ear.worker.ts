import '../core/older';
import { Catcher, type Awaited } from './catch';
import { Follower, type Written } from './follow';
import { CLEAR, echo, judge, type Expected, type Report } from './judge';

/** Keeps the last minutes at a quarter of the rate, and judges them when asked; and the microphone at half, to be heard again. Nothing is stored or sent anywhere. */
/** The microphone, from a moment of the audio clock */
export interface Take {
  x: Int16Array<ArrayBuffer>;
  /** what the app was playing, if it was asked for */ y?: Int16Array<ArrayBuffer>;
  at: number;
  rate: number;
  /** how it went, to know why a take lacks something */ health: Health;
}
/** Of the audio clock: times that it skipped, that it came back a little, and that all of it began again */
export interface Health {
  skips: number;
  back: number;
  again: number;
}
const KEEP = 12 * 60;
let sr = 48000,
  by = 4,
  fine = 2,
  taps = new Float32Array(1),
  few = new Float32Array(1),
  /** what the app plays is kept at half the rate too, for whoever wants to save a take */ lab = false,
  parts: { at: number; mic: Int16Array; ref: Int16Array; own: Int16Array; out?: Int16Array }[] = [],
  tails: Float32Array[] = [],
  next = -1,
  health: Health = { skips: 0, back: 0, again: 0 },
  follower: Follower | null = null,
  catcher: Catcher | null = null,
  heard = 0;
function setup(rate: number) {
  sr = rate;
  by = Math.max(1, Math.round(rate / 12000));
  fine = Math.max(1, Math.round(rate / 24000));
  taps = sieve(by);
  few = sieve(fine);
  clear();
}
/** Takes out what does not fit in one sample of every `by` */
function sieve(by: number) {
  const n = 24 * by + 1,
    c = (n - 1) / 2,
    taps = new Float32Array(n);
  let s = 0;
  for (let i = 0; i < n; i++) {
    const x = (i - c) / by;
    taps[i] =
      (x ? Math.sin(Math.PI * x * 0.92) / (Math.PI * x) : 0.92) *
      (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (n - 1)));
    s += taps[i];
  }
  return taps.map((v) => v / s);
}
function clear() {
  health = { skips: 0, back: 0, again: 0 };
  forget();
}
function forget() {
  parts = [];
  tails = [taps, taps, few, few].map((t) => new Float32Array(t.length - 1));
  next = -1;
}
function thin(x: Float32Array, k: number, taps: Float32Array, by: number) {
  const t = tails[k],
    all = new Float32Array(t.length + x.length);
  all.set(t);
  all.set(x, t.length);
  tails[k] = all.slice(x.length);
  const out = new Int16Array(x.length / by);
  for (let i = 0; i < out.length; i++) {
    let s = 0;
    const a = i * by;
    for (let j = 0; j < taps.length; j++) s += all[a + j] * taps[j];
    out[i] = Math.max(-1, Math.min(1, s)) * 32767;
  }
  return out;
}
function take({ at, mic, ref }: { at: number; mic: Float32Array; ref: Float32Array }) {
  let top = -1,
    low = 1;
  for (const v of mic) {
    if (v > top) top = v;
    if (v < low) low = v;
  }
  self.postMessage({ level: (top - low) / 2 });
  if (next >= 0 && at !== next) {
    // The sound card stumbled: what was heard before is still good, unless the clock is another one
    if (at < next - sr) {
      health.again++;
      forget();
    } else if (at < next) {
      health.back++;
      at = next;
    } else health.skips++;
    tails = tails.map((t) => new Float32Array(t.length));
  }
  next = at + mic.length;
  parts.push({
    at,
    mic: thin(mic, 0, taps, by),
    ref: thin(ref, 1, taps, by),
    own: thin(mic, 2, few, fine),
    ...(lab && { out: thin(ref, 3, few, fine) }),
  });
  while (parts.length * mic.length > KEEP * sr) parts.shift();
  if (catcher) {
    const p = parts[parts.length - 1],
      real = (x: Int16Array) => Float32Array.from(x, (v) => v / 32768),
      caught = catcher.feed(real(p.mic), real(p.ref), (at - (taps.length - 1) / 2) / sr);
    if (caught.length || heard !== catcher.note)
      self.postMessage({ caught, note: (heard = catcher.note), shift: catcher.shift });
  }
  if (!follower) return;
  const place = follower.feed(
    Float32Array.from(parts[parts.length - 1].mic, (v) => v / 32768),
    (at - (taps.length - 1) / 2) / sr,
  );
  if (place) self.postMessage({ place });
}
self.onmessage = (e: MessageEvent) => {
  const d = e.data;
  if (d.port) {
    setup(d.rate);
    (d.port as MessagePort).onmessage = (m) => take(m.data);
  } else if (d.lab !== undefined) lab = d.lab;
  else if (d.clear) clear();
  else if (d.follow !== undefined) {
    follower = d.follow && new Follower(d.follow as Written[], sr / by);
    follower?.go(d.from);
  } else if (d.await !== undefined)
    catcher = d.await && new Catcher(d.await as Awaited[], sr / by, d.tuning, d.seeks);
  else if (d.go !== undefined) follower?.go(d.go);
  else if (d.loop) {
    const last = parts.slice(-Math.ceil((14 * sr) / (parts[0]?.mic.length * by || 1))),
      all = (f: 'mic' | 'ref') => Float32Array.from(last.flatMap((p) => Array.from(p[f], (v) => v / 32768))),
      x = echo(all('mic'), all('ref'), sr / by);
    self.postMessage({ id: d.id, report: { delay: x.delay, clear: x.sure > CLEAR } });
  } else if (d.take) {
    const [from, to] = (d.take as [number, number]).map((t) => t * sr),
      use = parts.filter((p) => p.at + p.own.length * fine > from && p.at < to),
      last = use.at(-1),
      first = use[0]?.at ?? 0,
      n = last ? Math.round((last.at - first) / fine) + last.own.length : 0,
      x = new Int16Array(n),
      y = d.both ? new Int16Array(n) : undefined;
    for (const p of use) {
      const i = Math.round((p.at - first) / fine);
      x.set(p.own, i);
      if (p.out) y?.set(p.out, i);
    }
    const take: Take = {
      x,
      at: (first - (few.length - 1) / 2) / sr,
      rate: sr / fine,
      health,
      ...(y && { y }),
    };
    self.postMessage({ id: d.id, take }, { transfer: y ? [x.buffer, y.buffer] : [x.buffer] });
  } else if (d.notes) {
    const notes = d.notes as Expected[],
      rate = sr / by,
      from = Math.max(0, notes.length ? d.from * sr : 0),
      use = parts.filter((p) => p.at + p.mic.length * by > from),
      t = (use[0]?.at ?? 0) / sr - (taps.length - 1) / 2 / sr;
    const join = (k: 'mic' | 'ref') => {
      // Everything at its moment, and silence where the sound card skipped
      const last = use.at(-1),
        x = new Float32Array(last ? Math.round((last.at - use[0].at) / by) + last[k].length : 0);
      for (const p of use) {
        const i = Math.round((p.at - use[0].at) / by);
        for (let j = 0; j < p[k].length; j++) x[i + j] = p[k][j] / 32768;
      }
      return x;
    };
    try {
      const r: Report = judge(
        join('mic'),
        join('ref'),
        rate,
        notes.map((n) => ({ ...n, t0: n.t0 - t, t1: n.t1 - t })),
        (p) => self.postMessage({ id: d.id, progress: p }),
      );
      self.postMessage({ id: d.id, report: r });
    } catch (x) {
      self.postMessage({ id: d.id, error: String(x) });
    }
  }
};
