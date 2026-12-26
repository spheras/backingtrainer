/*
 * The drone of the exercises: the tonic and its fifth, held. It is made here, as samples of the length of the piece, so that the engine plays it
 * as it would an accompaniment: on the same clock, with loops, at any speed and in the ear of the app, which knows how to tell it from the player.
 */
/** Seconds after which it repeats itself: every frequency is a multiple of 1/10 Hz, so the joint cannot be heard */
const ROUND = 10,
  LOUD = 0.17,
  /** Air. Without it nothing in the sound says when it was played, and the ear could not find it in the microphone (`echo`, in judge.ts) */ AIR = 0.03,
  IN = 0.5,
  OUT = 1.4;
/** voice: how many times the tonic, and how loud */
const VOICES: [ratio: number, gain: number][] = [
    [1, 1],
    [1.5, 0.62],
    [2, 0.4],
  ],
  PARTIALS = [1, 0.55, 0.36, 0.2, 0.12, 0.07, 0.04];

/** `end`: the second in which the last note is over; from there it dies away */
export function drone(
  tonic: number,
  fifth: boolean,
  rate: number,
  seconds: number,
  end = seconds - OUT,
): Float32Array<ArrayBuffer> {
  const n = Math.round(ROUND * rate),
    round = new Float32Array(n),
    hz = 440 * 2 ** ((tonic - 69) / 12),
    step = (f: number) => (2 * Math.PI * Math.max(1, Math.round(f * ROUND))) / n;
  VOICES.filter(([r]) => fifth || r !== 1.5).forEach(([ratio, gain], v) =>
    PARTIALS.forEach((p, k) => {
      const a = step(hz * ratio * (k + 1)),
        // each partial comes and goes on its own, slowly, as in anything that is blown
        sway = step((1 + ((k + v) % 3)) / ROUND),
        c = Math.cos(a),
        s = Math.sin(a),
        cs = Math.cos(sway),
        ss = Math.sin(sway);
      let x = 0,
        y = 1,
        u = Math.sin(k * 2.4 + v),
        w = Math.cos(k * 2.4 + v);
      for (let i = 0; i < n; i++) {
        round[i] += gain * p * x * (1 + 0.22 * u);
        [x, y] = [x * c + y * s, y * c - x * s];
        [u, w] = [u * cs + w * ss, w * cs - u * ss];
      }
    }),
  );
  let peak = 0;
  for (const x of round) peak = Math.max(peak, Math.abs(x));
  const soft = 1 - Math.exp((-2 * Math.PI * 4000) / rate);
  let seed = 7,
    air = 0;
  for (let i = 0; i < n; i++) {
    seed = (seed * 16807) % 2147483647;
    air += soft * (seed / 1073741823.5 - 1 - air);
    round[i] += peak * AIR * air;
  }
  const out = new Float32Array(Math.ceil(seconds * rate));
  for (let i = 0; i < out.length; i++) {
    const t = i / rate,
      up = Math.min(1, t / IN),
      down = Math.min(1, Math.max(0, 1 - (t - end) / OUT));
    out[i] = ((round[i % n] * LOUD) / peak) * up * down * down;
  }
  return out;
}
