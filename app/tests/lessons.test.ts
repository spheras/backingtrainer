import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { drill, isDrill, read } from '../src/core/drills';
import { speechOf, teacherOf } from '../src/core/guard';
import { HOMES, OURS } from '../src/core/homes';
import { lift } from '../src/core/instruments';
import { WORDS } from '../src/core/words';

/** What our teachers say of their instruments. Each lives in a library of their own, so it is only looked at where that is on the computer. */
const DIR = 'public/content',
  ranges: Map<string, [number, number]> = new Map(
    existsSync(`${DIR}/index.json`)
      ? JSON.parse(readFileSync(`${DIR}/index.json`, 'utf8')).pieces.map(
          (p: { id: string; range: [number, number] }) => [p.id, p.range],
        )
      : [],
  );
const bytes = (file: string) => new Uint8Array(readFileSync(file)).buffer as ArrayBuffer;
const siteOf = (id: string, url: string) =>
  [
    id === OURS.id ? process.env.BOOKS : '',
    `../../${url.split('/').at(-2)}/site`,
    `../.tools/${url.split('/').at(-2)}/site`,
  ].find((d) => d && existsSync(`${d}/teacher/teacher.json`)) ?? '';

/** Every note that is written, in the first voice */
const STEPS: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const written = (xml: string) =>
  new Set(
    [
      ...xml.split('<part ')[1].matchAll(/<step>(.)<\/step>\s*(?:<alter>(-?\d)<\/alter>\s*)?<octave>(\d)/g),
    ].map(([, s, a, o]) => STEPS[s] + Number(a ?? 0) + 12 * (Number(o) + 1)),
  );

/** Two notes that are out of the way: what is said of those pieces speaks of them */
const WARNED = ['scotland-brave 60', 'silva-serata 59', 'kohler-33-3-3 59'];

describe.each(HOMES.map((h) => ({ ...h, site: siteOf(h.id, h.url) })).filter((h) => h.site))(
  'the lessons of $name',
  ({ site }) => {
    const x = teacherOf(bytes(`${site}/teacher/teacher.json`)),
      spanish = speechOf(bytes(`${site}/teacher/es.json`)),
      lessons = x.lessons ?? [],
      { positions = [], board, kinds = [], low, high } = x.instrument;
    const page = (id: string) =>
      (id.includes(':') // one of another library, that comes with the app
        ? [`${siteOf(OURS.id, OURS.url)}/${id.split(':')[1]}`]
        : [`${site}/${id}`, `${DIR}/${id}`]
      )
        .map((d) => `${d}/score.musicxml`)
        .find(existsSync);

    it('are all in a unit, and everything is told in both languages', () => {
      expect(x.course.flatMap((u) => u.lessons ?? []).sort()).toEqual(lessons.map((l) => l.id).sort());
      const all = [
        ...lessons.flatMap((l) => [l.title, ...(l.steps ?? []).map((s) => s.says)]),
        ...positions.flatMap((p) => p.says ?? []),
        ...board!.parts.flatMap((p) => p.says ?? []),
        ...kinds.flatMap((k) => [k.name, k.tell]),
        ...Object.values(x.words ?? {}).flat(),
        ...Object.values(x.notes ?? {}),
        ...x.course.flatMap((u) => [u.title, u.aim, u.listen ?? u.aim]),
      ];
      for (const s of all) expect(spanish[s], s).toBeTruthy();
      for (const s of positions.flatMap((p) => p.says ?? [])) {
        expect(s).toMatch(/[.?!]$/);
        expect(spanish[s], s).toMatch(/[.?!]$/);
      }
      expect(Object.keys(x.words ?? {}).filter((k) => !(k in WORDS))).toEqual([]);
    });
    it('teach each note once, from the lowest to the highest one, with no gap', () => {
      const notes = lessons.flatMap((l) => l.notes ?? []).sort((a, b) => a - b);
      expect(notes).toEqual(Array.from({ length: notes.length }, (_, i) => notes[0] + i));
      expect(notes[0]).toBeLessThanOrEqual(low);
      expect(notes.at(-1)).toBeGreaterThanOrEqual(high);
      // In every kind of the instrument, and without two usual positions for the same one
      for (const k of kinds.length ? kinds.map((k) => k.name) : [undefined])
        for (const n of notes) {
          const l = positions.filter((p) => p.notes.includes(n) && (!p.kind || p.kind === k));
          expect(l.length, `${n} ${k}`).toBeGreaterThan(0);
          if (l.length > 1) expect(l.filter((p) => !p.name).length, `${n} ${k}`).toBeLessThan(2);
        }
    });
    it('two notes that sound different are not played alike, unless the air tells them apart', () => {
      for (const k of kinds.length ? kinds.map((k) => k.name) : [undefined]) {
        const seen = new Map<string, number>();
        for (const p of positions.filter((p) => !p.kind || p.kind === k))
          for (const n of p.notes) {
            const how = [p.press, p.half ?? []].map((l) => [...l].sort().join(' ')).join(' / '),
              other = seen.get(how);
            if (other !== undefined) expect((n - other) % 12, `${n} and ${other}: ${how}`).toBe(0);
            seen.set(how, n);
          }
      }
    });
    it.runIf(ranges.size)('teach a note before it has to be played, and nothing is out of reach', () => {
      const known = new Set<number>(),
        early: string[] = [];
      for (const u of x.course) {
        for (const id of u.lessons ?? [])
          for (const n of lessons.find((l) => l.id === id)!.notes ?? []) known.add(n);
        for (const id of [...u.sound, ...u.technique, ...u.studies, ...u.works]) {
          const d = isDrill(id) ? drill(read(id)!) : null,
            file = d ? '' : page(id);
          expect(d ?? file, id).toBeTruthy();
          const notes = written(d ? d.xml : readFileSync(file!, 'utf8')),
            range = d?.info.range ?? ranges.get(id) ?? [Math.min(...notes), Math.max(...notes)],
            up = lift({ range: range as [number, number] }, { low, high });
          if (!d && u.level < 4 && !WARNED.some((w) => w.startsWith(id + ' '))) expect(up, id).not.toBe(null);
          for (const n of notes) if (!known.has(n + (up ?? 0))) early.push(`${id} ${n}`);
        }
      }
      expect(early.filter((w) => !WARNED.includes(w))).toEqual([]);
      for (const w of early) {
        expect(x.notes![w.split(' ')[0]], w).toMatch(/low(est)? [BC]\b/);
      }
    });
    it('never ask for the same thing twice, and each advice is for a piece of the course', () => {
      const all = x.course.flatMap((u) => [
        ...u.sound,
        ...u.technique,
        ...u.studies,
        ...u.works,
        ...(u.duet ? [u.duet] : []),
      ]);
      expect(all.filter((y, i) => all.indexOf(y) !== i)).toEqual([]);
      expect(Object.keys(x.notes ?? {}).filter((id) => !all.includes(id) && !page(id))).toEqual([]);
      for (const s of Object.values(x.notes ?? {})) expect(s.length, s).toBeLessThanOrEqual(400);
    });
  },
);
