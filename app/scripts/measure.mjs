/** What each score of a library asks for, for those that do not say it yet.  node scripts/measure.mjs LIBRARY [CONTENT]
 * The app measures its own pieces when it is built (traits.ts); those of a library carry theirs on the card, from `pieces/<id>.more.json`, and
 * without them the app goes by the level. CONTENT: where the factory left the pieces that came from it, which know how many points they have. */
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createServer } from 'vite';

const vite = await createServer({ server: { middlewareMode: true }, appType: 'custom', logLevel: 'error' }),
  { traits } = await vite.ssrLoadModule('/src/core/skills.ts'),
  { points } = await vite.ssrLoadModule('/src/core/grade.ts'),
  { TimeMap } = await vite.ssrLoadModule('/src/core/time.ts');
const [library, content = ''] = process.argv.slice(2),
  read = (f) => JSON.parse(readFileSync(f, 'utf8'));
let n = 0;
for (const id of readdirSync(`${library}/site`)) {
  const page = `${library}/site/${id}/piece.json`,
    file = `${library}/pieces/${id}.more.json`,
    ours = `${content}/${id}/piece.json`;
  if (!existsSync(page)) continue;
  const more = existsSync(file) ? read(file) : {};
  if (more.traits?.rhythm) continue;
  const p = read(content && existsSync(ours) ? ours : page);
  const now = traits(p, p.points ?? points(p.solo, new TimeMap(p.map.q, p.map.t)));
  // What was measured once stays as it is: only the rungs of rhythm and of reading are new
  more.traits = more.traits ? { ...more.traits, rhythm: now.rhythm, reading: now.reading } : now;
  writeFileSync(file, JSON.stringify(more));
  n++;
}
console.log(`${n} pieces measured: python library.py build`);
await vite.close();
