import tones from '../assets/flute.json';
import url from '../assets/flute.mp3?url';

/** quarter, length in quarters, midi and, if it was measured from a performance, how strongly it is played */
export type Sung = [q: number, d: number, midi: number, v?: number];
export interface Tone {
  midi: number;
  /** seconds in the file */ at: number;
  /** where it can go back without being noticed */ loop: number[];
  /** what the breath takes to be heard */ atk: number;
}

/*
 * The flute that guides is never downloaded: it is played here from nine real notes, with the loudness each one had in the performance the
 * factory measured (tools/bt/voice.py, which holds the same player to test with). It becomes ordinary samples: speed, loops and the ear treat it as a recording.
 */
/** Share of the work that goes in the notes; the rest is the hall */
const NOTES = 0.6;
const MARK = 0.1,
  OUT = 0.22,
  LAST = 1.5,
  WET = 0.22;
const rest = () => new Promise<void>((ok) => setTimeout(ok));

/** Dry notes over silence. Gives way now and then, so that the page keeps moving. */
export async function mix(
  notes: Sung[],
  sec: (q: number) => number,
  rate: number,
  seconds: number,
  x: Float32Array,
  L: Tone[] = tones,
  tell: (f: number) => void = () => {},
): Promise<Float32Array<ArrayBuffer>> {
  const out = new Float32Array(Math.ceil(seconds * rate)),
    N = notes.filter((n) => n[1] > 0).sort((a, b) => a[0] - b[0]),
    last = N.reduce((m, n) => Math.max(m, sec(n[0] + n[1])), 0);
  let mark = 0,
    busy = performance.now();
  for (let i = 0; i < 0.4 * rate; i++) if (Math.abs(x[i]) > Math.abs(x[mark])) mark = i;
  for (let k = 0; k < N.length; k++) {
    const [q, d, midi, v = 0.75 + (q % 1 < 0.01 ? 0.06 : 0)] = N[k],
      nx = N[k + 1];
    let a = sec(q),
      b = sec(q + d);
    const t = L.reduce((m, z) => (Math.abs(z.midi - midi) < Math.abs(m.midi - midi) ? z : m)),
      rt = 2 ** ((midi - t.midi) / 12),
      late = t.atk / rt,
      end = b > last - 0.2;
    const skip = Math.max(
      late - 0.16,
      Math.max(0, late - 0.035) * Math.min(1, Math.max(0, (0.75 - (b - a)) / 0.4)),
    ); // fast notes are tongued: straight into the sound
    if (nx && nx[2] === midi && nx[0] - q - d < 0.01) b = a + (b - a) * 0.8; // and repeated ones, apart
    a -= late - skip;
    if (!end) b = Math.max(a + 0.07, b - late + 0.05);
    a = Math.max(0, a);
    const s = Math.round(a * rate),
      fall = end ? LAST : OUT,
      n = Math.min(out.length - s, Math.round((b - a + fall) * rate)),
      body = (b - a) * rate,
      up = 0.012 * rate,
      down = fall * rate,
      zero = mark + (t.at - MARK) * rate,
      lo = t.loop[0] * rate,
      hi = t.loop[1] * rate;
    for (let i = 0, p = skip * rt * rate; i < n; i++, p += rt) {
      if (p >= hi) p -= hi - lo;
      const u = i < body ? 0 : Math.min(1, (i - body) / down),
        env = (i < up ? i / up : 1) * (end ? Math.cos((u * Math.PI) / 2) : 1 - u) ** 2,
        at = zero + p,
        j = at | 0;
      out[s + i] += v * env * (x[j] + (x[j + 1] - x[j]) * (at - j));
    }
    if (performance.now() - busy > 12) {
      tell(k / N.length);
      await rest();
      busy = performance.now();
    }
  }
  return out;
}

/** The air of a small hall */
function hall(c: BaseAudioContext): AudioBuffer {
  const r = c.sampleRate,
    n = Math.round(2 * r),
    b = c.createBuffer(1, n, r),
    y = b.getChannelData(0);
  let seed = 7,
    lo = 0,
    hi = 0,
    sum = 0;
  const kl = 1 - Math.exp((-2 * Math.PI * 4500) / r),
    kh = 1 - Math.exp((-2 * Math.PI * 200) / r);
  for (let i = Math.round(0.022 * r); i < n; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
    lo += kl * ((seed / 2 ** 31) * Math.exp((-6.9 * i) / r / 1.7) - lo);
    hi += kh * (lo - hi);
    y[i] = lo - hi;
    sum += y[i] ** 2;
  }
  for (let i = 0; i < n; i++) y[i] /= Math.sqrt(sum);
  return b;
}

let pack: Promise<Float32Array> | null = null;
/** The nine notes, at the rate of the player. Half a megabyte, once. */
function samples(ctx: BaseAudioContext) {
  pack ??= (async () => {
    const r = await fetch(url);
    if (!r.ok) throw new Error(String(r.status));
    return (await ctx.decodeAudioData(await r.arrayBuffer())).getChannelData(0);
  })();
  pack.catch(() => {
    pack = null;
  });
  return pack;
}

/** Mono, at the rate of the player. `tell`: how much is done, from 0 to 1 */
export async function voice(
  notes: Sung[],
  sec: (q: number) => number,
  ctx: BaseAudioContext,
  seconds: number,
  tell: (f: number) => void = () => {},
): Promise<Float32Array<ArrayBuffer>> {
  let dry: Float32Array<ArrayBuffer>;
  try {
    dry = await mix(notes, sec, ctx.sampleRate, seconds, await samples(ctx), tones, (f) => tell(f * NOTES));
  } catch {
    return plain(notes, sec, ctx.sampleRate, seconds);
  }
  try {
    const c = new OfflineAudioContext(1, dry.length, ctx.sampleRate),
      b = c.createBuffer(1, dry.length, ctx.sampleRate),
      s = c.createBufferSource(),
      h = c.createConvolver(),
      g = c.createGain();
    b.copyToChannel(dry, 0);
    s.buffer = b;
    h.normalize = false;
    h.buffer = hall(c);
    g.gain.value = WET;
    s.connect(c.destination);
    s.connect(h).connect(g).connect(c.destination);
    s.start();
    if ('suspend' in c)
      for (let k = 1; k < 20; k++)
        void c
          .suspend((k / 20) * (dry.length / ctx.sampleRate))
          .then(() => {
            tell(NOTES + (1 - NOTES) * (k / 20));
            return c.resume();
          })
          .catch(() => {});
    return (await c.startRendering()).getChannelData(0);
  } catch {
    return dry;
  }
}

/** Should the real notes not be at hand: a plain, soft flute */
export function plain(
  notes: Sung[],
  sec: (q: number) => number,
  rate: number,
  seconds: number,
): Float32Array<ArrayBuffer> {
  const out = new Float32Array(Math.ceil(seconds * rate)),
    N = 2048,
    wave = new Float32Array(N + 1);
  let peak = 0;
  for (let i = 0; i <= N; i++) {
    const a = (i / N) * 2 * Math.PI;
    wave[i] = Math.sin(a) + 0.32 * Math.sin(2 * a) + 0.14 * Math.sin(3 * a) + 0.04 * Math.sin(4 * a);
  }
  for (const [q, d, midi] of notes) {
    if (d <= 0) continue;
    const a = Math.max(0, Math.round(sec(q) * rate)),
      n = Math.min(out.length - a, Math.round((sec(q + d) - sec(q)) * rate)),
      up = Math.min(n * 0.3, 0.03 * rate),
      down = Math.min(n * 0.3, 0.05 * rate),
      step = (N * 440 * 2 ** ((midi - 69) / 12)) / rate;
    for (let i = 0, p = 0; i < n; i++) {
      const t = i / rate,
        sway = Math.min(1, Math.max(0, (t - 0.25) * 2.5)) * Math.sin(2 * Math.PI * 5 * t),
        env = Math.min(1, i / up, (n - i) / down) * (0.82 + 0.18 * Math.exp(-t * 3)) * (1 + 0.06 * sway);
      const k = p | 0;
      out[a + i] += env * (wave[k] + (wave[k + 1] - wave[k]) * (p - k));
      p += step * (1 + 0.0035 * sway);
      while (p >= N) p -= N;
    }
  }
  for (const x of out) peak = Math.max(peak, Math.abs(x));
  if (peak) for (let i = 0; i < out.length; i++) out[i] *= 0.5 / peak;
  return out;
}
