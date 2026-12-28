/** How well the game with the instrument knows what is played, with the band sounding.  node tests/catch_bench.mjs DIR [recording]   (made by python -m bt.earcases DIR)
 * MIC=headphones LONG=20 are for a look; CATCH=file.ts measures another version; SET='{"over":3}' tries other numbers; OFF=0.05 is an error in the delay that the app believes in. */
import { readFileSync, readdirSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { setPriority } from 'node:os';
import { pathToFileURL } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const dir = process.argv[2],
  show = process.argv[3],
  THREADS = +(process.env.THREADS ?? 4),
  BLOCK = 256,
  OFF = (process.env.OFF ?? '-0.06,0.05').split(',').map(Number),
  clip = (v) => Math.round(Math.max(-1, Math.min(1, v)) * 32767) / 32768;
registerHooks({
  resolve: (s, c, next) => {
    try {
      return next(s, c);
    } catch (e) {
      if (s.startsWith('.')) return next(s + '.ts', c);
      throw e;
    }
  },
});
// It is long, and the computer may be doing something else
setPriority(10);
const /** only the microphones that have this in their name, and only the first seconds */ MIC =
    process.env.MIC ?? '',
  LONG = +(process.env.LONG ?? 0);
const KEYS = ['right', 'ok', 'bad', 'taken', 'octave', 'eighth', 'idle', 'idled'];
function measure(id, Catcher) {
  const raw = (f) => {
      const b = readFileSync(`${dir}/${f}`);
      return new Float32Array(b.buffer, b.byteOffset, b.length / 4).map(clip);
    },
    m = JSON.parse(readFileSync(`${dir}/${id}.json`, 'utf8')),
    ref = raw(`${id}-ref.f32`),
    rows = [];
  m.mics.forEach((mic, k) => {
    if (!new RegExp(MIC).test(mic)) return;
    const x = raw(`${id}-${k}.f32`).subarray(0, LONG ? LONG * m.sr : undefined);
    for (const off of OFF) {
      const c = Object.fromEntries(KEYS.map((q) => [q, 0])),
        want = m.notes.map((n) => ({ t0: n.t0 + m.late + off, t1: n.t1 + m.late + off, midi: n.midi })),
        w = new Catcher(want, m.sr),
        got = new Map(),
        late = [],
        wait = [],
        t = performance.now();
      for (let a = 0; a < x.length; a += BLOCK)
        for (const h of w.feed(x.subarray(a, a + BLOCK), ref.subarray(a, a + BLOCK), a / m.sr))
          if (h.on) got.set(h.i, [h.at, Math.min(x.length, a + BLOCK) / m.sr]);
      const cost = (performance.now() - t) / 1000 / (x.length / m.sr);
      m.notes.forEach((n, i) => {
        if ((n.t1 + 0.5) * m.sr > x.length) return;
        const h = got.get(i),
          e = m.truth[i];
        if (mic.startsWith('nobody')) {
          c.idle++;
          c.idled += +!!h;
        } else if (e === 0) {
          c.right++;
          c.ok += +!!h;
          if (h) {
            late.push(h[0] - n.t0 - m.late);
            wait.push(h[1] - n.t0 - m.late);
          }
        } else {
          // What is beside, if it is the same, may be what was heard
          const near = m.notes.some(
            (o, j) =>
              j !== i && Math.abs(o.t0 - n.t0) < 0.6 && m.truth[j] !== '-' && o.midi + m.truth[j] === n.midi,
          );
          if (near) return;
          if (e === 12) {
            c.octave++;
            c.eighth += +!!h;
          } else {
            c.bad++;
            c.taken += +!!h;
          }
        }
        if (show && (e === 0) !== !!h && !mic.startsWith('nobody'))
          console.log(
            mic,
            off,
            i,
            n.midi,
            n.t0.toFixed(2),
            (n.t1 - n.t0).toFixed(2),
            'truth',
            e,
            'heard',
            h?.[0].toFixed(2),
          );
      });
      rows.push({ id, mic, c, late, wait, cost });
    }
  });
  return rows;
}
if (isMainThread) {
  const ids = readdirSync(dir)
      .filter((f) => f.endsWith('.json') && (!show || f.startsWith(show)))
      .map((f) => f.slice(0, -5)),
    rows = [];
  await Promise.all(
    Array.from({ length: THREADS }, (_, k) => {
      const w = new Worker(new URL(import.meta.url), {
        argv: process.argv.slice(2),
        workerData: ids.filter((_, i) => i % THREADS === k),
      });
      w.on('message', (r) => rows.push(...r));
      return new Promise((ok, no) => w.on('exit', ok).on('error', no));
    }),
  );
  const pc = (a, b) => (b ? ((100 * a) / b).toFixed(1).padStart(6) + '%' : '      –'),
    mid = (l, q) =>
      (l.length ? l.sort((a, b) => a - b)[Math.floor(l.length * q)] * 1000 : 0).toFixed(0).padStart(5);
  const table = (key) => {
    const o = new Map();
    for (const r of rows) {
      const k = key(r);
      if (!o.has(k)) o.set(k, { c: Object.fromEntries(KEYS.map((q) => [q, 0])), late: [], wait: [] });
      const x = o.get(k);
      for (const q of KEYS) x.c[q] += r.c[q];
      x.late.push(...r.late);
      x.wait.push(...r.wait);
    }
    for (const [k, { c, late, wait }] of [...o].sort((a, b) => (a[0] < b[0] ? -1 : 1)))
      console.log(
        String(k).padEnd(28),
        `right, caught ${pc(c.ok, c.right)}  wrong or missing, caught ${pc(c.taken, c.bad)}  an octave up ${pc(c.eighth, c.octave)}  nobody ${pc(c.idled, c.idle)}   begins ${mid(late, 0.1)} ${mid(late, 0.5)} ${mid(late, 0.9)} ms   told after ${mid(wait, 0.5)} ${mid(wait, 0.9)}`,
      );
  };
  table((r) => r.mic);
  console.log();
  table((r) => r.id.split('@')[0]);
  console.log();
  table((r) => '@' + (r.id.split('@')[1] ?? 'usual'));
  console.log('cost', (Math.max(...rows.map((r) => r.cost)) * 100).toFixed(1), '% of a core');
} else {
  const { Catcher, C } = await import(
    process.env.CATCH ? pathToFileURL(process.env.CATCH).href : '../src/audio/catch.ts'
  );
  Object.assign(C, JSON.parse(process.env.SET ?? '{}'));
  for (const id of workerData) parentPort.postMessage(measure(id, Catcher));
}
