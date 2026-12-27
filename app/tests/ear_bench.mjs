/** How well the ear judges recordings whose mistakes are known.  node tests/ear_bench.mjs DIR [recording]   (made by python -m bt.earcases DIR)
 * Each one is judged whole and also as if the player had stopped after a few seconds of music. JUDGE=file.ts measures another version. */
import { readFileSync, readdirSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { pathToFileURL } from 'node:url';
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';

const PAUSES = process.env.PAUSES?.split(',').map(Number) ?? [5, 8, 13, 20, 0],
  THREADS = 10,
  dir = process.argv[2],
  show = process.argv[3];
const KEYS = [
  'right',
  'ok',
  'accused',
  'gone',
  'caught',
  'off',
  'found',
  'named',
  'idle',
  'taken',
  'deaf',
  'passed',
];
const fresh = () => Object.fromEntries(KEYS.map((k) => [k, 0]));

/** What the app would receive if the player stopped at `end`: the notes that are over, and a little more sound */
const stopped = (m, pause, x) => {
  const end = pause ? m.lead + pause : Infinity,
    n = m.notes.filter((e) => e.t1 < end - 0.15).length;
  return { n, x: x.subarray(0, pause ? Math.round((end + 0.45) * m.sr) : x.length) };
};
function measure(id, judge) {
  const raw = (f) => {
      const b = readFileSync(`${dir}/${f}`);
      return new Float32Array(b.buffer, b.byteOffset, b.length / 4);
    },
    m = JSON.parse(readFileSync(`${dir}/${id}.json`, 'utf8')),
    ref = raw(`${id}-ref.f32`),
    rows = [],
    lines = [];
  m.mics.forEach((mic, k) => {
    const x = raw(`${id}-${k}.f32`);
    for (const pause of PAUSES) {
      const cut = stopped(m, pause, x);
      if (cut.n < 5 || (pause && cut.n === m.notes.length)) continue; // the app does not ask with fewer
      if (!pause && id.includes('@') && !show) continue; // what changes with the length is seen in the usual way of playing
      const t = performance.now(),
        r = judge(cut.x, stopped(m, pause, ref).x, m.sr, m.notes.slice(0, cut.n)),
        ms = performance.now() - t,
        c = fresh(),
        odd = [];
      r.notes.forEach((h, i) => {
        const e = m.truth[i],
          v = r.deaf ? 'doubt' : h.v, // then the app shows nothing
          bad = v === 'wrong' || v === 'missing';
        if (mic.startsWith('nobody')) {
          c.idle++;
          c.taken += +(v === 'ok');
        } else if (e === 0) {
          c.right++;
          c.ok += +(v === 'ok');
          c.accused += +bad;
        } else if (e === '-') {
          c.passed += +(v === 'ok');
          c.gone++;
          c.caught += +bad;
        } else {
          c.off++;
          c.passed += +(v === 'ok');
          c.found += +(v === 'wrong');
          c.named += +(v === 'wrong' && h.midi === m.notes[i].midi + e);
        }
        if (e === 0 ? bad : v === 'ok')
          odd.push(`      ${i} ${JSON.stringify(m.notes[i])} truth ${e} ${JSON.stringify(h)}`);
      });
      c.deaf = +r.deaf;
      rows.push({
        mark: r.deaf ? 0 : r.accuracy,
        late: r.leak || !r.delay ? null : Math.abs(r.delay - m.late),
        mic,
        pause,
        way: id.split('@')[1] ?? 'usual',
        piece: id.split('@')[0],
        ms,
        c,
      });
      lines.push(
        `${id} · ${mic} · ${pause || 'whole'}: ${c.accused} accused, delay ${r.delay.toFixed(3)} (${(m.late ?? 0).toFixed(3)} with the habit) leak ${r.leak} lean ${r.lean?.toFixed(3)} tuning ${r.tuning} accuracy ${(r.accuracy * 100).toFixed(0)}% doubt ${r.doubt}/${r.notes.length} deaf ${r.deaf} (${ms.toFixed(0)} ms)`,
        ...(mic.startsWith('nobody') ? [] : odd),
      );
    }
  });
  return { rows, lines };
}

if (!isMainThread) {
  registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
  const { judge } = await import(workerData.judge);
  for (const id of workerData.ids) parentPort.postMessage(measure(id, judge));
} else {
  const judge = (
      process.env.JUDGE ? pathToFileURL(process.env.JUDGE) : new URL('../src/audio/judge.ts', import.meta.url)
    ).href,
    all = readdirSync(dir)
      .filter((f) => f.endsWith('.json'))
      .map((f) => f.slice(0, -5))
      .filter((id) => !show || id === show),
    rows = [];
  await Promise.all(
    Array.from({ length: THREADS }, (_, k) => {
      const ids = all.filter((_, i) => i % THREADS === k),
        w = new Worker(new URL(import.meta.url), { argv: process.argv.slice(2), workerData: { judge, ids } });
      w.on('message', (r) => {
        rows.push(...r.rows);
        if (show) console.log(r.lines.join('\n'));
      });
      return new Promise((ok, no) => w.on('exit', ok).on('error', no));
    }),
  );
  const p = (a, b) => `${a}/${b} (${b ? ((100 * a) / b).toFixed(1) : 0}%)`.padEnd(18),
    playing = rows.filter((r) => !r.mic.startsWith('nobody')),
    table = (key, l) => {
      console.log(
        `\n${key.padEnd(18)} ${['right accepted', 'RIGHT ACCUSED', 'missing caught', 'wrong caught', 'and named', 'mistake accepted', 'unheard'].map((x) => x.padEnd(18)).join('')}`,
      );
      for (const n of [...new Set(l.map((r) => r[key]))].sort()) {
        const c = fresh();
        for (const r of l) if (r[key] === n) for (const k of KEYS) c[k] += r.c[k];
        console.log(
          String(key === 'pause' && !n ? 'whole' : n).padEnd(18),
          p(c.ok, c.right) + p(c.accused, c.right) + p(c.caught, c.gone) + p(c.found, c.off) + p(c.named, c.off) + p(c.passed, c.off + c.gone) + p(c.deaf, l.filter((r) => r[key] === n).length), // prettier-ignore
        );
      }
    };
  for (const r of playing) r.all = 'everything';
  for (const k of ['pause', 'mic', 'way', 'piece', 'all']) table(k, playing);
  const late = playing.flatMap((r) => (r.late === null ? [] : [r.late])).sort((a, b) => a - b);
  console.log(
    `\ndelay seen without a leak, with the habit of the player: half of them within ${(late[late.length >> 1] * 1000).toFixed(0)} ms, nine in ten within ${(late[Math.floor(late.length * 0.9)] * 1000).toFixed(0)} ms`,
  );
  const idle = rows.filter((r) => r.mic.startsWith('nobody')),
    sum = (k) => idle.reduce((a, r) => a + r.c[k], 0);
  console.log(
    `\nnobody plays: unheard ${p(sum('deaf'), idle.length)} taken as right ${p(sum('taken'), sum('idle'))}`,
  );
  const word = (r) => `${r.mic}${r.piece.startsWith('drone') ? ' (drone)' : ''}`;
  for (const n of [...new Set(idle.map(word))].sort()) {
    const l = idle.filter((r) => word(r) === n),
      s = (k) => l.reduce((a, r) => a + r.c[k], 0);
    console.log(
      `  ${n.padEnd(28)} unheard ${p(s('deaf'), l.length)} taken as right ${p(s('taken'), s('idle'))} worst mark ${Math.max(0, ...l.map((r) => r.mark)).toFixed(2)}`,
    );
  }
  console.log(`slowest ${Math.max(...rows.map((r) => r.ms)).toFixed(0)} ms`);
}
