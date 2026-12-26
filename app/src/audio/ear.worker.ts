import '../core/older';
import { judge, type Expected, type Report } from './judge';

/** Keeps the last minutes at a quarter of the rate, and judges them when asked. Nothing is stored or sent anywhere. */
const KEEP = 12 * 60;
let sr = 48000,
  by = 4,
  taps = new Float32Array(1),
  parts: { at: number; mic: Int16Array; ref: Int16Array }[] = [],
  tails = [new Float32Array(0), new Float32Array(0)],
  next = -1;
function setup(rate: number) {
  sr = rate;
  by = Math.max(1, Math.round(rate / 12000));
  const n = 24 * by + 1,
    c = (n - 1) / 2;
  taps = new Float32Array(n);
  let s = 0;
  for (let i = 0; i < n; i++) {
    const x = (i - c) / by;
    taps[i] =
      (x ? Math.sin(Math.PI * x * 0.92) / (Math.PI * x) : 0.92) *
      (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / (n - 1)));
    s += taps[i];
  }
  for (let i = 0; i < n; i++) taps[i] /= s;
  clear();
}
function clear() {
  parts = [];
  tails = [0, 1].map(() => new Float32Array(taps.length - 1));
  next = -1;
}
function thin(x: Float32Array, k: number) {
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
  if (at < next) clear();
  else if (at > next) tails = tails.map((t) => new Float32Array(t.length)); // the sound card skipped: what was heard before is still good
  next = at + mic.length;
  parts.push({ at, mic: thin(mic, 0), ref: thin(ref, 1) });
  while (parts.length * mic.length > KEEP * sr) parts.shift();
}
self.onmessage = (e: MessageEvent) => {
  const d = e.data;
  if (d.port) {
    setup(d.rate);
    (d.port as MessagePort).onmessage = (m) => take(m.data);
  } else if (d.clear) clear();
  else if (d.notes) {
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
