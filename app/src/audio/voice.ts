import type { How } from '../core/phrasing';
import { lineNotes, voiceNotes, voiceOf } from '../core/teachers';
import type { Phrased } from './line';
import type { Order } from './line.worker';

/** quarter, length in quarters, midi; if it was measured from a performance, how strongly it is played; and if the score is known, how */
export type Sung = [q: number, d: number, midi: number, v?: number, how?: How];
export interface Tone {
  midi: number;
  /** seconds in the file */ at: number;
  /** where it can go back without being noticed */ loop: number[];
  /** what the breath takes to be heard */ atk: number;
}

/*
 * The instrument that guides is never downloaded for each piece: it is played here from a few real notes that its teacher brings (nine, for the
 * flute), with the loudness each one had in the performance the factory measured (tools/bt/voice.py, which holds the same player to test with). It becomes ordinary samples: speed, loops and the ear treat it as a recording.
 */
/** Share of the work that goes in the notes; the rest is the hall */
const NOTES = 0.6;
const MARK = 0.1,
  OUT = 0.22,
  LAST = 1.5,
  WET = 0.22;
/** A little stronger on the beat, if nobody measured it */
const usual = (q: number) => 0.75 + (q % 1 < 0.01 ? 0.06 : 0);
const rest = () => new Promise<void>((ok) => setTimeout(ok));

/** Dry notes over silence. Gives way now and then, so that the page keeps moving. */
export async function mix(
  notes: Sung[],
  sec: (q: number) => number,
  rate: number,
  seconds: number,
  x: Float32Array,
  L: Tone[],
  tell: (f: number) => void = () => {},
): Promise<Float32Array<ArrayBuffer>> {
  const out = new Float32Array(Math.ceil(seconds * rate)),
    N = notes.filter((n) => n[1] > 0).sort((a, b) => a[0] - b[0]),
    last = N.reduce((m, n) => Math.max(m, sec(n[0] + n[1])), 0);
  let mark = 0,
    busy = performance.now();
  for (let i = 0; i < 0.4 * rate; i++) if (Math.abs(x[i]) > Math.abs(x[mark])) mark = i;
  for (let k = 0; k < N.length; k++) {
    const [q, d, midi, v = usual(q)] = N[k],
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

let pack: { id: string; tones: Tone[]; x: Float32Array } | null = null;
/** The notes of the instrument at hand, at the rate of the player: half a megabyte, once */
async function samples(ctx: BaseAudioContext) {
  if (pack && pack.id === `${voiceOf()}/${ctx.sampleRate}`) return pack;
  const v = await voiceNotes();
  if (!v) return null;
  const id = `${v.id}/${ctx.sampleRate}`;
  if (pack?.id !== id) pack = { id, tones: v.says, x: (await ctx.decodeAudioData(v.data)).getChannelData(0) };
  return pack;
}
/** The same, to be played as they are, without making anything. `zero`: what is added to the `at` of each note, in seconds */
export async function sampled(ctx: BaseAudioContext) {
  const s = await samples(ctx);
  if (!s) return null;
  const buffer = ctx.createBuffer(1, s.x.length, ctx.sampleRate);
  buffer.copyToChannel(s.x as Float32Array<ArrayBuffer>, 0);
  let mark = 0;
  for (let i = 0; i < 0.4 * ctx.sampleRate; i++) if (Math.abs(s.x[i]) > Math.abs(s.x[mark])) mark = i;
  return { buffer, tones: s.tones, zero: mark / ctx.sampleRate - MARK };
}

/**
 * Notes to tell a rhythm by, in seconds: each one begins at once, with its tongue, and is over before the next one, so that a note and two quavers
 * cannot be taken for each other. Without the hall, which would tie them again. */
export async function crisp(
  notes: Sung[],
  ctx: BaseAudioContext,
  seconds: number,
): Promise<Float32Array<ArrayBuffer>> {
  const rate = ctx.sampleRate,
    N = notes.map(([a, d, m], i): Sung => {
      const next = notes[i + 1]?.[0] ?? Infinity,
        air = Math.min(0.1, Math.max(0.045, d * 0.24));
      return [a, Math.max(0.05, Math.min(d, next - a) - air), m];
    });
  const s = await samples(ctx).catch(() => null);
  return s ? tongued(N, rate, seconds, s.x, s.tones) : plain(N, (q) => q, rate, seconds);
}
/** Straight into the sound of each note, a little stronger at first, and out of it at once. In seconds. */
export function tongued(
  notes: Sung[],
  rate: number,
  seconds: number,
  x: Float32Array,
  L: Tone[],
): Float32Array<ArrayBuffer> {
  const out = new Float32Array(Math.ceil(seconds * rate));
  let mark = 0;
  for (let i = 0; i < 0.4 * rate; i++) if (Math.abs(x[i]) > Math.abs(x[mark])) mark = i;
  for (const [a, d, midi] of notes) {
    const t = L.reduce((m, z) => (Math.abs(z.midi - midi) < Math.abs(m.midi - midi) ? z : m)),
      rt = 2 ** ((midi - t.midi) / 12),
      from = Math.round(a * rate),
      n = Math.min(out.length - from, Math.round(d * rate)),
      up = 0.005 * rate,
      down = Math.min(0.03 * rate, n / 3),
      zero = mark + (t.at - MARK) * rate,
      lo = t.loop[0] * rate,
      hi = t.loop[1] * rate;
    for (let i = 0, p = t.atk * rate; i < n; i++, p += rt) {
      if (p >= hi) p -= hi - lo;
      const env = Math.min(1, i / up, (n - i) / down) * (0.62 + 0.4 * Math.exp(-i / (0.05 * rate))),
        at = zero + p,
        j = at | 0;
      out[from + i] += env * (x[j] + (x[j + 1] - x[j]) * (at - j));
    }
  }
  return out;
}

/** Where music is explained or counted, a note is as long as it is written, the last one too: whoever learns to count takes the tail that closes a tune for a longer
 *  note. It is let go in a moment, as those that have a rest after them, and the hall with it. */
export function closed(x: Float32Array, rate: number, at: number, fall = 0.09) {
  const from = Math.round(at * rate),
    n = Math.round(fall * rate);
  for (let i = Math.max(0, from); i < x.length; i++) x[i] *= i < from + n ? (1 - (i - from) / n) ** 2 : 0;
}

let breath: { id: string; left: Float32Array; right: Float32Array } | null = null;
/** One line of breath (./line.ts), away from the page. null if it is not to be: without its notes, without knowing how to play them, or with
 *  several at a time */
async function line(
  notes: Sung[],
  sec: (q: number) => number,
  ctx: BaseAudioContext,
  seconds: number,
  tell: (f: number) => void,
): Promise<Float32Array<ArrayBuffer> | null> {
  if (!notes.some((n) => n[4] !== undefined)) return null;
  const N = notes.filter((n) => n[1] > 0).sort((a, b) => a[0] - b[0]);
  if (N.some((n, i) => i && n[0] - N[i - 1][0] < 0.01)) return null;
  const l = await lineNotes();
  if (!l) return null;
  const id = `${l.id}/${ctx.sampleRate}`;
  if (breath?.id !== id) {
    const b = await ctx.decodeAudioData(l.data);
    breath = { id, left: b.getChannelData(0), right: b.getChannelData(1) };
  }
  const { left, right } = breath,
    order: Order = {
      notes: N.map(([q, d, m, v = usual(q), how = '']): Phrased => [sec(q), sec(q + d), m, v, how, q]),
      seconds,
      rate: ctx.sampleRate,
      left,
      right,
      says: { tones: l.says.tones.map((t) => ({ ...t })), vibrato: [...l.says.vibrato] },
      wet: WET,
    };
  return away(new Worker(new URL('./line.worker.ts', import.meta.url), { type: 'module' }), order, tell);
}

/** Mono, at the rate of the player. `tell`: how much is done, from 0 to 1 */
export async function voice(
  notes: Sung[],
  sec: (q: number) => number,
  ctx: BaseAudioContext,
  seconds: number,
  tell: (f: number) => void = () => {},
): Promise<Float32Array<ArrayBuffer>> {
  const sung = await line(notes, sec, ctx, seconds, tell).catch(() => null);
  if (sung) return sung;
  let dry: Float32Array<ArrayBuffer>;
  try {
    const s = await samples(ctx);
    if (!s) return plain(notes, sec, ctx.sampleRate, seconds);
    dry = await mix(notes, sec, ctx.sampleRate, seconds, s.x, s.tones, (f) => tell(f * NOTES));
  } catch {
    return plain(notes, sec, ctx.sampleRate, seconds);
  }
  try {
    return await roomy(dry, ctx.sampleRate, (f) => tell(NOTES + (1 - NOTES) * f));
  } catch {
    return dry;
  }
}

/** Puts the notes in the hall, in a thread of its own. The browser can do it too, but it took five seconds for a long duet. */
const roomy = (x: Float32Array<ArrayBuffer>, rate: number, tell: (f: number) => void) =>
  // A copy: if it goes wrong, the dry notes are still here
  away(
    new Worker(new URL('./hall.worker.ts', import.meta.url), { type: 'module' }),
    { x, rate, wet: WET },
    tell,
  );
function away(w: Worker, order: unknown, tell: (f: number) => void) {
  return new Promise<Float32Array<ArrayBuffer>>((ok, no) => {
    w.onmessage = ({ data: d }) => {
      if (d.progress !== undefined) return tell(d.progress);
      w.terminate();
      ok(d.x);
    };
    w.onerror = (e) => {
      w.terminate();
      no(new Error(e.message));
    };
    w.postMessage(order);
  });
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
