import { restful } from './rest';
import createStretch, { type StretchNode } from 'signalsmith-stretch';
import stretchUrl from '../../node_modules/signalsmith-stretch/SignalsmithStretch.mjs?url';
import { SmoothClock } from '../core/time';
import { breath, sleepy } from './breath';
import { out } from './out';

createStretch.moduleUrl = new URL(stretchUrl, document.baseURI).href;

/** One run over a stretch of the recording: a count-in and then music from `from` to `to` (seconds of the recording) */
export interface PassPlan {
  from: number;
  to: number;
  /** the speed asked for; at 1 the recording is played as it is */ rate: number;
  count: number[];
  accents: number;
  countLength: number;
  tail: number;
  clicks: { at: number; strong: boolean; /** between two beats */ soft?: boolean }[];
  /** It does not begin: it goes on from the pass before without a seam. `on`: the recording simply continues. `link`: the band goes through what is recorded
   *  `at` seconds later, until the second `until`, and from there on it is where it should be. */ join?:
    'on' | { at: number; until: number };
}
/** A piece of a track: from the second `at` of the recording, at `a` of the clock, until it begins to fade at `b` and is gone at `c` */
interface Stretch {
  a: number;
  b: number;
  c: number;
  at: number;
  /** seconds to come in */ up: number;
  /** from nothing, and not from what was already sounding */ zero: boolean;
}
interface Pass extends PassPlan {
  n: number;
  /** seconds of the recording in each second: the speed, but for a hair if the music is tuned to another A */ pace: number;
  start: number;
  play: number;
  end: number;
  nodes: AudioScheduledSourceNode[];
  /** the tracks at their own speed, to take one away when another goes on in its place */ voices: {
    gain: GainNode;
    of: GainNode;
    node: AudioScheduledSourceNode;
  }[];
  next: number;
}
interface Order {
  output: number;
  active: boolean;
  input?: number;
  rate?: number;
  semitones?: number;
}
export interface Where {
  state: 'count' | 'play' | 'done';
  media: number;
  pass: number;
  /** seconds of the recording in each second */ rate: number;
  /** the speed asked for */ speed: number;
  beat: number;
  /** while it is counted in: seconds until the first note */ ahead?: number;
}

const EDGE = 0.07; // sampled notes start sounding a little before their beat
/** One pass goes on as another this long before the bar (seconds of the recording: BEFORE, in tools/bt/orchestra.py), and how long they are crossed */
const JOIN = 0.2,
  CROSS = 0.06;
/** The ticks are ordered this long before they sound (s): while a slow device is busy drawing, or the app is not in sight, nobody orders any, and
 *  one that is ordered late is lost or falls out of time. All of them at once would be hundreds of nodes in a long work. */
const AHEAD = 4;

/** One track through a time-stretcher. There is one for the whole session, and what it is asked to do goes in a queue. */
class Slow {
  private node: Promise<StretchNode> | null = null;
  private ready: StretchNode | null = null;
  private filled: Promise<void> | null = null;
  private filling: Promise<unknown> = Promise.resolve();
  private gen = 0;
  private orders: Order[] = [];
  private pending: Order | null = null;
  /** It works all the time that it is plugged in, even with nothing to do: only once there is */ private plugged = false;
  constructor(
    private ctx: AudioContext,
    private to: AudioNode,
    private channels: number,
  ) {}
  /** It needs its own copy of the audio, so it only happens when a speed other than the written one is in sight */
  fill(b: AudioBuffer, length: number): Promise<void> {
    if (this.filled) return this.filled;
    const gen = this.gen;
    this.filled = this.queue(async () => {
      const node = await (this.node ??= this.make());
      await node.dropBuffers();
      if (gen !== this.gen) return;
      const own = Array.from({ length: this.channels }, (_, i) => {
        const y = new Float32Array(length),
          x = b.getChannelData(Math.min(i, b.numberOfChannels - 1));
        y.set(x.subarray(0, length));
        return y;
      });
      await node.addBuffers(
        own,
        own.map((y) => y.buffer),
      ); // all in one piece (it breaks where two meet), and handed over, not copied
      if (gen === this.gen) this.ready = node;
    });
    this.filled.catch(() => {
      if (gen === this.gen) this.filled = null;
    });
    return this.filled;
  }
  private queue<T>(job: () => Promise<T>): Promise<T> {
    const p = this.filling.then(job);
    this.filling = p.catch(() => {});
    return p;
  }
  private async make() {
    try {
      const node = await createStretch(this.ctx, {
        numberOfInputs: 1,
        numberOfOutputs: 1,
        outputChannelCount: [this.channels],
      });
      return node;
    } catch (x) {
      this.node = null;
      throw x;
    }
  }
  get able() {
    return !!this.ready;
  }
  play(from: number, to: number, input: number, rate: number, semitones: number) {
    if (this.ready && !this.plugged) {
      this.ready.connect(this.to);
      this.plugged = true;
    }
    const stop = this.orders.at(-1) ?? this.pending;
    if (stop && !stop.active && stop.output > from - 0.2) {
      this.orders = this.orders.filter((o) => o !== stop);
      this.pending = null;
    } // no gap: go straight on
    this.orders.push({ output: from, active: true, input, rate, semitones }, { output: to, active: false });
    this.obey();
  }
  /** What was about to stop goes on until later */
  extend(to: number) {
    this.orders = this.orders.filter((o) => o.active);
    this.pending = null;
    this.orders.push({ output: to, active: false });
    this.obey();
  }
  /** The stretcher only remembers one future order: a new one replaces whatever was still to come. So they are handed over one by one,
   *  and only once the previous one is well under way: in the very instant it begins, the next one would still wipe it out and the whole pass would be silent. */
  obey() {
    if (this.pending && this.pending.output > this.ctx.currentTime - 0.08) return;
    this.pending = this.orders.shift() ?? null;
    if (this.pending) void this.ready?.schedule(this.pending);
  }
  stop(sounding: boolean) {
    this.orders = [];
    this.pending = null;
    if (sounding) void this.ready?.schedule({ output: this.ctx.currentTime, active: false });
  }
  /** Gives the memory back */
  free() {
    this.gen++;
    if (this.plugged) this.ready?.disconnect();
    this.plugged = false;
    this.ready = null;
    const had = this.filled;
    this.filled = null;
    if (had)
      void this.queue(async () => {
        await (await this.node)?.dropBuffers();
      }).catch(() => {});
  }
}

/**
 * Plays backing and solo from a single clock. At normal speed the recording is played untouched;
 * at any other speed each goes through a time-stretcher and both get the same orders for the same instants, so they cannot drift apart. The solo may join later.
 */
export class Engine {
  ctx: AudioContext;
  private bandGain: GainNode;
  private soloGain: GainNode;
  private clickGain: GainNode;
  private out: GainNode;
  private backing: AudioBuffer | null = null;
  private solo: AudioBuffer | null = null;
  private length = 0;
  private bandSlow: Slow;
  private soloSlow: Slow;
  private passes: Pass[] = [];
  private plan: ((n: number) => PassPlan | null) | null = null;
  private timer = 0;
  private n = 0;
  private slow = false;
  private clock = new SmoothClock();
  private exhausted = false;
  private gen = 0;
  /** When each pass sounded, in seconds of the audio clock */ log: {
    n: number;
    start: number;
    play: number;
    from: number;
    to: number;
    rate: number;
    speed: number;
    /** the pass before went on in this one */ on?: boolean;
  }[] = [];
  /**
   * The concert A that is wanted, against the 440 Hz of the recordings. At normal speed the recording runs a hair faster (0.5 % at 442),
   * which nobody hears and leaves its sound alone; the clock knows it. At other speeds the stretcher moves the pitch. From the next start.
   */
  tuning = 1;
  playing = false;
  delay: number | null = null;
  /** while it plays, a speaker that falls asleep is kept awake */ private quiet: (() => void) | null = null;
  private hushing = 0;
  /** when somebody last wanted sound */ private wanted = 0;
  onInterrupt: () => void = () => {};

  constructor() {
    this.ctx = restful(new AudioContext({ latencyHint: 'playback' }));
    const c = this.ctx;
    this.out = c.createGain();
    this.out.connect(out(c));
    this.bandGain = c.createGain();
    this.soloGain = c.createGain();
    this.clickGain = c.createGain();
    for (const g of [this.bandGain, this.soloGain, this.clickGain]) g.connect(this.out);
    this.bandSlow = new Slow(c, this.bandGain, 2);
    this.soloSlow = new Slow(c, this.soloGain, 1);
    c.addEventListener('statechange', () => {
      if (this.playing && c.state !== 'running') this.onInterrupt();
    });
  }

  /** Everything the app plays, mixed */
  get output(): AudioNode {
    return this.out;
  }
  /** Must be called from a tap: browsers keep audio silent until then */
  unlock() {
    this.wanted = performance.now();
    return this.ctx.state === 'running' ? Promise.resolve() : this.ctx.resume();
  }
  /** Nobody is going to need the sound for now: unless it is asked for in the meantime, it is shut. One that is open and silent clicks on some phones, and spends the battery. */
  rest(ms = 4000) {
    const { wanted } = this;
    setTimeout(() => {
      if (!this.playing && this.wanted === wanted && this.ctx.state === 'running') void this.ctx.suspend();
    }, ms);
  }
  /** Speed changes need a secure page (https or localhost) */
  get canStretch() {
    return !!this.ctx.audioWorklet;
  }

  /** A piece may come without band, without solo or, if it says how long it is, without any of them */
  async load(backing: ArrayBuffer | null, solo: ArrayBuffer | null, seconds = 0) {
    this.unload();
    const gen = this.gen; // one piece at a time: a long one takes 150 MB once decoded
    const b = backing && (await this.ctx.decodeAudioData(backing)),
      s = solo && (await this.ctx.decodeAudioData(solo)); // one after the other: decoding takes twice the memory for a moment
    if (gen === this.gen) {
      this.backing = b;
      this.solo = s;
      this.length = (b ?? s)?.duration ?? seconds;
    }
    return (b ?? s)?.duration ?? seconds;
  }
  /** A track made on the spot, in samples at the rate of `ctx`. If there is music sounding it joins in where it is. */
  async join(track: Float32Array<ArrayBuffer>, as: 'solo' | 'backing' = 'solo') {
    if (this[as]) (as === 'solo' ? this.soloSlow : this.bandSlow).free(); // it had a copy of the one before
    const gen = this.gen,
      b = this.ctx.createBuffer(1, track.length, this.ctx.sampleRate),
      slow = as === 'solo' ? this.soloSlow : this.bandSlow;
    b.copyToChannel(track, 0);
    this[as] = b;
    if (this.playing && this.slow) await slow.fill(b, this.samples);
    if (gen === this.gen && this[as] === b && this.playing)
      for (const p of this.passes) this.sound(p, b, as === 'solo' ? this.soloGain : this.bandGain, slow);
  }
  private still() {
    clearTimeout(this.hushing);
    this.quiet?.();
    this.quiet = null;
  }
  /** Gives the memory back as soon as a piece is left */
  unload() {
    this.stop();
    this.still();
    this.gen++;
    this.bandSlow.free();
    this.soloSlow.free();
    this.backing = this.solo = null;
    this.length = 0;
  }
  get duration() {
    return this.length;
  }
  private get samples() {
    return Math.ceil(this.length * this.ctx.sampleRate);
  }
  get hasBand() {
    return !!this.backing;
  }
  get hasSolo() {
    return !!this.solo;
  }

  volume(what: 'band' | 'solo' | 'click', v: number) {
    const g = { band: this.bandGain, solo: this.soloGain, click: this.clickGain }[what];
    g.gain.setTargetAtTime(v * v * (what === 'click' ? 1 : 1.25), this.ctx.currentTime, 0.03);
  }

  /** Gets the time-stretchers ready for another speed */
  async prepare() {
    await Promise.all([
      this.backing && this.bandSlow.fill(this.backing, this.samples),
      this.solo && this.soloSlow.fill(this.solo, this.samples),
    ]);
  }

  /** `plan(n)` describes the n-th pass, or null when there are no more */
  async start(plan: (n: number) => PassPlan | null, stretch: boolean, wait = 0) {
    this.stop();
    if (!this.length) return;
    await this.unlock();
    const first = plan(0);
    if (!first) return;
    this.slow = stretch;
    if (stretch) await this.prepare();
    this.plan = plan;
    this.n = 0;
    this.exhausted = false;
    this.log = [];
    this.playing = true;
    this.clock.reset();
    clearTimeout(this.hushing);
    // One that was asleep takes a moment to wake up, and would eat the first knock
    const woken = !this.quiet && sleepy();
    if (woken) this.quiet = breath(this.ctx);
    this.add(this.ctx.currentTime + 0.22 + (woken ? 0.3 : 0) + wait);
    this.timer = window.setInterval(() => this.pump(), 60);
    this.pump();
  }

  private add(at: number) {
    const p = this.plan?.(this.n);
    if (!p || !this.length) {
      this.exhausted = true;
      return;
    }
    if (p.rate !== 1 && ((this.backing && !this.bandSlow.able) || (this.solo && !this.soloSlow.able)))
      throw new Error('The change of speed is not ready');
    const play = at + p.countLength,
      pace = p.rate === 1 ? this.tuning : p.rate,
      len = (p.to - p.from) / pace;
    const x: Pass = {
      ...p,
      pace,
      n: this.n++,
      start: at,
      play,
      end: play + len,
      nodes: [],
      voices: [],
      next: 0,
    };
    if (p.join) this.leave(p, at, pace);
    if (this.backing) this.sound(x, this.backing, this.bandGain, this.bandSlow);
    if (this.solo) this.sound(x, this.solo, this.soloGain, this.soloSlow);
    p.count.forEach((c, k) => this.tick(at + c, k % p.accents === 0, 1.4));
    this.passes.push(x);
    this.log.push({
      n: x.n,
      start: at,
      play,
      from: p.from,
      to: p.to,
      rate: pace,
      speed: p.rate,
      ...(p.join === 'on' ? { on: true } : {}),
    });
  }
  /** The pass before makes room for the one that goes on from it */
  private leave(next: PassPlan, at: number, pace: number) {
    for (const { gain, of, node } of this.passes.at(-1)?.voices ?? []) {
      const crossed = next.join === 'on' || of === this.bandGain,
        t = Math.max(this.ctx.currentTime, crossed ? at - JOIN / pace : at - CROSS);
      gain.gain.cancelScheduledValues(t);
      gain.gain.setValueAtTime(1, t);
      gain.gain.linearRampToValueAtTime(0, t + CROSS);
      node.stop(t + CROSS + 0.02);
    }
  }
  private stretches(p: Pass, g: GainNode): Stretch[] {
    const end = { b: p.end, c: p.end + p.tail },
      j = typeof p.join === 'object' && g === this.bandGain ? p.join : null;
    if (j) {
      const u = p.play + (j.until - JOIN - p.from) / p.pace;
      return [
        {
          a: p.play - JOIN / p.pace,
          b: u,
          c: u + CROSS,
          at: p.from - JOIN + j.at,
          up: CROSS,
          zero: true,
        },
        { a: u, ...end, at: j.until - JOIN, up: CROSS, zero: true },
      ];
    }
    const pre = p.join === 'on' ? JOIN : Math.min(EDGE, p.from),
      at = p.from - pre;
    return [
      {
        a: p.play - pre / p.pace,
        ...end,
        at,
        up: p.join === 'on' ? CROSS : 0.03,
        zero: p.join === 'on' || at > 0.7,
      },
    ];
  }

  /** One track along one pass, from its beginning or, if that is gone, from a moment from now */
  private sound(p: Pass, buf: AudioBuffer, g: GainNode, slow: Slow) {
    // The stretcher only has to go on where it was
    if (p.rate !== 1 && p.join === 'on' && this.passes.length) return slow.extend(p.end + p.tail);
    for (const x of this.stretches(p, g)) {
      const t = Math.max(x.a, this.ctx.currentTime + (p.rate === 1 ? 0.03 : 0.3)),
        at = x.at + (t - x.a) * p.pace;
      if (t > x.c - 0.05) continue;
      if (p.rate !== 1) {
        slow.play(t, x.c, at, p.rate, 12 * Math.log2(this.tuning));
        continue;
      }
      const s = this.ctx.createBufferSource(),
        e = this.ctx.createGain();
      s.buffer = buf;
      s.playbackRate.value = p.pace;
      s.connect(e).connect(g);
      e.gain.setValueAtTime(x.zero || at > 0.7 ? 0 : 1, t);
      e.gain.linearRampToValueAtTime(1, t + x.up);
      if (t + x.up < x.b) e.gain.setValueAtTime(1, x.b);
      e.gain.linearRampToValueAtTime(0, x.c);
      s.start(t, at);
      s.stop(x.c + 0.01);
      p.nodes.push(s);
      if (x.b === p.end) p.voices.push({ gain: e, of: g, node: s });
    }
  }

  /** Plays what the player played instead of the piece, and `where()` goes through the score with it.
   *  `at`: the second of the take where the moment `from` of the recording is heard. */
  replay(
    take: AudioBuffer,
    at: number,
    run: { from: number; to: number; rate: number; speed: number },
    level = 1,
  ) {
    this.stop();
    this.log = [];
    this.playing = true;
    this.exhausted = true;
    this.clock.reset();
    const lead = Math.min(0.3, Math.max(0, at)),
      start = this.ctx.currentTime + 0.2,
      play = start + lead,
      end = play + (run.to - run.from) / run.rate,
      s = this.ctx.createBufferSource(),
      g = this.ctx.createGain();
    s.buffer = take;
    s.connect(g).connect(this.out);
    g.gain.setValueAtTime(0, start);
    g.gain.linearRampToValueAtTime(level, start + 0.04);
    g.gain.setValueAtTime(level, end + 0.3);
    g.gain.linearRampToValueAtTime(0, end + 0.6);
    s.start(start, Math.max(0, at - lead));
    s.stop(end + 0.65);
    this.passes = [
      {
        from: run.from,
        to: run.to,
        rate: run.speed,
        pace: run.rate,
        count: [],
        accents: 1,
        countLength: lead,
        tail: 0.6,
        clicks: [],
        n: 0,
        start,
        play,
        end,
        nodes: [s],
        voices: [],
        next: 0,
      },
    ];
  }

  private pump() {
    this.bandSlow.obey();
    this.soloSlow.obey();
    const now = this.ctx.currentTime,
      last = this.passes[this.passes.length - 1];
    for (const p of this.passes) {
      while (p.next < p.clicks.length) {
        const c = p.clicks[p.next],
          t = p.play + (c.at - p.from) / p.pace;
        if (t > now + AHEAD) break;
        if (t > now + 0.02) this.tick(t, c.strong, c.soft ? 0.45 : 1, this.clickGain);
        p.next++;
      }
    }
    if (last && !this.exhausted && now > last.end - 1.2) this.add(last.end);
    while (this.passes.length > 2 && now > this.passes[0].end + 2) this.passes.shift();
  }

  private tick(at: number, strong: boolean, level = 1, to: AudioNode = this.out) {
    const c = this.ctx,
      o = c.createOscillator(),
      g = c.createGain();
    o.type = 'triangle';
    o.frequency.setValueAtTime(strong ? 1760 : 1175, at);
    g.gain.setValueAtTime(0, at);
    g.gain.linearRampToValueAtTime((strong ? 0.5 : 0.32) * level, at + 0.002);
    g.gain.exponentialRampToValueAtTime(0.0008, at + 0.07);
    o.connect(g).connect(to);
    o.start(at);
    o.stop(at + 0.09);
    this.passes[this.passes.length - 1]?.nodes.push(o);
  }

  /** Seconds between asking for a sound and hearing it: what the user set for this speaker, or what the browser says */
  get reported() {
    return this.ctx.outputLatency || this.ctx.baseLatency || 0;
  }
  get lag() {
    return this.delay ?? this.reported;
  }

  /** What is being heard right now. Smooth enough to draw with. */
  where(): Where {
    // What the browser says of the speaker also comes and goes, and is smoothed with the rest
    const t = this.clock.read(this.ctx.currentTime - this.lag, performance.now() / 1000);
    let p = this.passes[0];
    if (!p) return { state: 'done', media: 0, pass: 0, rate: 1, speed: 1, beat: -1 };
    for (const x of this.passes) if (x.start <= t) p = x;
    if (t < p.play) {
      let b = -1;
      p.count.forEach((c, i) => {
        if (p.start + c <= t) b = i;
      });
      return {
        state: 'count',
        media: p.from,
        pass: p.n,
        rate: p.pace,
        speed: p.rate,
        beat: b,
        ahead: p.play - t,
      };
    }
    const media = p.from + (t - p.play) * p.pace;
    // The last bar is not the end of the sound: what still rings is part of the piece
    if (t >= p.end + p.tail && this.exhausted && p === this.passes[this.passes.length - 1])
      return { state: 'done', media: p.to, pass: p.n, rate: p.pace, speed: p.rate, beat: -1 };
    return { state: 'play', media: Math.min(media, p.to), pass: p.n, rate: p.pace, speed: p.rate, beat: -1 };
  }
  /** Which pass was being heard at a moment of the page (`event.timeStamp`), and how many seconds after its first note: less than 0 while it is counted in */
  when(stamp: number): { pass: number; at: number } | null {
    const now = performance.now(),
      t = this.clock.read(this.ctx.currentTime - this.lag, now / 1000) + (stamp - now) / 1000;
    let p = this.passes[0];
    // Where a passage begins again at once, a touch a little before its first note is already for that one
    for (const x of this.passes) if (x.start - 0.1 <= t) p = x;
    return p ? { pass: p.n, at: t - p.play } : null;
  }
  /** Seconds from now until a moment of the recording is heard (negative if it already was) */
  until(media: number) {
    const w = this.where();
    return (media - w.media) / w.rate;
  }

  stop() {
    clearInterval(this.timer);
    const now = this.ctx.currentTime;
    clearTimeout(this.hushing);
    if (this.quiet) this.hushing = window.setTimeout(() => this.still(), 3000); // whoever stops often begins again at once
    if (this.playing) {
      const g = this.out.gain;
      g.cancelScheduledValues(now);
      g.setValueAtTime(1, now);
      g.linearRampToValueAtTime(0, now + 0.04);
      g.setValueAtTime(0, now + 0.12);
      g.linearRampToValueAtTime(1, now + 0.16);
      for (const p of this.passes)
        for (const s of p.nodes)
          try {
            s.stop(now + 0.05);
          } catch {
            /* already over */
          }
    }
    this.bandSlow.stop(this.playing);
    this.soloSlow.stop(this.playing);
    this.passes = [];
    this.playing = false;
    this.plan = null;
  }
  close() {
    this.unload();
    void this.ctx.close();
  }
}

let one: Engine | null = null;
export const engine = () => (one ??= new Engine());
/* for the automatic checks */
(window as unknown as { __app: Engine | null }).__app = null;
Object.defineProperty(window, '__app', { get: () => one });
