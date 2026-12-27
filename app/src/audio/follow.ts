/**
 * Finds out where in the score somebody is playing, from the microphone alone and as it comes. Nothing else sounds in this mode.
 * Each frame says how well every semitone explains it (`Hearing`), and a hidden Markov model over the written notes (`Follower`) keeps the odds of being in each:
 * sounding it, silent after it, or playing something that is not written there. Pure: no page, no audio nodes, no clock but the samples.
 */
export interface Written {
  /** seconds of the recording; only their proportions matter */ t0: number;
  t1: number;
  midi: number;
  /** the first of its bar: whoever goes back or skips usually starts there */ bar?: boolean;
}
export interface Place {
  /** the note that is sounding, or the last that did; -1 before the first */ i: number;
  /** 0 to 1 */ sure: number;
  /** when it was found, in seconds of the clock of `feed` */ at: number;
  /** seconds of playing for each second of the recording, lately */ pace: number;
  /** nothing sounds: a rest, a breath, or they have stopped */ quiet: boolean;
  /** the notes among which they are being looked for, after a stop or when it is not known where they are */ zone?: [
    number,
    number,
  ];
}
const DT = 0.015,
  clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x)),
  soft = (x: number) => 1 / (1 + Math.exp(-x)),
  hz = (m: number) => 440 * 2 ** ((m - 69) / 12);

/** What one frame sounds like */
export class Hearing {
  /** 0 to 1: there is a note, and not noise, silence or the hall */ voiced = 0;
  /** 0 to 1, in the frame where a sound begins again */ attack = 0;
  /** semitones, with its fraction, corrected with the tuning of the player; 0 if there is none */ pitch = 0;
  /** semitones that the player is above the A of 440 */ tuning = 0;
  readonly hop: number;
  readonly size: number;
  private top: number;
  private low: number;
  private W: number;
  private d: Float32Array;
  private peaks: { m: number; h: number }[] = [];
  private env: number[] = [];
  private now = -90;
  private floor = -60;
  private loud = -80; // some microphones hear very little: it is learnt from the first notes
  /** 0 to 1: how much what has sounded lately is like somebody talking */ chat = 0;
  private last = 0;
  private said = 0;
  private clear = 0;
  private tx = 0;
  private ty = 0;
  private sr: number;
  private lo: number;
  private hi: number;
  constructor(sr: number, lo: number, hi: number) {
    this.sr = sr;
    this.lo = lo;
    this.hi = hi;
    this.hop = Math.round(sr * DT);
    this.top = Math.ceil(sr / Math.min(110, hz(lo - 2))) + 2; // down to a voice, to know it for what it is
    this.low = Math.max(2, Math.floor(sr / hz(hi + 4)) - 1);
    this.W = Math.round(sr * 0.03) + 8;
    this.size = this.W + this.top;
    this.d = new Float32Array(this.top + 1);
  }
  /** `x` holds the last `size` samples, ending at `end` */
  read(x: Float32Array, end: number) {
    this.level(x, end);
    this.period(x, end);
  }
  private level(x: Float32Array, end: number) {
    const n = Math.round(this.sr * 0.005);
    for (let b = Math.round(this.hop / n) - 1; b >= 0; b--) {
      let s = 0;
      for (let i = end - (b + 1) * n; i < end - b * n; i++) s += x[i] * x[i];
      this.env.push(s / n + 1e-10);
    }
    if (this.env.length > 24) this.env.splice(0, this.env.length - 24);
    const e = this.env,
      at = (k: number) =>
        10 * Math.log10((e[e.length - 1 - k] + e[e.length - 2 - k] + e[e.length - 3 - k]) / 3);
    if (e.length < 24) return;
    const now = at(0);
    let least = now;
    for (let k = 3; k < 17; k++) least = Math.min(least, at(k));
    // How sure it is that a sound has begun, handed out as it grows: what was said of the same rise is not said twice
    const up = now - Math.max(least, this.floor + 3),
      p = now > this.loud - 22 ? soft((up - 6) / 0.8) : 0;
    this.attack = p > this.said ? (p - this.said) / (1 - this.said) : 0;
    this.said = p > this.said ? p : up < 2 ? 0 : this.said;
    // The noise of the room, and how strong the player is
    this.floor += now < this.floor ? (now - this.floor) * 0.2 : this.clear < 0.5 ? 0.05 : 0.002;
    if (this.voiced > 0.7) this.loud += (now - this.loud) * (now > this.loud ? 0.1 : 0.01);
    this.now = now;
  }
  private period(x: Float32Array, e: number) {
    const { W, top, d, low } = this;
    // Always with the last samples there are, whatever the period: a high note is not to wait for the low ones
    let m = 0;
    for (let i = e - W; i < e; i++) m += x[i] * x[i];
    let tail = m;
    for (let k = 0; k <= top; k++) {
      if (k) tail += x[e - W - k] ** 2 - x[e - k] ** 2;
      let r = 0;
      for (let i = e - W; i < e; i++) r += x[i] * x[i - k];
      d[k] = (2 * r) / (m + tail + 1e-9);
    }
    const peaks = (this.peaks = [] as { m: number; h: number }[]);
    let best = 0;
    for (let k = low; k < top; k++)
      if (d[k] > 0.2 && d[k] >= d[k - 1] && d[k] > d[k + 1]) {
        const s = (d[k - 1] - d[k + 1]) / (2 * (d[k - 1] - 2 * d[k] + d[k + 1]) || 1),
          h = d[k] - ((d[k - 1] - d[k + 1]) * s) / 4;
        peaks.push({ m: 69 + 12 * Math.log2(this.sr / (k + s) / 440), h });
        best = Math.max(best, h);
      }
    const first = peaks.find((p) => p.h > best * 0.9);
    // The peaks at twice and three times the period are the same note, not others below it
    const h = peaks.map((p) => {
      const same = peaks.some((o) => {
        const n = 2 ** ((o.m - p.m) / 12);
        return n > 1.5 && Math.abs(n - Math.round(n)) < 0.05 * n && o.h > p.h * 0.85;
      });
      return Math.exp(9 * (p.h - best)) * (same ? 0.06 : 1);
    });
    peaks.forEach((p, i) => (p.h = h[i]));
    this.clear = best;
    this.voiced = first
      ? soft((best - 0.62) / 0.05) *
        soft((this.now - this.floor - 9) / 1.5) *
        soft((this.now - this.loud + 27) / 2)
      : 0;
    if (first && this.voiced > 0.9 && best > 0.85) {
      const u = 2 * Math.PI * first.m;
      this.tx += (Math.cos(u) - this.tx) * 0.006;
      this.ty += (Math.sin(u) - this.ty) * 0.006;
      if (Math.hypot(this.tx, this.ty) > 0.12) this.tuning = Math.atan2(this.ty, this.tx) / (2 * Math.PI);
    }
    this.pitch = first ? first.m - this.tuning : 0;
    // A voice slides all the time, and most of it is below the notes; a note moves only when it comes and when it goes
    if (this.voiced > 0.5) {
      const slides = Math.abs(this.pitch - this.last) > 0.25;
      this.chat += ((this.inside ? (slides ? F.slides : 0) : 1) - this.chat) * F.quick;
      this.last = this.pitch;
    }
  }
  /** 0 to 1: how well this semitone explains the frame */
  match(midi: number) {
    let v = 0;
    for (const p of this.peaks) {
      const c = Math.abs(p.m - this.tuning - midi),
        g = c < 0.35 ? 1 : c < 1 ? Math.exp(-(((c - 0.35) / 0.2) ** 2) / 2) : 0;
      if (g * p.h > v) v = g * p.h;
    }
    return v;
  }
  /** Within what this piece asks for */
  get inside() {
    return this.pitch > this.lo - 4 && this.pitch < this.hi + 4;
  }
}

/** The numbers of the model: chances for each frame, or for each change of note */
export const F = {
  gap: 0.03, // from a note to silence
  slip: 0.03, // the note that comes is another
  extra: 0.001, // something after the note that is not written
  skip: 0.02,
  jumpSound: 2e-5, // to anywhere else
  jumpGap: 1e-3,
  jumpOdd: 2e-4,
  odd: 0.04, // that a wrong sound changes into another
  deaf: 0.2, // the same note again, and its attack was not heard
  tongue: 60,
  close: 0.2, // the share of the notes around, for the mark to move among them
  sure: 0.9, // and that of a place far away
  long: 0.5, // seconds knowing that it is not here, to go to the likeliest place
  back: 4, // bars that somebody may go back, to repeat them
  ahead: 2, // or skip. Whoever goes farther says so with a finger: a mistake may look like any other place
  drift: 3, // and some more ahead while it is not known where they are, as they go on playing
  stop: 0.5, // seconds of silence, besides what is written, after which they may begin again farther back,
  again: 5, // and those of playing that there are to find out where
  chat: 0.35, // from here on, what sounds is taken for a voice
  slides: 0.3,
  quick: 0.02,
  start: 0.08, // from silence to the next note
  rest: 0.6, // seconds of silence after which nothing changes until something sounds
  power: 0.6, // frames are not independent witnesses
};

export class Follower {
  readonly ear: Hearing;
  private n: number;
  /** odds of sounding, silent after it, and something else in its place; the note `i` is at `i + 1` */
  private S: Float64Array;
  private G: Float64Array;
  private X: Float64Array;
  private s2: Float64Array;
  private g2: Float64Array;
  private x2: Float64Array;
  private age: Float64Array;
  private stays: Float64Array;
  private calm = 0;
  /** seconds of playing left to find where somebody begins again after a stop */ private again = 0;
  private lost = 0;
  private long: Float64Array;
  private pitches: number[];
  private kind: Int16Array;
  private like: Float64Array;
  private bars: Float64Array;
  private turn: Int32Array;
  /** where each bar begins, and in which one each note is */ private heads: number[] = [];
  private bar: Int32Array;
  private buf: Float32Array;
  private fill = 0;
  private held = 0;
  private steady = 0;
  private lastPitch = 0;
  private hp = [0, 0, 0, 0];
  private hc: number[];
  private time = 0;
  private pace = 1.1;
  place: Place = { i: -1, sure: 1, at: 0, pace: 1.1, quiet: true };

  private notes: Written[];
  private sr: number;
  constructor(notes: Written[], sr: number) {
    this.notes = notes;
    this.sr = sr;
    const n = (this.n = notes.length + 1),
      m = notes.map((x) => x.midi),
      lo = Math.min(...m),
      hi = Math.max(...m);
    this.ear = new Hearing(sr, lo, hi);
    this.pitches = [...new Set(m)].sort((a, b) => a - b);
    this.kind = Int16Array.from({ length: n }, (_, i) => (i ? this.pitches.indexOf(m[i - 1]) : -1));
    this.like = new Float64Array(this.pitches.length);
    [this.S, this.G, this.X, this.s2, this.g2, this.x2, this.age, this.stays] = Array.from(
      { length: 8 },
      () => new Float64Array(n),
    );
    this.long = Float64Array.from({ length: n }, (_, i) =>
      i ? Math.max(0.05, (notes[i]?.t0 ?? notes[i - 1].t1) - notes[i - 1].t0) : 1,
    );
    this.bars = Float64Array.from({ length: n }, (_, i) =>
      !i ? 0 : notes[i - 1].bar ? 1 : i > 1 && notes[i - 1].t0 - notes[i - 2].t1 > 0.1 ? 0.6 : 0.08,
    );
    // Where a run of the same note ends: whoever does not tongue them clearly is found again there
    this.turn = new Int32Array(n);
    for (let i = n - 1; i > 0; i--)
      this.turn[i] = i + 1 < n && this.kind[i + 1] === this.kind[i] ? this.turn[i + 1] : i + 1;
    this.bar = Int32Array.from({ length: n }, (_, i) => {
      if (i < 2 || notes[i - 1].bar) this.heads.push(i);
      return this.heads.length - 1;
    });
    this.buf = new Float32Array(this.ear.size + this.ear.hop);
    const w = Math.tan((Math.PI * hz(lo) * 0.6) / sr),
      q = 1 / (1 + Math.SQRT2 * w + w * w);
    this.hc = [q, 2 * (w * w - 1) * q, (1 - Math.SQRT2 * w + w * w) * q];
    this.go(0);
  }
  /** The player says which note they are going to start with */
  go(i: number) {
    this.S.fill(0);
    this.G.fill(0);
    this.X.fill(0);
    i = clamp(i, 0, this.n - 1);
    this.G[i] = 1;
    this.lost = 0;
    this.place = { i: i - 1, sure: 1, at: this.time, pace: this.pace, quiet: true };
  }
  /** From where to where the player may be, without having said so */
  private around(now: number): [number, number] {
    const { bar, heads, n } = this,
      b = bar[now],
      // Without bars, some lines of music
      few = heads.length < 4;
    let on = 0;
    if (this.lost && !few) {
      const t = this.notes[Math.max(0, now - 1)].t0 + this.lost / this.pace;
      while (
        on < F.drift &&
        b + on + 1 < heads.length &&
        this.notes[Math.max(0, heads[b + on + 1] - 1)].t0 < t
      )
        on++;
    }
    return few
      ? [Math.max(0, now - 24), Math.min(n - 1, now + 12)]
      : [this.again ? 0 : heads[Math.max(0, b - F.back)], (heads[b + F.ahead + on + 1] ?? n) - 1];
  }
  /** More sound, as it comes; `at`: the moment of its first sample. Returns where the player is, if it has changed or they have gone quiet. */
  feed(x: ArrayLike<number>, at: number): Place | null {
    const was = this.place,
      { buf, ear, hc, hp } = this,
      size = buf.length;
    for (let k = 0; k < x.length; k++) {
      // What is below the lowest note is not the player
      const v = x[k],
        y = hc[0] * (v - 2 * hp[0] + hp[1]) - hc[1] * hp[2] - hc[2] * hp[3];
      hp[1] = hp[0];
      hp[0] = v;
      hp[3] = hp[2];
      hp[2] = y;
      buf[this.fill++] = y;
      if (this.fill === size) {
        this.time = at + (k + 1) / this.sr;
        ear.read(buf, size);
        this.step();
        buf.copyWithin(0, ear.hop);
        this.fill = size - ear.hop;
      }
    }
    return this.place === was ? null : this.place;
  }
  private step() {
    const { ear, n, S, G, X, s2, g2, x2, age, stays, long, kind, like, bars, turn } = this,
      v = ear.voiced * (ear.inside ? 1 : 0.15) * (1 - 0.95 * soft((ear.chat - F.chat) / 0.04)),
      A = ear.attack,
      now = this.place.i + 1;
    // Something that is not written explains any note, but has to be surprised again at each new one
    let odd = 1;
    if (v > 0.5) {
      this.steady = Math.abs(ear.pitch - this.lastPitch) < 0.5 ? this.steady + 1 : 0;
      this.lastPitch = ear.pitch;
      if (this.steady === 1 && Math.abs(ear.pitch - this.held) > 0.6) {
        this.held = ear.pitch;
        odd = F.odd;
      }
    }
    this.calm = v < 0.3 ? this.calm + DT : 0;
    const said = now ? (this.notes[now]?.t0 ?? 0) - this.notes[now - 1].t1 : 0;
    if (this.calm > F.stop + Math.max(0, said) * this.pace) this.again = F.again;
    else if (v > 0.5) this.again = Math.max(0, this.again - DT);
    // Silence says nothing new, however long it is: without this the odds would go on by themselves, a note every few seconds
    if (this.calm > F.rest && v < 0.1) return this.hush();
    const P = F.power;
    for (let k = 0; k < like.length; k++)
      like[k] = (v * ear.match(this.pitches[k]) + (1 - v) * 0.12 + 0.004) ** P;
    const eG = (1 - v + v * 0.02) ** P,
      eX = (v * 0.75 + (1 - v) * 0.1) ** P * odd;
    s2.fill(0);
    g2.fill(0);
    x2.fill(0);
    let far = 0;
    const jumpGap = F.jumpGap * (this.calm > 0.4 ? 3 : 1);
    for (let i = 0; i < n; i++) {
      const s = S[i],
        g = G[i],
        x = X[i],
        same = i + 1 < n && kind[i + 1] === kind[i];
      stays[i] = 0;
      if (s > 1e-12) {
        const D = long[i] * this.pace,
          u = age[i] / D,
          a = A * soft((age[i] - 0.075) / 0.008), // the rise that began this note does not begin another
          when = u < 0.3 ? 0.15 : u < 0.8 ? 0.15 + (u - 0.3) * 1.9 : 1.1;
        let h = i + 1 >= n ? 0 : clamp((DT / D) * when * 1.5, 0.01, 0.35) * (0.7 + 1.3 * a);
        if (same) {
          // Only the attack tells it from the one before; when it is not heard, only the time it should last
          const l = u < 1.7 ? F.deaf + F.tongue * a : F.deaf * 0.1 + F.tongue * a;
          h = clamp((DT / D) * when * 1.5, 0.002, 0.35);
          h = (h * l) / (1 - h + h * l);
        }
        const j = s * F.jumpSound,
          gap = s * F.gap,
          extra = s * F.extra;
        far += j;
        g2[i] += gap;
        x2[i] += extra;
        let rest = s - j - gap - extra;
        if (h) {
          const go = rest * h;
          rest -= go;
          s2[i + 1] += go * (1 - F.slip - F.skip * 1.4);
          x2[i + 1] += go * F.slip;
          if (i + 2 < n) s2[i + 2] += go * F.skip;
          if (i + 3 < n) s2[i + 3] += go * F.skip * 0.4;
          if (same && turn[i] < n) {
            const k = rest * 0.0015;
            s2[turn[i]] += k;
            rest -= k;
          }
        }
        s2[i] += rest;
        stays[i] = rest;
      }
      // At the last note what would go on is lost, and does not stay: if it did, every silence would end there
      if (g > 1e-12) {
        const j = g * jumpGap,
          next = g * F.start,
          back = g * (same ? 0.002 : 0.006),
          bad = g * 0.003,
          skip = g * 0.002;
        far += j;
        s2[i] += back;
        if (i + 1 < n) {
          s2[i + 1] += next;
          x2[i + 1] += bad;
        }
        if (i + 2 < n) s2[i + 2] += skip;
        g2[i] += g - j - next - back - bad - skip;
      }
      if (x > 1e-12) {
        const j = x * F.jumpOdd,
          next = x * 0.06,
          back = x * 0.03,
          skip = x * 0.008,
          bad = x * 0.006,
          gap = x * F.gap;
        far += j;
        s2[i] += back;
        if (i + 1 < n) {
          s2[i + 1] += next;
          x2[i + 1] += bad;
        }
        if (i + 2 < n) s2[i + 2] += skip;
        g2[i] += gap;
        x2[i] += x - j - next - back - skip - bad - gap;
      }
    }
    // To another place: not far, and at the start of a bar rather than anywhere
    const [from, to] = this.around(now);
    const near = (i: number) => {
      const b = i - now;
      return bars[i] * (0.02 + (b < 0 ? Math.exp(b / 40) : 0.35 * Math.exp(-b / 40)));
    };
    let w = 0;
    for (let i = Math.max(1, from); i <= to; i++) w += near(i);
    if (w) for (let i = Math.max(1, from); i <= to; i++) s2[i] += (far * near(i)) / w;
    let sum = 0;
    for (let i = 0; i < n; i++) {
      age[i] = s2[i] > 1e-12 ? (stays[i] / s2[i]) * (age[i] + DT) : 0;
      S[i] = i ? s2[i] * like[kind[i]] : 0;
      G[i] = g2[i] * eG;
      X[i] = i ? x2[i] * eX : 0;
      sum += S[i] + G[i] + X[i];
    }
    for (let i = 0; i < n; i++) {
      S[i] /= sum;
      G[i] /= sum;
      X[i] /= sum;
    }
    this.decide(now);
  }
  private hush() {
    this.still(true);
  }
  /** The same note, but it may have gone quiet, or be looking for them */
  private still(quiet: boolean) {
    const p = this.place,
      look = this.again > 0 || this.lost > F.long,
      [a, b] = look ? this.around(p.i + 1) : [0, 0],
      zone: Place['zone'] = look ? [Math.max(0, a - 1), Math.max(0, b - 1)] : undefined;
    if (quiet !== p.quiet || zone?.[0] !== p.zone?.[0] || zone?.[1] !== p.zone?.[1])
      this.place = { ...p, quiet, zone };
  }
  private decide(now: number) {
    const { n, S, G, X } = this,
      odds = (i: number) => S[i] + G[i] + X[i];
    let b = now,
      most = 0,
      close = 0;
    // First among the notes around, whatever may be thought of others far away; those have to be sure by themselves
    const a = Math.max(0, now - 2),
      z = Math.min(n - 1, now + 6);
    for (let i = a; i <= z; i++) {
      const v = odds(i);
      close += v;
      if (v > most) {
        most = v;
        b = i;
      }
    }
    if (b === now || close < F.close || most < (b > now && b < now + 3 ? 0.5 : 0.7) * close) b = now;
    const [from, to] = this.around(now);
    let f = from;
    for (let i = from; i <= to; i++) if (odds(i) > odds(f)) f = i;
    // The same verse may be written in several places, and then none is ever sure: it is enough that it is not here
    this.lost = close < 0.1 ? this.lost + DT : 0;
    const sure = this.lost > F.long * 3 ? 0.35 : this.lost > F.long ? 0.5 : F.sure;
    if ((f < a || f > z) && odds(f) + (f ? odds(f - 1) : 0) + (f + 1 < n ? odds(f + 1) : 0) > sure) b = f;
    most = odds(b);
    this.place.sure = most;
    if (b === now) {
      return this.still(this.calm > 0.12);
    }
    const by = b - now;
    const was = this.place,
      N = this.notes;
    if (by === 1 && now > 0) {
      const r = (this.time - was.at) / Math.max(0.05, N[b - 1].t0 - N[now - 1].t0) / this.pace;
      if (r > 0.4 && r < 2.5) this.pace = clamp(this.pace * r ** 0.25, 0.4, 4);
    }
    this.place = { i: b - 1, sure: most, at: this.time, pace: this.pace, quiet: false };
  }
}
