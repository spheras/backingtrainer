/** How well the score follows somebody who practises alone.  node tests/follow_bench.mjs DIR [recording]   (made by python -m bt.followcases DIR)
 * FOLLOW=file.ts measures another version; BLOCK=samples at 12 kHz that arrive at once, so the wait for them is in the figures;
 * GAIN=0.05 is a deaf microphone; ALL=1 shows every note; SET='{"skip":0.01}' tries other numbers in the model. */
import { readFileSync, readdirSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { pathToFileURL } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const dir = process.argv[2],
  show = process.argv[3],
  THREADS = 3,
  BLOCK = +(process.env.BLOCK ?? 256);

const GAIN = +(process.env.GAIN ?? 1),
  clip = (v) => Math.round(Math.max(-1, Math.min(1, v)) * 32767) / 32768; // as the worker keeps it

/** The last entry of a list of [moment, …] that is not after `t` */
const at = (l, t) => {
  let a = 0,
    z = l.length - 1;
  while (a < z) {
    const h = (a + z + 1) >> 1;
    if (l[h][0] <= t) a = h;
    else z = h - 1;
  }
  return a;
};
function measure(id, Follower) {
  const m = JSON.parse(readFileSync(`${dir}/${id}.json`, 'utf8')),
    b = readFileSync(`${dir}/${id}.f32`),
    x = new Float32Array(b.buffer, b.byteOffset, b.length / 4).map((v) => clip(v * GAIN)),
    [piece, way] = id.split('@'),
    log = [],
    t0 = performance.now(),
    fo = new Follower(m.notes, m.sr),
    seen = [[0, m.start - 1]];
  fo.go(m.start);
  for (let k = 0; k < x.length; k += BLOCK) {
    const p = fo.feed(x.subarray(k, k + BLOCK), k / m.sr);
    if (p && p.i !== seen.at(-1)[1]) seen.push([Math.min(x.length, k + BLOCK) / m.sr, p.i]);
  }
  const c = {
      piece,
      way,
      id,
      cost: (performance.now() - t0) / 1000 / (x.length / m.sr),
      t: 0,
      in1: 0,
      exact: 0,
      twin: 0,
      late: [],
      far: 0,
      recover: {},
      missed: 0,
      asked: 0,
    },
    T = m.truth,
    mark = (t) => seen[at(seen, t)][1],
    playing = (t) => (t < T[0][0] ? m.start - 1 : T[at(T, t)][1]);
  // A verse written twice: whoever comes to it from elsewhere is at both, and nobody could tell which. It counts as right, and apart.
  const run = [];
  T.forEach(([, i, w], k) => {
    run[k] =
      k && w !== 'back' && w !== 'ahead' && w !== 'stop, and back' && Math.abs(i - T[k - 1][1]) < 3
        ? run[k - 1] + 1
        : 1;
  });
  const twin = (t, j) => {
    if (t < T[0][0]) return false;
    const k = at(T, t),
      n = Math.min(8, run[k]);
    for (let e = -1; e < 2; e++) {
      let d = 0;
      while (d < n && m.notes[T[k][1] - d]?.midi === m.notes[j + e - d]?.midi) d++;
      if (n > 2 && d === n) return true;
    }
    return false;
  };
  for (let s = 0; s < m.end; s += 0.02) {
    const j = mark(s),
      d = Math.abs(playing(s) - j),
      other = d > 1 && twin(s, j);
    c.t++;
    c.in1 += +(d <= 1 || other);
    c.exact += +(d === 0 || other);
    c.twin += +other;
  }
  T.forEach(([t0, i, w], k) => {
    const end = T[k + 1]?.[0] ?? m.end;
    if (w === 'ok' || w === 'start') {
      c.asked++;
      const s = seen.find(([t, j]) => t >= t0 && t < end + 0.25 && j === i);
      if (mark(t0) === i) c.late.push(0);
      else if (s) c.late.push(s[0] - t0);
      else c.missed++;
    } else if (w !== 'wrong') {
      // How many notes, and seconds, until it is right again and stays so for three
      const good = (n) => {
        const y = T[n];
        if (!y) return true;
        const t = Math.max(y[0], (T[n + 1]?.[0] ?? m.end) - 0.02);
        return Math.abs(mark(t) - y[1]) <= 1 || twin(t, mark(t));
      };
      let n = k;
      while (n < T.length && !(good(n) && good(n + 1) && good(n + 2))) n++;
      (c.recover[w] ??= []).push([n - k + 1, (T[n]?.[0] ?? m.end) - t0]);
    }
  });
  // The mark goes to a place where the player is not
  for (let k = 1; k < seen.length; k++) {
    const [t, j] = seen[k],
      was = seen[k - 1][1],
      i = playing(t);
    if (Math.abs(j - was) > 3 && Math.abs(j - i) > 3 && !twin(t, j)) {
      c.far++;
      log.push(`   ${way} ${t.toFixed(2)} s: false jump ${was} → ${j}, and the player is at ${i}`);
    }
  }
  if (process.env.ALL)
    for (const [t, i, w] of T) {
      const j = mark(t + 0.12);
      log.push(`${t.toFixed(2)} note ${i} (${m.notes[i].midi}) ${w} → ${j}${i === j ? '' : '  <<<'}`);
    }
  return { row: c, log };
}

if (!isMainThread) {
  registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
  const { Follower, F } = await import(
    process.env.FOLLOW
      ? pathToFileURL(process.env.FOLLOW).href
      : new URL('../src/audio/follow.ts', import.meta.url).href
  );
  if (process.env.SET) Object.assign(F, JSON.parse(process.env.SET));
  for (const id of workerData) parentPort.postMessage(measure(id, Follower));
} else {
  const ids = readdirSync(dir)
      .filter((f) => f.endsWith('.json') && (!show || f.includes(show)))
      .map((f) => f.slice(0, -5)),
    got = [];
  await Promise.all(
    Array.from({ length: THREADS }, (_, k) => {
      const w = new Worker(new URL(import.meta.url), {
        argv: process.argv.slice(2),
        workerData: ids.filter((_, i) => i % THREADS === k),
      });
      w.on('message', (r) => got.push(r));
      return new Promise((ok, no) => w.on('exit', ok).on('error', no));
    }),
  );
  got.sort((a, b) => (a.row.id < b.row.id ? -1 : 1));
  const rows = got.map((g) => g.row),
    q = (l, p) =>
      l.length ? l.toSorted((a, b) => a - b)[Math.min(l.length - 1, Math.floor(l.length * p))] : NaN,
    line = (name, l) => {
      const sum = (k) => l.reduce((a, r) => a + r[k], 0),
        late = l.flatMap((r) => r.late),
        part = (a, b) => `${((100 * sum(a)) / sum(b)).toFixed(1)}%`;
      console.log(
        name.padEnd(24),
        part('in1', 't').padStart(7),
        part('exact', 't').padStart(8),
        part('twin', 't').padStart(8),
        `${(q(late, 0.5) * 1000).toFixed(0)} ms`.padStart(8),
        `${(q(late, 0.95) * 1000).toFixed(0)} ms`.padStart(8),
        part('missed', 'asked').padStart(9),
        ((sum('far') * 60) / (sum('t') * 0.02)).toFixed(2).padStart(17),
      );
    },
    head = (n) =>
      console.log(
        `\n${n.padEnd(24)} ${'±1 note'.padStart(7)} ${'exact'.padStart(8)} ${'(twin)'.padStart(8)} ${'delay'.padStart(8)} ${'95 %'.padStart(8)} ${'unmarked'.padStart(9)} ${'false jumps/min'.padStart(17)}`,
      );
  for (const g of got) if (show && g.log.length) console.log(g.log.join('\n'));
  if (show) for (const r of rows) line(r.id, [r]);
  for (const k of ['way', 'piece']) {
    head(k);
    for (const n of new Set(rows.map((r) => r[k])))
      line(
        n,
        rows.filter((r) => r[k] === n),
      );
  }
  head('');
  line('everything', rows);
  const kinds = {};
  for (const r of rows) for (const [w, l] of Object.entries(r.recover)) (kinds[w] ??= []).push(...l);
  console.log(`\n${'right again'.padEnd(17)} times   at note  (90 %)   after    (90 %)`);
  for (const [w, l] of Object.entries(kinds)) {
    const [n, s] = [0, 1].map((k) => [0.5, 0.9].map((p) => q(l.map((r) => r[k]), p))); // prettier-ignore
    console.log(
      `${w.padEnd(17)} ${String(l.length).padStart(5)} ${String(n[0]).padStart(8)} ${String(n[1]).padStart(8)} ${s[0].toFixed(1).padStart(7)} s ${s[1].toFixed(1).padStart(7)} s`,
    );
  }
  const cost = rows.map((r) => 100 * r.cost);
  console.log(
    `\ncost: ${q(cost, 0.5).toFixed(2)} % of a core, at most ${Math.max(...cost).toFixed(2)} %   (with ${THREADS} at once)`,
  );
}
