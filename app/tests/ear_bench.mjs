/** How well the ear judges recordings whose mistakes are known.  node tests/ear_bench.mjs DIR   (made by python -m bt.earcases DIR) */
import { readFileSync, readdirSync } from 'node:fs';
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(s.startsWith('.') && !/\.\w+$/.test(s) ? s + '.ts' : s, c) });
const { judge } = await import('../src/audio/judge.ts');
const dir = process.argv[2],
  show = process.argv[3],
  raw = (f) => {
    const b = readFileSync(`${dir}/${f}`);
    return new Float32Array(b.buffer, b.byteOffset, b.length / 4);
  };
const sum = {};
for (const f of readdirSync(dir).filter((f) => f.endsWith('.json'))) {
  const m = JSON.parse(readFileSync(`${dir}/${f}`, 'utf8')),
    id = f.slice(0, -5),
    ref = raw(`${id}-ref.f32`);
  m.mics.forEach((name, k) => {
    const t = performance.now(),
      r = judge(raw(`${id}-${k}.f32`), ref, m.sr, m.notes),
      ms = performance.now() - t,
      c = (sum[name] ??= Array(9).fill(0));
    c[8] = Math.max(c[8], ms);
    r.notes.forEach((h, i) => {
      const e = m.truth[i],
        good = e === 0;
      if (name === 'nadie toca') {
        c[0]++;
        c[1] += +(h.v === 'ok');
        return;
      }
      if (good) {
        c[0]++;
        c[1] += +(h.v === 'ok');
        c[2] += +(h.v === 'wrong' || h.v === 'missing');
      } else if (e === '-') {
        c[3]++;
        c[4] += +(h.v !== 'ok' && h.v !== 'doubt');
      } else {
        c[5]++;
        c[6] += +(h.v === 'wrong');
        c[7] += +(h.v === 'wrong' && h.midi === m.notes[i].midi + e);
      }
      if (show === id && ((good && h.v !== 'ok') || (!good && h.v === 'ok')))
        console.log(name, i, JSON.stringify(m.notes[i]), 'truth', e, JSON.stringify(h));
    });
    console.log(
      `${id.padEnd(14)} ${name.padEnd(14)} delay ${r.delay.toFixed(3)} leak ${r.leak} lean ${r.lean?.toFixed(3)} tuning ${r.tuning} accuracy ${(r.accuracy * 100).toFixed(0)}% doubt ${r.doubt}/${r.notes.length} deaf ${r.deaf} (${ms.toFixed(0)} ms)`,
    );
  });
}
const p = (a, b) => `${a}/${b} (${b ? Math.round((100 * a) / b) : 0}%)`;
for (const [n, c] of Object.entries(sum))
  console.log(
    n.padEnd(14),
    n === 'nadie toca'
      ? `taken as right ${p(c[1], c[0])}`
      : `right accepted ${p(c[1], c[0])}  right marked as mistake ${p(c[2], c[0])}  missing caught ${p(c[4], c[3])}  wrong caught ${p(c[6], c[5])}, named ${p(c[7], c[5])}`,
    ` slowest ${c[8].toFixed(0)} ms`,
  );
