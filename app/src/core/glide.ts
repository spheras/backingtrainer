/** A curve through points that never turns back (Fritsch–Carlson): on every point at its moment, and with no sudden change of speed between them. */
export class Glide {
  private m: number[];
  constructor(
    readonly q: number[],
    readonly x: number[],
  ) {
    const n = q.length,
      d = q.slice(1).map((v, i) => (x[i + 1] - x[i]) / (v - q[i])),
      m = (this.m = Array(n).fill(0));
    if (n < 2) return;
    m[0] = d[0];
    m[n - 1] = d[n - 2];
    for (let i = 1; i < n - 1; i++) {
      const a = q[i] - q[i - 1],
        b = q[i + 1] - q[i];
      m[i] = d[i - 1] * d[i] <= 0 ? 0 : (3 * (a + b)) / ((2 * b + a) / d[i - 1] + (b + 2 * a) / d[i]);
    }
  }
  /** Position and speed */
  at(q: number): [number, number] {
    const { q: Q, x: X, m } = this,
      n = Q.length;
    if (q <= Q[0] || n < 2) return [X[0], 0];
    if (q >= Q[n - 1]) return [X[n - 1], 0];
    let a = 0,
      b = n - 1;
    while (b - a > 1) {
      const k = (a + b) >> 1;
      if (Q[k] <= q) a = k;
      else b = k;
    }
    const h = Q[b] - Q[a],
      t = (q - Q[a]) / h,
      u = t * t,
      v = u * t;
    return [
      X[a] * (2 * v - 3 * u + 1) + h * m[a] * (v - 2 * u + t) + X[b] * (3 * u - 2 * v) + h * m[b] * (v - u),
      (6 * (u - t) * (X[a] - X[b])) / h + m[a] * (3 * u - 4 * t + 1) + m[b] * (3 * u - 2 * t),
    ];
  }
}
