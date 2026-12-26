/** Spectra of two real signals for the price of one. `n` is a power of two. */
export class FFT {
  private cos: Float32Array;
  private sin: Float32Array;
  private rev: Uint32Array;
  private re: Float32Array;
  private im: Float32Array;
  readonly n: number;
  constructor(n: number) {
    this.n = n;
    this.cos = new Float32Array(n / 2);
    this.sin = new Float32Array(n / 2);
    this.rev = new Uint32Array(n);
    this.re = new Float32Array(n);
    this.im = new Float32Array(n);
    for (let i = 0; i < n / 2; i++) {
      this.cos[i] = Math.cos((2 * Math.PI * i) / n);
      this.sin[i] = Math.sin((2 * Math.PI * i) / n);
    }
    const bits = Math.log2(n);
    for (let i = 0; i < n; i++) {
      let r = 0;
      for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
      this.rev[i] = r;
    }
  }
  /** In place; `sign` 1 goes back, without dividing by n */
  run(re: Float32Array, im: Float32Array, sign: 1 | -1 = -1) {
    const { n, cos, sin, rev } = this;
    for (let i = 0; i < n; i++) {
      const j = rev[i];
      if (j > i) {
        let t = re[i];
        re[i] = re[j];
        re[j] = t;
        t = im[i];
        im[i] = im[j];
        im[j] = t;
      }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const half = len >> 1,
        step = n / len;
      for (let i = 0; i < n; i += len)
        for (let k = 0, w = 0; k < half; k++, w += step) {
          const a = i + k,
            b = a + half,
            c = cos[w],
            s = sign * sin[w],
            x = re[b] * c - im[b] * s,
            y = re[b] * s + im[b] * c;
          re[b] = re[a] - x;
          im[b] = im[a] - y;
          re[a] += x;
          im[a] += y;
        }
    }
  }
  /** Magnitudes of a windowed piece of x and of y */
  pair(
    x: ArrayLike<number>,
    y: ArrayLike<number>,
    at: number,
    win: Float32Array,
    X: Float32Array,
    Y: Float32Array,
  ) {
    const { n, re, im } = this;
    for (let i = 0; i < n; i++) {
      re[i] = (x[at + i] ?? 0) * win[i];
      im[i] = (y[at + i] ?? 0) * win[i];
    }
    this.run(re, im);
    for (let k = 0; k < n / 2; k++) {
      const j = (n - k) % n,
        a = re[k] + re[j],
        b = im[k] - im[j],
        c = im[k] + im[j],
        d = re[j] - re[k];
      X[k] = Math.sqrt(a * a + b * b) / 2;
      Y[k] = Math.sqrt(c * c + d * d) / 2;
    }
  }
}
export const hann = (n: number) =>
  Float32Array.from({ length: n }, (_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n));
