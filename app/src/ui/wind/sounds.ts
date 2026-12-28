/** What paper and wind sound like, made of noise: under the music, and never instead of it. They go out through the same way as everything else. */
export class Rustle {
  private noise: AudioBuffer;
  on = true;
  constructor(
    private ctx: AudioContext,
    private to: AudioNode,
  ) {
    const b = (this.noise = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate)),
      x = b.getChannelData(0);
    // Paper does not hiss evenly: it crackles
    let bite = 1;
    for (let i = 0; i < x.length; i++) {
      if (Math.random() < 0.004) bite = 0.35 + Math.random() ** 3 * 2.2;
      x[i] = (Math.random() * 2 - 1) * bite;
    }
  }
  private puff(
    long: number,
    level: number,
    [from, to]: [number, number],
    { up = 0.15, q = 0.7, wait = 0, low = false } = {},
  ) {
    if (!this.on || this.ctx.state !== 'running') return;
    const c = this.ctx,
      t = c.currentTime + wait,
      s = c.createBufferSource(),
      f = c.createBiquadFilter(),
      g = c.createGain();
    s.buffer = this.noise;
    s.loop = true;
    f.type = low ? 'lowpass' : 'bandpass';
    f.Q.value = q;
    f.frequency.setValueAtTime(from, t);
    f.frequency.exponentialRampToValueAtTime(to, t + long);
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(level, t + long * up);
    g.gain.exponentialRampToValueAtTime(0.0004, t + long);
    s.connect(f).connect(g).connect(this.to);
    s.start(t, Math.random());
    s.stop(t + long + 0.02);
  }
  wind(v: number) {
    this.puff(1.9, 0.05 * v, [260, 760], { up: 0.45, q: 0.8 });
  }
  tear() {
    this.puff(0.5, 0.09, [1800, 5200], { up: 0.1, q: 0.5 });
    this.puff(0.7, 0.06, [2600, 1400], { up: 0.3, q: 0.5, wait: 0.35 });
  }
  /** from the floor to the page */
  lift() {
    this.puff(0.32, 0.035, [1500, 4200], { up: 0.2 });
  }
  /** and down on it, with a hand that presses */
  stick() {
    this.puff(0.09, 0.22, [420, 120], { up: 0.05, low: true });
    this.puff(0.12, 0.03, [5200, 3800], { up: 0.1, wait: 0.06 });
  }
  settle() {
    this.puff(0.13, 0.018, [1600, 700], { up: 0.1 });
  }
  no() {
    this.puff(0.16, 0.05, [2600, 1100], { q: 0.6 });
  }
}
