/** Sparks and rings over a control that is played with: they say how a tap went, and nothing depends on them. Drawn only while there are any. */
interface Bit {
  x: number;
  y: number;
  vx: number;
  vy: number;
  age: number;
  life: number;
  size: number;
  colour: string;
  /** a ring grows from its place instead of flying */ ring?: boolean;
}
export class Sparks {
  private l: Bit[] = [];
  private frame = 0;
  private last = 0;
  constructor(
    private readonly canvas: HTMLCanvasElement,
    /** whoever asks for less movement gets the ring alone */ private readonly calm: boolean,
  ) {}
  burst(x: number, y: number, colour: string, many: number) {
    this.l.push({ x, y, vx: 0, vy: 0, age: 0, life: 0.45, size: 26, colour, ring: true });
    for (let i = 0; i < (this.calm ? 0 : many); i++) {
      const a = Math.random() * Math.PI * 2,
        v = 90 + Math.random() * 260;
      this.l.push({
        x,
        y,
        vx: Math.cos(a) * v,
        vy: Math.sin(a) * v - 90,
        age: 0,
        life: 0.4 + Math.random() * 0.45,
        size: 2 + Math.random() * 3.5,
        colour,
      });
    }
    if (!this.frame) {
      this.last = performance.now();
      this.frame = requestAnimationFrame((t) => this.draw(t));
    }
  }
  private draw(now: number) {
    const dt = Math.min(0.05, Math.max(0, (now - this.last) / 1000)),
      k = Math.min(2, devicePixelRatio),
      { clientWidth: w, clientHeight: h } = this.canvas,
      c = this.canvas.getContext('2d');
    this.last = now;
    if (!c) return;
    if (this.canvas.width !== Math.round(w * k) || this.canvas.height !== Math.round(h * k))
      [this.canvas.width, this.canvas.height] = [Math.round(w * k), Math.round(h * k)];
    c.setTransform(k, 0, 0, k, 0, 0);
    c.clearRect(0, 0, w, h);
    for (const b of this.l) {
      b.age += dt;
      const f = Math.max(0, 1 - b.age / b.life);
      c.globalAlpha = f;
      c.beginPath();
      if (b.ring) {
        c.strokeStyle = b.colour;
        c.lineWidth = 1 + 5 * f;
        c.arc(b.x, b.y, b.size + (1 - f * f) * 70, 0, 7);
        c.stroke();
        continue;
      }
      b.vy += 620 * dt;
      b.x += b.vx * dt;
      b.y += b.vy * dt;
      c.fillStyle = b.colour;
      c.arc(b.x, b.y, b.size * (0.4 + 0.6 * f), 0, 7);
      c.fill();
    }
    c.globalAlpha = 1;
    this.l = this.l.filter((b) => b.age < b.life);
    this.frame = this.l.length ? requestAnimationFrame((t) => this.draw(t)) : 0;
  }
  end() {
    cancelAnimationFrame(this.frame);
    this.l = [];
  }
}
