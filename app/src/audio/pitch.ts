/** Fundamental of a monophonic sound (McLeod's method). Returns null for noise and silence. */
export function pitch(
  x: Float32Array,
  sr: number,
  min = 180,
  max = 2600,
): { hz: number; clarity: number } | null {
  const n = x.length;
  let rms = 0;
  for (let i = 0; i < n; i++) rms += x[i] * x[i];
  if (Math.sqrt(rms / n) < 0.004) return null;
  const top = Math.min(n >> 1, Math.ceil(sr / min) + 2),
    low = Math.max(2, Math.floor(sr / max)),
    d = new Float32Array(top + 1),
    W = n - top;
  let m = 0;
  for (let i = 0; i < W; i++) m += x[i] * x[i];
  let tail = m;
  for (let k = 0; k <= top; k++) {
    if (k) tail += x[W + k - 1] * x[W + k - 1] - x[k - 1] * x[k - 1];
    let r = 0;
    for (let i = 0; i < W; i++) r += x[i] * x[i + k];
    d[k] = (2 * r) / (m + tail + 1e-12);
  }
  let k = 1;
  while (k < top && d[k] > 0) k++;
  const peaks: number[] = [];
  while (k < top) {
    while (k < top && d[k] <= 0) k++;
    let b = k;
    while (k < top && d[k] > 0) {
      if (d[k] > d[b]) b = k;
      k++;
    }
    if (b > low && b < top) peaks.push(b);
  }
  if (!peaks.length) return null;
  const best = Math.max(...peaks.map((p) => d[p]));
  if (best < 0.8) return null;
  const p = peaks.find((q) => d[q] >= best * 0.93)!,
    a = d[p - 1],
    b = d[p],
    c = d[p + 1],
    s = (a - c) / (2 * (a - 2 * b + c) || 1);
  return { hz: sr / (p + s), clarity: b };
}
export const NOTES = ['Do', 'Do♯', 'Re', 'Mi♭', 'Mi', 'Fa', 'Fa♯', 'Sol', 'Sol♯', 'La', 'Si♭', 'Si'];
export function toNote(hz: number, a4 = 440) {
  const m = 69 + 12 * Math.log2(hz / a4),
    midi = Math.round(m);
  return {
    midi,
    cents: (m - midi) * 100,
    name: NOTES[((midi % 12) + 12) % 12],
    octave: Math.floor(midi / 12) - 1,
  };
}
export const toHz = (midi: number, a4 = 440) => a4 * 2 ** ((midi - 69) / 12);
