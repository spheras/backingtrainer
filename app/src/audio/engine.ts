import createStretch, { type StretchNode } from 'signalsmith-stretch'
import stretchUrl from '../../node_modules/signalsmith-stretch/SignalsmithStretch.mjs?url'
import { SmoothClock } from '../core/time'

createStretch.moduleUrl = new URL(stretchUrl, document.baseURI).href

/** One run over a stretch of the recording: a count-in and then music from `from` to `to` (seconds of the recording) */
export interface PassPlan { from: number; to: number; rate: number; count: number[]; accents: number; countLength: number; tail: number; clicks: { at: number; strong: boolean }[] }
interface Pass extends PassPlan { n: number; start: number; play: number; end: number; nodes: AudioScheduledSourceNode[]; next: number }
interface Order { output: number; active: boolean; input?: number; rate?: number }
export interface Where { state: 'count' | 'play' | 'done'; media: number; pass: number; rate: number; beat: number }

const EDGE = 0.07                                  // sampled notes start sounding a little before their beat

/**
 * Plays backing and solo from a single clock. At normal speed the recording is played untouched;
 * at any other speed both go through one time-stretcher, so they can never drift apart.
 */
export class Engine {
  ctx: AudioContext
  private bandGain: GainNode; private soloGain: GainNode; private clickGain: GainNode; private out: GainNode
  private backing: AudioBuffer | null = null; private solo: AudioBuffer | null = null
  private stretch: StretchNode | null = null; private stretching: Promise<StretchNode> | null = null; private node: Promise<StretchNode> | null = null; private filling: Promise<unknown> = Promise.resolve()
  private passes: Pass[] = []; private plan: ((n: number) => PassPlan | null) | null = null; private timer = 0; private n = 0
  private clock = new SmoothClock(); private exhausted = false; private gen = 0
  private orders: Order[] = []; private pending: Order | null = null
  /** When each pass sounded, in seconds of the audio clock */ log: { n: number; start: number; play: number; from: number; to: number; rate: number }[] = []
  playing = false; delay: number | null = null
  onInterrupt: () => void = () => {}

  constructor() {
    this.ctx = new AudioContext({ latencyHint: 'playback' })
    const c = this.ctx; this.out = c.createGain(); this.out.connect(c.destination)
    this.bandGain = c.createGain(); this.soloGain = c.createGain(); this.clickGain = c.createGain()
    for (const g of [this.bandGain, this.soloGain, this.clickGain]) g.connect(this.out)
    c.addEventListener('statechange', () => { if (this.playing && c.state !== 'running') this.onInterrupt() })
  }

  /** Everything the app plays, mixed */
  get output(): AudioNode { return this.out }
  /** Must be called from a tap: browsers keep audio silent until then */
  unlock() { return this.ctx.state === 'running' ? Promise.resolve() : this.ctx.resume() }
  /** Speed changes need a secure page (https or localhost) */
  get canStretch() { return !!this.ctx.audioWorklet }

  /** Any of the two may be missing, but not both. A solo made on the spot comes as samples at the rate of `ctx`. */
  async load(backing: ArrayBuffer | null, solo: ArrayBuffer | Float32Array<ArrayBuffer> | null) {
    this.unload(); const gen = this.gen                       // one piece at a time: a long one takes 150 MB once decoded
    const made = solo instanceof Float32Array ? this.ctx.createBuffer(1, solo.length, this.ctx.sampleRate) : null; made?.copyToChannel(solo as Float32Array<ArrayBuffer>, 0)
    const b = backing && await this.ctx.decodeAudioData(backing), s = made ?? (solo ? await this.ctx.decodeAudioData(solo as ArrayBuffer) : null)      // one after the other: decoding takes twice the memory for a moment
    if (gen === this.gen) { this.backing = b; this.solo = s }
    return (b ?? s)?.duration ?? 0
  }
  /** Gives the memory back as soon as a piece is left */
  unload() { this.stop(); this.freeStretch(); this.backing = this.solo = null }
  /** What sets the length: the band or, if there is none, the solo */
  private get main() { return this.backing ?? this.solo }
  get duration() { return this.main?.duration ?? 0 }
  get hasBand() { return !!this.backing }
  get hasSolo() { return !!this.solo }

  volume(what: 'band' | 'solo' | 'click', v: number) { const g = { band: this.bandGain, solo: this.soloGain, click: this.clickGain }[what]; g.gain.setTargetAtTime(v * v * (what === 'click' ? 1 : 1.25), this.ctx.currentTime, 0.03) }

  /** Fills the time-stretcher. It needs its own copy of the audio, so it only happens when a speed other than the written one is in sight.
   *  There is a single stretcher for the whole session and its orders go in a queue. */
  prepare(): Promise<StretchNode> {
    const main = this.main; if (!main) return Promise.reject(new Error('Falta el audio'))
    if (this.stretching) return this.stretching
    const b = this.backing, s = this.solo, gen = this.gen, rows = [b?.getChannelData(0), b?.getChannelData(Math.min(1, b.numberOfChannels - 1)), s?.getChannelData(0)]
    const fill = async () => {
      const node = await (this.node ??= this.make()); await node.dropBuffers()
      if (gen !== this.gen) return node
      const own = rows.map(r => { const y = new Float32Array(main.length); if (r) y.set(r.subarray(0, main.length)); return y })
      await node.addBuffers(own, own.map(y => y.buffer))                   // all in one piece (it breaks where two meet), and handed over, not copied
      if (gen === this.gen) this.stretch = node
      return node
    }
    this.stretching = this.queue(fill); this.stretching.catch(() => { if (gen === this.gen) this.stretching = null })
    return this.stretching
  }
  private queue<T>(job: () => Promise<T>): Promise<T> { const p = this.filling.then(job); this.filling = p.catch(() => {}); return p }
  private async make() {
    try {
      const node = await createStretch(this.ctx, { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [3] }), split = this.ctx.createChannelSplitter(3), merge = this.ctx.createChannelMerger(2)
      node.connect(split); split.connect(merge, 0, 0); split.connect(merge, 1, 1); merge.connect(this.bandGain); split.connect(this.soloGain, 2)
      return node
    } catch (x) { this.node = null; throw x }
  }
  private freeStretch() { this.gen++; this.stretch = null; const had = this.stretching; this.stretching = null; if (had) void this.queue(async () => { await (await this.node)?.dropBuffers() }).catch(() => {}) }

  /** `plan(n)` describes the n-th pass, or null when there are no more */
  async start(plan: (n: number) => PassPlan | null, stretch: boolean, wait = 0) {
    this.stop()
    if (!this.main) return
    await this.unlock()
    const first = plan(0); if (!first) return
    if (stretch) await this.prepare()
    this.plan = plan; this.n = 0; this.exhausted = false; this.log = []; this.playing = true; this.clock.reset()
    this.add(this.ctx.currentTime + 0.22 + wait)
    this.timer = window.setInterval(() => this.pump(), 60); this.pump()
  }

  private add(at: number) {
    const p = this.plan?.(this.n)
    if (!p || !this.main) { this.exhausted = true; return }
    if (p.rate !== 1 && !this.stretch) throw new Error('El cambio de velocidad no está listo')
    const play = at + p.countLength, len = (p.to - p.from) / p.rate
    const x: Pass = { ...p, n: this.n++, start: at, play, end: play + len, nodes: [], next: 0 }
    const pre = Math.min(EDGE, p.from), t0 = play - pre / p.rate, t1 = x.end + p.tail
    if (p.rate === 1) {
      for (const [buf, g] of [[this.backing, this.bandGain], [this.solo, this.soloGain]] as const) {
        if (!buf) continue
        const s = this.ctx.createBufferSource(), e = this.ctx.createGain(); s.buffer = buf; s.connect(e).connect(g)
        e.gain.setValueAtTime(p.from > 0.7 ? 0 : 1, t0); e.gain.linearRampToValueAtTime(1, t0 + 0.03)
        e.gain.setValueAtTime(1, x.end); e.gain.linearRampToValueAtTime(0, t1); s.start(t0, p.from - pre); s.stop(t1 + 0.01); x.nodes.push(s)
      }
    } else {
      const stop = this.orders.at(-1) ?? this.pending
      if (stop && !stop.active && stop.output > t0 - 0.2) { this.orders = this.orders.filter(o => o !== stop); this.pending = null }   // no gap: go straight on
      this.orders.push({ output: t0, active: true, input: p.from - pre, rate: p.rate }, { output: t1, active: false }); this.obey()
    }
    p.count.forEach((c, k) => this.tick(at + c, k % p.accents === 0, 1.4))
    this.passes.push(x); this.log.push({ n: x.n, start: at, play, from: p.from, to: p.to, rate: p.rate })
  }

  private pump() {
    this.obey(); const now = this.ctx.currentTime, last = this.passes[this.passes.length - 1]
    for (const p of this.passes) {
      while (p.next < p.clicks.length) { const c = p.clicks[p.next], t = p.play + (c.at - p.from) / p.rate; if (t > now + 0.5) break; if (t > now) this.tick(t, c.strong, 1, this.clickGain); p.next++ }
    }
    if (last && !this.exhausted && now > last.end - 1.2) this.add(last.end)
    while (this.passes.length > 2 && now > this.passes[0].end + 2) this.passes.shift()
  }

  /** The stretcher only remembers one future order: a new one replaces whatever was still to come. So they are handed over one by one,
   *  and only once the previous one is well under way: in the very instant it begins, the next one would still wipe it out and the whole pass would be silent. */
  private obey() {
    const now = this.ctx.currentTime
    if (this.pending && this.pending.output > now - 0.08) return
    this.pending = this.orders.shift() ?? null; if (this.pending) void this.stretch?.schedule(this.pending)
  }

  private tick(at: number, strong: boolean, level = 1, to: AudioNode = this.out) {
    const c = this.ctx, o = c.createOscillator(), g = c.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(strong ? 1760 : 1175, at)
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime((strong ? 0.5 : 0.32) * level, at + 0.002); g.gain.exponentialRampToValueAtTime(0.0008, at + 0.07)
    o.connect(g).connect(to); o.start(at); o.stop(at + 0.09); this.passes[this.passes.length - 1]?.nodes.push(o)
  }

  /** Seconds between asking for a sound and hearing it: what the user set for this speaker, or what the browser says */
  get reported() { return this.ctx.outputLatency || this.ctx.baseLatency || 0 }
  get lag() { return this.delay ?? this.reported }

  /** What is being heard right now. Smooth enough to draw with. */
  where(): Where {
    const t = this.clock.read(this.ctx.currentTime, performance.now() / 1000) - this.lag
    let p = this.passes[0]
    if (!p) return { state: 'done', media: 0, pass: 0, rate: 1, beat: -1 }
    for (const x of this.passes) if (x.start <= t) p = x
    if (t < p.play) { let b = -1; p.count.forEach((c, i) => { if (p.start + c <= t) b = i }); return { state: 'count', media: p.from, pass: p.n, rate: p.rate, beat: b } }
    const media = p.from + (t - p.play) * p.rate
    // The last bar is not the end of the sound: what still rings is part of the piece
    if (t >= p.end + p.tail && this.exhausted && p === this.passes[this.passes.length - 1]) return { state: 'done', media: p.to, pass: p.n, rate: p.rate, beat: -1 }
    return { state: 'play', media: Math.min(media, p.to), pass: p.n, rate: p.rate, beat: -1 }
  }
  /** Seconds from now until a moment of the recording is heard (negative if it already was) */
  until(media: number) { const w = this.where(); return (media - w.media) / w.rate }

  stop() {
    clearInterval(this.timer); const now = this.ctx.currentTime
    if (this.playing) {
      const g = this.out.gain; g.cancelScheduledValues(now); g.setValueAtTime(1, now); g.linearRampToValueAtTime(0, now + 0.04); g.setValueAtTime(0, now + 0.12); g.linearRampToValueAtTime(1, now + 0.16)
      for (const p of this.passes) for (const s of p.nodes) try { s.stop(now + 0.05) } catch { /* already over */ }
      void this.stretch?.schedule({ output: now, active: false })
    }
    this.passes = []; this.orders = []; this.pending = null; this.playing = false; this.plan = null
  }
  close() { this.unload(); void this.ctx.close() }
}

let one: Engine | null = null
export const engine = () => (one ??= new Engine())
/* for the automatic checks */
;(window as unknown as { __app: Engine | null }).__app = null
Object.defineProperty(window, '__app', { get: () => one })
