import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Plugin } from 'vite';
import { traits, type Traits } from '../src/core/skills';

/**
 * What each score asks for, in one small file: `content/traits.json`. It is made from the pieces that are there when the app is built
 * (or while it is being developed), so it is never in git, never out of date, and nothing has to be run by hand. Without pieces it is empty.
 */
export function measure(content: string): Record<string, Traits> {
  const index = join(content, 'index.json');
  if (!existsSync(index)) return {};
  const out: Record<string, Traits> = {};
  for (const { id } of JSON.parse(readFileSync(index, 'utf8')).pieces) {
    const page = join(content, id, 'piece.json');
    if (!existsSync(page)) continue;
    const p = JSON.parse(readFileSync(page, 'utf8'));
    if (p.solo?.length) out[id] = traits(p, p.points);
  }
  return out;
}
export function traitsOfScores(): Plugin {
  let from = '',
    to = '';
  return {
    name: 'traits',
    configResolved(c) {
      from = join(c.publicDir, 'content');
      to = join(c.root, c.build.outDir, 'content');
    },
    configureServer(s) {
      s.middlewares.use((q, r, next) => {
        if (!q.url?.split('?')[0].endsWith('/content/traits.json')) return next();
        r.setHeader('content-type', 'application/json');
        r.end(JSON.stringify(measure(from)));
      });
    },
    closeBundle() {
      mkdirSync(to, { recursive: true });
      writeFileSync(join(to, 'traits.json'), JSON.stringify(measure(from)));
    },
  };
}
