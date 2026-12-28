/**
 * Says, as they sound, which of the notes that are waited for has been played (the rain of notes, with the instrument). It is not a verdict on how
 * somebody plays, as `judge.ts`: it only has to answer in a moment, with the band sounding, and never take the band for the player. Pure.
 */
import { FFT, hann } from './fft';
export interface Awaited {
  /** seconds of the audio clock at which it should be heard, and until when */ t0: number;
  t1: number;
  /** what sounds */ midi: number;
}
export interface Caught {
  i: number;
  /** when it began, in seconds of the audio clock */ at: number;
  /** false: it has stopped before its end */ on: boolean;
}
const N = 1024,
  DT = 0.015,
  BANDS = 26;
/** Numbers that were tuned with tests/catch_bench.mjs */
export const C = {
  over: 2.6, // how much louder than what the band explains
  share: 0.62, // of the likeliest note around, to be the one that sounds
  low: 0.25, // which of the ratios between microphone and band is only band, from the lowest one
  floor: 2.2, // over the noise of the room
  above: 6, // the note itself, over what there is around it when nobody plays: the lone peaks of a hiss are of no note
  near: 0.24, // seconds before and after its moment
  root: 0.3, // of its second harmonic, there is at least this of the first
  rise: 1.45, // a repeated note begins again when it grows this much
  soft: 1.15, // when it is waited for again
  push: 0.12, // seconds around that
  frames: 3, // of these DT it has to last,
  few: 2, // or of these, if it is a short one
  short: 0.35, // seconds
  gone: 0.22, // seconds without it, for a long note to be over
  hold: 0.8, // what is left of the band each moment, in the room
  sure: 6, // sounds that have to be in their place, with another delay, to believe in it
  weak: 0.12, // of what the player gives as a rule
  side: 1, // of the notes a semitone or two away
};

export class Catcher {
  private hop: number;
  private mic = new Float32Array(N * 2);
  private ref = new Float32Array(N * 2);
  private fill = 0;
  private fft = new FFT(N);
  private win = hann(N);
  private X = new Float32Array(N / 2);
  private Y = new Float32Array(N / 2);
  /** the band, as long as it may still be in the room */ private band = new Float32Array(N / 2);
  /** the loudest of each stretch of eight moments; the last one is being filled */ private past: Float32Array[] =
    [new Float32Array(N / 2)];
  private turn = 0;
  private noise = new Float32Array(N / 2).fill(1);
  /** what each octave has when nobody plays */ private hiss = new Float32Array((BANDS >> 2) + 1);
  private gain = new Float32Array(BANDS).fill(0);
  /** how many of the lines of the spectrum there are in each band */ private many = new Float32Array(BANDS);
  private seen = 0;
  private of: Int16Array;
  private rest = new Float32Array(N / 2);
  private lo: number;
  private hi: number;
  private strong = 0;
  /** semitones above the A of 440 */ private tune = 0;
  private taken: Uint8Array;
  /** what is being heard of each of the notes that there are */ private sound = new Map<
    number,
    { run: number; off: number; from: number; low: number; used: boolean; told: boolean }
  >();
  private level: Float32Array;
  private first = 0;
  private down = -1;
  private lost = 0;
  /** the last sounds that began, whatever they are of */ private last: { midi: number; from: number }[] = [];
  /** how late whoever plays is, as a rule */ late = 0;
  /** what of it was found out all at once: the loudspeaker takes that much longer than the app believes */ shift = 0;
  /** what is heard now, for whoever wants to show it: a semitone, or 0 */ note = 0;
  private notes: Awaited[];
  private sr: number;
  /** the delay is not known for certain: if all goes late, it is found out */ private seeks: boolean;
  constructor(notes: Awaited[], sr: number, tuning = 0, seeks = true) {
    this.seeks = seeks;
    this.notes = notes;
    this.sr = sr;
    this.tune = tuning;
    this.hop = Math.round(sr * DT);
    const m = notes.map((x) => x.midi);
    this.lo = Math.min(...m) - 3;
    this.hi = Math.max(...m) + 3;
    this.level = new Float32Array(this.hi - this.lo + 1);
    this.taken = new Uint8Array(notes.length);
    for (const x of m)
      this.sound.set(x, { run: 0, off: 0, from: 0, low: Infinity, used: false, told: false });
    this.of = Int16Array.from({ length: N / 2 }, (_, k) =>
      Math.max(0, Math.min(BANDS - 1, Math.floor(4 * Math.log2(Math.max(1, (k * sr) / N) / 110)))),
    );
    for (let k = 4; k < N / 2; k++) this.many[this.of[k]]++;
  }
  /** More sound, as it comes: the microphone, and what the app plays. `at`: the moment of its first sample. */
  feed(mic: ArrayLike<number>, ref: ArrayLike<number>, at: number): Caught[] {
    const out: Caught[] = [];
    for (let k = 0; k < mic.length; k++) {
      this.mic[this.fill] = mic[k];
      this.ref[this.fill++] = ref[k];
      if (this.fill < N) continue;
      this.look(at + (k + 1) / this.sr, out);
      this.mic.copyWithin(0, this.hop, N);
      this.ref.copyWithin(0, this.hop, N);
      this.fill = N - this.hop;
    }
    return out;
  }
  private look(end: number, out: Caught[]) {
    const { X, Y, band, rest, noise, of, gain, past } = this,
      H = N / 2;
    this.fft.pair(this.mic, this.ref, 0, this.win, X, Y);
    // What the app has played in the last moments, wherever its delay is
    if (++this.turn % 8 === 0) {
      past.push(new Float32Array(H));
      if (past.length > 5) past.shift();
    }
    const last = past[past.length - 1];
    for (let k = 0; k < H; k++) if (Y[k] > last[k]) last[k] = Y[k];
    band.fill(0);
    for (const p of past) for (let k = 0; k < H; k++) if (p[k] > band[k]) band[k] = p[k];
    /* How much of it comes in by the microphone, in each band: the least that there is of it, since the player only adds */
    const a = new Float32Array(BANDS),
      b = new Float32Array(BANDS);
    let all = 0;
    for (let k = 4; k < H; k++) {
      a[of[k]] += X[k] * X[k];
      b[of[k]] += band[k] * band[k];
      all += band[k] * band[k];
    }
    if (all > 0.01) {
      this.seen++;
      for (let j = 0; j < BANDS; j++) {
        if (b[j] < all * 1e-5) continue;
        const r = Math.sqrt(a[j] / b[j]),
          step = Math.max(0.02, 1 / (this.seen + 1));
        // Up a little and down a lot, so that it stays at the lowest quarter
        gain[j] = !gain[j] ? r : gain[j] * (r > gain[j] ? 1 + step * C.low * 4 : 1 - step * (1 - C.low) * 4);
      }
    }
    for (let k = 1; k < H; k++) {
      noise[k] = X[k] < noise[k] ? noise[k] + (X[k] - noise[k]) * 0.2 : noise[k] * 1.0015 + 1e-7;
      rest[k] = Math.max(0, X[k] - C.over * gain[of[k]] * band[k] - C.floor * noise[k]);
    }
    for (let j = 0; j < this.hiss.length; j++) {
      let s = 0,
        n = 0;
      for (let i = 4 * j; i < Math.min(BANDS, 4 * j + 4); i++) [s, n] = [s + a[i], n + this.many[i]];
      const v = Math.sqrt(s / Math.max(1, n)),
        was = this.hiss[j];
      this.hiss[j] = !was ? v : v < was ? was + (v - was) * 0.2 : was * 1.0003;
    }
    /* How much there is of each semitone */
    const { level, lo, hi } = this,
      peaks: [number, number][] = [];
    for (let k = 3; k < H - 1; k++) {
      if (!rest[k] || X[k] < X[k - 1] || X[k] <= X[k + 1]) continue;
      const u = Math.log(X[k - 1] + 1e-9),
        v = Math.log(X[k] + 1e-9),
        w = Math.log(X[k + 1] + 1e-9),
        d = (u - w) / (2 * (u - 2 * v + w) || 1);
      peaks.push([69 + 12 * Math.log2(((k + d) * this.sr) / N / 440) - this.tune, rest[k]]);
    }
    level.fill(0);
    const W = [1, 0.5, 0.3, 0.15];
    let top = 0,
      which = 0;
    for (let m = lo; m <= hi; m++) {
      let s = 0,
        one = 0;
      for (let h = 0; h < 4; h++) {
        const want = m + 12 * Math.log2(h + 1);
        let v = 0;
        for (const [p, x] of peaks) {
          const c = Math.abs(p - want);
          if (c < 1) v = Math.max(v, x * Math.exp(-((c / 0.38) ** 2) / 2));
        }
        if (!h) {
          one = v;
          const k = Math.round((N * 440 * 2 ** ((m + this.tune - 69) / 12)) / this.sr);
          if (v < C.above * this.hiss[of[Math.min(H - 1, k)] >> 2]) break;
        }
        // With next to nothing at its own height, it is the note an octave above
        if (h === 1 && one < v * C.root) {
          s = 0;
          break;
        }
        s += W[h] * v;
      }
      level[m - lo] = s;
      if (s > top) [top, which] = [s, m];
    }
    this.note = top ? which : 0;
    if (top > this.strong) this.strong += (top - this.strong) * 0.15;
    else if (top > this.strong * 0.3) this.strong += (top - this.strong) * 0.004;
    this.match(end - N / 2 / this.sr, top, out);
  }
  private there(midi: number, top: number) {
    const { level, lo } = this,
      k = midi - lo,
      v = level[k];
    if (!(v > C.share * top && v > C.weak * this.strong)) return false;
    // The beginning of a note, and a trembling one, spill over what is beside
    return v >= C.side * Math.max(level[k - 2], level[k - 1], level[k + 1], level[k + 2]);
  }
  /** Whether that note is waited for once more about now, so that a small push of the breath is enough */
  private again(midi: number, now: number) {
    for (let i = this.first; i < this.notes.length; i++) {
      const g = this.notes[i],
        d = now - DT - g.t0 - this.late;
      if (d < -C.push) return false;
      if (d < C.push && g.midi === midi && !this.taken[i]) return true;
    }
    return false;
  }
  /**
   * A Bluetooth speaker may take half a second more than the browser says, and then nothing is where it is waited for. If the last sounds are the
   * notes of the piece but for a delay, that is what it is; and they are counted.
   */
  private seek(out: Caught[]) {
    const { last, notes } = this;
    if (!this.seeks || last.length < C.sure) return;
    const at = (d: number, near: number) =>
        last.map((s) => notes.findIndex((n) => n.midi === s.midi && Math.abs(s.from - n.t0 - d) < near)),
      many = (l: number[]) => new Set(l.filter((i) => i >= 0)).size,
      here = many(at(this.late, C.near));
    let best = 0,
      from = 0,
      to = 0;
    for (let d = -0.3; d < 1.3; d += 0.03) {
      const n = many(at(d, 0.08));
      if (n > best) [best, from, to] = [n, d, d];
      else if (n === best && d - to < 0.04) to = d;
    }
    const d = (from + to) / 2;
    if (best < C.sure || best < last.length * 0.7 || here > best / 2 || Math.abs(d - this.late) < 0.12)
      return;
    this.shift += d - this.late;
    this.late = d;
    this.first = 0;
    at(d, 0.12).forEach((i, k) => {
      if (i < 0 || this.taken[i]) return;
      this.taken[i] = 1;
      out.push({ i, at: last[k].from, on: true });
    });
    last.length = 0;
  }
  private match(now: number, top: number, out: Caught[]) {
    const { notes, taken, lo, sound } = this;
    /* Each sound is of one note only: it begins, and it may begin again without having stopped */
    for (const [midi, s] of sound) {
      const v = this.level[midi - lo];
      if (!this.there(midi, top)) {
        s.off += DT;
        if (s.off > 0.03) s.run = 0;
        continue;
      }
      s.off = 0;
      if (!s.run++) {
        s.from = now;
        s.used = s.told = false;
        s.low = Infinity;
      } else if (now - s.from > 0.09) {
        // The least since it is what it is; and from there, up
        s.low = Math.min(s.low, v);
        if (v > (this.again(midi, now) ? C.soft : C.rise) * s.low) {
          s.from = now - DT;
          s.used = s.told = false;
          s.low = Infinity;
        }
      }
      if (!s.told && s.run >= C.frames) {
        s.told = true;
        this.last.push({ midi, from: s.from });
        if (this.last.length > 9) this.last.shift();
        this.seek(out);
      }
      if (s.used || s.run < Math.min(C.few, C.frames)) continue;
      let best = -1,
        off = C.near;
      for (let i = this.first; i < notes.length; i++) {
        const d = s.from - notes[i].t0 - this.late;
        if (d < -C.near) break;
        if (taken[i] || notes[i].midi !== midi || Math.abs(d) >= off) continue;
        best = i;
        off = Math.abs(d);
      }
      if (best < 0 || (s.run < C.frames && notes[best].t1 - notes[best].t0 > C.short)) continue;
      s.used = true;
      taken[best] = 1;
      this.late += Math.max(-0.05, Math.min(0.05, (s.from - notes[best].t0 - this.late) * 0.12));
      out.push({ i: best, at: s.from, on: true });
      this.down = best;
      this.lost = 0;
    }
    while (this.first < notes.length && notes[this.first].t0 + this.late + C.near + 0.1 < now) this.first++;
    // Whether the last one is still there
    if (this.down < 0) return;
    const g = notes[this.down];
    if (now > g.t1 + this.late) this.down = -1;
    else if (this.there(g.midi, top)) this.lost = 0;
    else if ((this.lost += DT) > C.gone) {
      out.push({ i: this.down, at: now - this.lost, on: false });
      this.down = -1;
    }
  }
}
