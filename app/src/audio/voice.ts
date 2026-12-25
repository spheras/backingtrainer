/** A plain, soft flute for scores that come without any recording: every note at its time, so that the melody can be heard. Mono, at the rate of the player. */
export function voice(notes: [number, number, number][], sec: (q: number) => number, rate: number, seconds: number): Float32Array<ArrayBuffer> {
  const out = new Float32Array(Math.ceil(seconds * rate)), N = 2048, wave = new Float32Array(N + 1); let peak = 0
  for (let i = 0; i <= N; i++) { const a = (i / N) * 2 * Math.PI; wave[i] = Math.sin(a) + 0.32 * Math.sin(2 * a) + 0.14 * Math.sin(3 * a) + 0.04 * Math.sin(4 * a) }
  for (const [q, d, midi] of notes) {
    if (d <= 0) continue
    const a = Math.max(0, Math.round(sec(q) * rate)), n = Math.min(out.length - a, Math.round((sec(q + d) - sec(q)) * rate)), up = Math.min(n * 0.3, 0.03 * rate), down = Math.min(n * 0.3, 0.05 * rate), step = (N * 440 * 2 ** ((midi - 69) / 12)) / rate
    for (let i = 0, p = 0; i < n; i++) {
      const t = i / rate, sway = Math.min(1, Math.max(0, (t - 0.25) * 2.5)) * Math.sin(2 * Math.PI * 5 * t), env = Math.min(1, i / up, (n - i) / down) * (0.82 + 0.18 * Math.exp(-t * 3)) * (1 + 0.06 * sway)
      const k = p | 0; out[a + i] += env * (wave[k] + (wave[k + 1] - wave[k]) * (p - k)); p += step * (1 + 0.0035 * sway); while (p >= N) p -= N
    }
  }
  for (const x of out) peak = Math.max(peak, Math.abs(x))
  if (peak) for (let i = 0; i < out.length; i++) out[i] *= 0.5 / peak
  return out
}
