// node tests/etudes.mjs PAGES.json OUT_DIR: studies typed as the music of a lesson, made into scores of a library (NAME.musicxml and
// NAME.txt), with their bars counted. PAGES.json is a list of { id, title, title_es, about, about_es, key, meter: [4, 4], bpm, level, music,
// instrument } and, if they are wanted, subtitle, composer, collection, rights, licence and colours. See docs/design/writing-courses.md
import { createServer } from 'vite';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const [, , from, out] = process.argv;
const s = await createServer({
  server: { middlewareMode: true, hmr: false, ws: false },
  logLevel: 'error',
  optimizeDeps: { noDiscovery: true, include: [] },
});
const { engrave } = await s.ssrLoadModule('/src/core/snippet.ts');
const { bars } = await s.ssrLoadModule('/src/core/music.ts');
if (!from || !out) throw new Error('node tests/etudes.mjs PAGES.json OUT_DIR');
mkdirSync(out, { recursive: true });
const esc = (x) => x.replaceAll('&', '&amp;').replaceAll('<', '&lt;');
let bad = 0;
for (const p of JSON.parse(readFileSync(from, 'utf8'))) {
  const say = (x) => {
    console.log(`${p.id}: ${x}`);
    bad++;
  };
  const l = bars(p.music),
    [n, v] = p.meter ?? [4, 4],
    full = (n * 4) / v;
  let meter = full;
  l.forEach((b, i) => {
    if (b[0]?.meter) meter = (b[0].meter[0] * 4) / b[0].meter[1];
    const d = b.reduce((a, x) => a + x.d, 0);
    if (
      Math.abs(d - meter) > 1e-6 &&
      !(i === 0 && d < meter) &&
      !(i === l.length - 1 && l[0].reduce((a, x) => a + x.d, 0) + d === meter)
    )
      say(`bar ${i + 1} has ${d} quarters, and not ${meter}`);
  });
  const up = l[0].reduce((a, x) => a + x.d, 0) < full - 1e-6;
  const xml = engrave({
    bars: l,
    fifths: p.key ?? 0,
    meter: [n, v],
    bpm: undefined,
    upbeat: up,
    end: 'end',
  }).replace(/<part-name>[^<]*<\/part-name>/, `<part-name>${p.instrument ?? 'Flute'}</part-name>`);
  writeFileSync(`${out}/${p.id}.musicxml`, xml);
  const T = {
    title: p.title,
    'title.es': p.title_es,
    subtitle: p.subtitle,
    'subtitle.es': p.subtitle_es,
    composer: p.composer ?? 'Tutti Academy',
    collection: p.collection ?? 'Studies',
    about: p.about,
    'about.es': p.about_es,
    rights: p.rights ?? 'Written for Tutti Academy.',
    licence: p.licence ?? 'CC-BY-SA-4.0',
    level: p.level ?? 1,
    bpm: p.bpm,
    beat: v === 8 && n % 3 === 0 ? 1.5 : v === 2 ? 2 : 1,
    colours: p.colours ?? '#17394a #6fb3a8 #fff1c9',
  };
  for (const k of ['title', 'title.es', 'about', 'about.es', 'bpm']) if (!T[k]) say(`it has no ${k}`);
  writeFileSync(
    `${out}/${p.id}.txt`,
    Object.entries(T)
      .filter(([, x]) => x !== undefined)
      .map(([k, x]) => `${k}: ${x}`)
      .join('\n') + '\n',
  );
}
console.log(bad ? `${bad} faults` : 'all right');
await s.close();
process.exit(bad ? 1 : 0);
