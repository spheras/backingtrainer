/** A spectrum that is only there to be multiplied: it is left out of order, which spares the slowest part, and it goes half by half, so that each piece
 * fits in the fast memory. Twice as fast as `FFT` with long blocks. */
class Spectrum {
  private cos = new Map<number, Float32Array>();
  private sin = new Map<number, Float32Array>();
  readonly n: number;
  constructor(n: number) {
    this.n = n;
    for (let len = n; len >= 4; len >>= 2) {
      const q = len >> 2;
      this.cos.set(
        len,
        new Float32Array(3 * q).map((_, i) => Math.cos((2 * Math.PI * ((i % 3) + 1) * ((i / 3) | 0)) / len)),
      );
      this.sin.set(
        len,
        new Float32Array(3 * q).map((_, i) => Math.sin((2 * Math.PI * ((i % 3) + 1) * ((i / 3) | 0)) / len)),
      );
    }
  }
  there(re: Float32Array, im: Float32Array, at = 0, len = this.n) {
    if (len < 4) return this.two(re, im, at, len);
    const q = len >> 2,
      C = this.cos.get(len)!,
      S = this.sin.get(len)!;
    for (let a = at, w = 0; a < at + q; a++, w += 3) {
      const b = a + q,
        c = b + q,
        d = c + q,
        r0 = re[a] + re[c],
        i0 = im[a] + im[c],
        r1 = re[a] - re[c],
        i1 = im[a] - im[c],
        r2 = re[b] + re[d],
        i2 = im[b] + im[d],
        r3 = im[b] - im[d],
        i3 = re[d] - re[b];
      re[a] = r0 + r2;
      im[a] = i0 + i2;
      let x = r1 + r3,
        y = i1 + i3;
      re[b] = x * C[w] + y * S[w];
      im[b] = y * C[w] - x * S[w];
      x = r0 - r2;
      y = i0 - i2;
      re[c] = x * C[w + 1] + y * S[w + 1];
      im[c] = y * C[w + 1] - x * S[w + 1];
      x = r1 - r3;
      y = i1 - i3;
      re[d] = x * C[w + 2] + y * S[w + 2];
      im[d] = y * C[w + 2] - x * S[w + 2];
    }
    for (let k = 0; k < 4; k++) this.there(re, im, at + k * q, q);
  }
  /** The way back, without dividing by n */
  back(re: Float32Array, im: Float32Array, at = 0, len = this.n) {
    if (len < 4) return this.two(re, im, at, len);
    const q = len >> 2,
      C = this.cos.get(len)!,
      S = this.sin.get(len)!;
    for (let k = 0; k < 4; k++) this.back(re, im, at + k * q, q);
    for (let a = at, w = 0; a < at + q; a++, w += 3) {
      const b = a + q,
        c = b + q,
        d = c + q,
        rb = re[b] * C[w] - im[b] * S[w],
        ib = im[b] * C[w] + re[b] * S[w],
        rc = re[c] * C[w + 1] - im[c] * S[w + 1],
        ic = im[c] * C[w + 1] + re[c] * S[w + 1],
        rd = re[d] * C[w + 2] - im[d] * S[w + 2],
        id = im[d] * C[w + 2] + re[d] * S[w + 2],
        r0 = re[a] + rc,
        i0 = im[a] + ic,
        r1 = re[a] - rc,
        i1 = im[a] - ic,
        r2 = rb + rd,
        i2 = ib + id,
        r3 = ib - id,
        i3 = rd - rb;
      re[a] = r0 + r2;
      im[a] = i0 + i2;
      re[b] = r1 - r3;
      im[b] = i1 - i3;
      re[c] = r0 - r2;
      im[c] = i0 - i2;
      re[d] = r1 + r3;
      im[d] = i1 + i3;
    }
  }
  private two(re: Float32Array, im: Float32Array, a: number, len: number) {
    if (len < 2) return;
    const r = re[a + 1],
      i = im[a + 1];
    re[a + 1] = re[a] - r;
    im[a + 1] = im[a] - i;
    re[a] += r;
    im[a] += i;
  }
}

/** The air of a small hall, as the answer to a clap */
export function hall(r: number): Float32Array {
  const n = Math.round(2 * r),
    y = new Float32Array(n);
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
  return y;
}

/** Adds to `x`, in place, its echo in the walls, `wet` strong. In very long blocks, two at a time, it takes a quarter of what the convolver of the browser takes. */
export function echo(
  x: Float32Array,
  walls: Float32Array,
  wet: number,
  tell: (f: number) => void = () => {},
) {
  const n = 2 ** Math.ceil(Math.log2(walls.length * 2.5)),
    size = n - walls.length + 1,
    fft = new Spectrum(n),
    wr = new Float32Array(n),
    wi = new Float32Array(n),
    re = new Float32Array(n),
    im = new Float32Array(n);
  for (let i = 0; i < walls.length; i++) wr[i] = (walls[i] * wet) / n;
  fft.there(wr, wi);
  let tail = new Float32Array(walls.length - 1), // of the blocks before: it falls on the next ones
    next = new Float32Array(walls.length - 1);
  const put = (y: Float32Array, at: number) => {
    // The block has been read already: what comes back goes on top of it
    const end = Math.min(size, x.length - at);
    for (let i = 0; i < end; i++) x[at + i] += y[i] + (i < tail.length ? tail[i] : 0);
    for (let i = 0; i < next.length; i++) next[i] = y[size + i] + (tail[size + i] ?? 0);
    [tail, next] = [next, tail];
  };
  for (let at = 0; at < x.length; at += 2 * size) {
    // One block travels in the real part and the next one in the imaginary part: the walls are real, and do not mix them
    re.fill(0);
    im.fill(0);
    re.set(x.subarray(at, at + size));
    im.set(x.subarray(at + size, at + 2 * size));
    fft.there(re, im);
    for (let i = 0; i < n; i++) {
      const a = re[i],
        b = im[i];
      re[i] = a * wr[i] - b * wi[i];
      im[i] = a * wi[i] + b * wr[i];
    }
    fft.back(re, im);
    put(re, at);
    if (at + size < x.length) put(im, at + size);
    tell(Math.min(1, (at + 2 * size) / x.length));
  }
}
