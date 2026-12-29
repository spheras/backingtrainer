import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Plugin } from 'vite';

/**
 * The course of theory, in parts. It is written whole (core/academy/course.json and es.json), and it weighs more than the app: nobody has to
 * bring five years to read one lesson. `virtual:academy/theory` is its contents: every topic and the names of its lessons. `virtual:academy/theory-3` is the
 * third year: the pages of its lessons and the questions of its tests, with the translation of what is said there and of nothing else.
 */
interface Unit {
  id: string;
  grade: number;
  lessons: string[];
  test?: { questions?: unknown[] };
}
interface Course {
  units: Unit[];
  lessons: ({ id: string; steps?: unknown[] } & Record<string, unknown>)[];
}
const NAME = 'virtual:academy/theory';

export function parts(course: Course, es: Record<string, string>) {
  /** The translation of what is said in something. “the-stave|The first” is how it is said in that lesson */
  const said = (x: unknown) => {
    const all = new Set<string>(),
      look = (y: unknown): void => {
        if (typeof y === 'string') all.add(y);
        else if (y && typeof y === 'object') Object.values(y).forEach(look);
      };
    look(x);
    return Object.fromEntries(
      Object.entries(es).filter(([k]) => all.has(k) || all.has(k.slice(k.indexOf('|') + 1))),
    );
  };
  const contents = {
      units: course.units.map((u) => {
        const { questions: _, ...test } = u.test ?? {};
        return { ...u, ...(u.test && { test }) };
      }),
      lessons: course.lessons.map(({ steps: _, ...l }) => l),
    },
    year = (g: number) => {
      const units = course.units.filter((u) => u.grade === g),
        here = new Set(units.flatMap((u) => u.lessons)),
        x = {
          steps: Object.fromEntries(
            course.lessons.flatMap((l) => (here.has(l.id) && l.steps ? [[l.id, l.steps]] : [])),
          ),
          questions: Object.fromEntries(
            units.flatMap((u) => (u.test?.questions ? [[u.id, u.test.questions]] : [])),
          ),
        };
      return { ...x, es: said(x) };
    };
  return { contents: { ...contents, es: said(contents) }, year };
}

export function academy(): Plugin {
  let from = '';
  return {
    name: 'academy',
    configResolved(c) {
      from = join(c.root, 'src/core/academy');
    },
    resolveId: (id) => (id.startsWith(NAME) ? `\0${id}` : undefined),
    load(id) {
      if (!id.startsWith(`\0${NAME}`)) return;
      const [course, es] = ['course.json', 'es.json'].map((f) => {
          this.addWatchFile(join(from, f));
          return JSON.parse(readFileSync(join(from, f), 'utf8'));
        }),
        p = parts(course, es),
        n = +id.slice(NAME.length + 2);
      return `export default JSON.parse(${JSON.stringify(JSON.stringify(n ? p.year(n) : p.contents))})`;
    },
  };
}
