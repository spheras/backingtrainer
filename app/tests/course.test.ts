import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { measure } from '../scripts/traits';
import { isDrill, read } from '../src/core/drills';
import { drillCard } from '../src/core/exercises';
import { shelfOf, speechOf, teacherOf } from '../src/core/guard';
import { OURS } from '../src/core/homes';
import { hers } from '../src/core/moved';
import { asks, rough } from '../src/core/skills';
import type { Unit } from '../src/core/teachers';
import type { PieceCard } from '../src/core/types';

/** What Aurelia teaches. She lives in the library of the flute, so this is only looked at where it is on the computer: BOOKS says where its site
 *  is, when it is not beside the project. */
const DIR = 'public/content',
  BOOKS =
    process.env.BOOKS ??
    ['../.tools/tutti-flute/site', '../../tutti-flute/site'].find((d) => existsSync(d)) ??
    '',
  HEAD = `${OURS.id}:`,
  mine = existsSync(`${DIR}/index.json`),
  books = existsSync(`${BOOKS}/index.json`);
const bytes = (file: string) => new Uint8Array(readFileSync(file)).buffer as ArrayBuffer,
  cards = new Map<string, PieceCard>(
    [
      ...(mine ? (JSON.parse(readFileSync(`${DIR}/index.json`, 'utf8')).pieces as PieceCard[]) : []),
      ...(books ? shelfOf(bytes(`${BOOKS}/index.json`), OURS.id).shelf.cards : []),
    ].map((c) => [c.id, c]),
  ),
  here = (id: string) => (id.startsWith(HEAD) ? books : mine),
  page = (id: string) =>
    readFileSync(
      `${id.startsWith(HEAD) ? `${BOOKS}/${id.slice(HEAD.length)}` : `${DIR}/${id}`}/score.musicxml`,
      'utf8',
    );

const script = books ? teacherOf(bytes(`${BOOKS}/teacher/teacher.json`)) : null,
  spanish = books ? speechOf(bytes(`${BOOKS}/teacher/es.json`)) : {},
  /** By the name that it has in the app: of the library, or else common to everybody */
  named = (id: string) => (cards.has(HEAD + id) ? HEAD + id : id),
  COURSE: Unit[] = (script?.course ?? []).map((u) => ({
    ...u,
    studies: u.studies.map(named),
    works: u.works.map(named),
    ...(u.duet && { duet: named(u.duet) }),
  })),
  NOTES = Object.fromEntries(Object.entries(script?.notes ?? {}).map(([id, s]) => [named(id), s])),
  PATH = script?.path?.steps ?? [],
  STAGES = script?.path?.stages ?? [];
const drills = (u: Unit) => [...u.sound, ...u.technique],
  music = (u: Unit) => [...u.studies, ...u.works, ...(u.duet ? [u.duet] : [])],
  told = COURSE.flatMap((u) => [u.title, u.aim, u.listen!]),
  mean = (l: number[]) => l.reduce((a, x) => a + x, 0) / l.length;

describe.skipIf(!books)('the course', () => {
  it('has units of its own, in order of level', () => {
    expect(new Set(COURSE.map((u) => u.id)).size).toBe(COURSE.length);
    for (const u of COURSE) expect(u.id).toMatch(/^[a-z]+(-[a-z]+)*$/);
    const levels = COURSE.map((u) => u.level);
    expect(levels).toEqual([...levels].sort());
    expect(new Set(levels).size).toBe(5);
  });
  it('gives enough to choose from, and not too much', () => {
    for (const u of COURSE) {
      const within = (l: string[], from: number, to: number, what: string) => {
        expect(l.length, `${u.id} ${what}`).toBeGreaterThanOrEqual(from);
        expect(l.length, `${u.id} ${what}`).toBeLessThanOrEqual(to);
      };
      // With the head joint alone, or with one note, there is nothing to play yet: the class is its lessons
      if (COURSE.indexOf(u) < 2 && !u.works.length) continue;
      const some = COURSE.indexOf(u) < 3 ? 0 : 1;
      // Its exercises are in the drawers of each strand, or else in these two
      if (u.practice) expect(Object.values(u.practice).flat().length, u.id).toBeGreaterThanOrEqual(6);
      else {
        within(u.sound, some, 2, 'sound');
        within(u.technique, 2 * some, 4, 'technique');
      }
      within(u.studies, u.level === 1 ? 0 : 1, 4, 'studies');
      within(u.works, 3, 5, 'works');
    }
  });
  it('says nothing twice', () => {
    const all = COURSE.flatMap((u) => [...drills(u), ...music(u)]);
    expect(all.filter((x, i) => all.indexOf(x) !== i)).toEqual([]);
    expect(told.filter((x, i) => told.indexOf(x) !== i)).toEqual([]);
  });
  it('has exercises that exist, and that one can already play', () => {
    // The lowest and the highest note at each level: low D and high G, then high C, low C and high G, and the whole flute
    const ends: [number, number][] = [
      [62, 79],
      [62, 84],
      [60, 91],
      [60, 96],
      [60, 96],
    ];
    for (const u of COURSE)
      for (const id of drills(u)) {
        expect(read(id), id).toBeTruthy();
        const c = drillCard(id)!,
          [lo, hi] = ends[u.level - 1];
        expect(c.level, `${u.id} ${id}`).toBeLessThanOrEqual(u.level + 1);
        expect(c.range![0], `${u.id} ${id}`).toBeGreaterThanOrEqual(lo);
        expect(c.range![1], `${u.id} ${id}`).toBeLessThanOrEqual(hi);
      }
    for (const u of COURSE) expect(music(u).filter(isDrill), u.id).toEqual([]);
  });
  it('is told in both languages, in sentences', () => {
    const all = [...told, ...Object.values(NOTES)];
    for (const s of all) expect(spanish[s], s).toBeTruthy();
    for (const s of [...COURSE.flatMap((u) => [u.aim, u.listen!]), ...PATH.map((x) => x.purpose)]) {
      expect(s).toMatch(/^[A-Z].{20,}[.?!]$/);
      expect(spanish[s]).toMatch(/[.?!]$/);
    }
  });
  it('gives advice on most of its music, short and about that piece', () => {
    const pieces = COURSE.flatMap((u) => [...u.studies, ...u.works]);
    // There may be some for whoever plays on their own, too
    expect(Object.keys(NOTES).filter((id) => !pieces.includes(id) && !here(id))).toEqual([]);
    expect(Object.keys(NOTES).length).toBeGreaterThan((pieces.length * 2) / 3);
    const said = Object.values(NOTES);
    expect(new Set(said).size).toBe(said.length);
    for (const s of said) {
      expect(s.length, s).toBeLessThanOrEqual(300);
      expect(s).toMatch(/^[A-Z“].{20,}[.?!]$/);
    }
  });
});

describe.skipIf(!books)('the path', () => {
  it('goes from the easiest to the hardest, with steps that exist', () => {
    expect(PATH.length).toBeGreaterThanOrEqual(80);
    expect(PATH.filter((s) => !read(s.id))).toEqual([]);
    expect(new Set(PATH.map((s) => s.id)).size).toBe(PATH.length);
    expect(STAGES.reduce((a, b) => a + b)).toBe(PATH.length);
    const level = (i: number) =>
      STAGES.findIndex((_, n) => i < STAGES.slice(0, n + 1).reduce((a, b) => a + b)) + 1;
    expect(PATH.filter((s, i) => drillCard(s.id)!.level !== level(i)).map((s) => s.id)).toEqual([]);
  });
});

describe.skipIf(!mine || !books)('the course and the pieces', () => {
  const all = mine ? measure(DIR) : {},
    whole = (id: string) => asks(all[id] ?? cards.get(id)!.traits ?? rough(cards.get(id)!)).whole,
    // In a table, one can see what a whole course is like: COURSE_TABLE=1 npx vitest run tests/course.test.ts
    works = (u: Unit) => mean(u.works.map(whole));
  it('every piece is there, and may be published', () => {
    for (const id of COURSE.flatMap(music)) {
      expect(cards.has(id), id).toBe(true);
      expect((cards.get(id) as PieceCard & { private?: boolean }).private, id).toBeFalsy();
    }
  });
  it('what went from the app to her library is there', () => {
    expect(hers.length).toBe(122);
    expect(hers.filter((id) => !cards.has(HEAD + id))).toEqual([]);
    expect(hers.filter((id) => cards.has(id))).toEqual([]);
  });
  it('asks for more and more', () => {
    /*
     * Of the fingers, which is what can be measured. After the runs of one unit, a unit of long phrases is easy for them, and what is hard in it
     * (the breath, the colour, tuning G sharp) is not in the sum: so it may be easier than the hardest one before it, by a level and a half. In the
     * other direction it is strict: nobody should find a step that is too high.
     */
    let best = 0;
    for (const u of COURSE) {
      if (!u.works.length) continue;
      const now = works(u),
        easiest = Math.min(...u.works.map(whole));
      expect(now, `${u.id} is a step back`).toBeGreaterThan(best - 1.5);
      if (best) expect(easiest, `${u.id} is too high a step`).toBeLessThan(best + 0.7);
      best = Math.max(best, now);
    }
    const levels = [1, 2, 3, 4, 5].map((n) =>
      mean(COURSE.filter((u) => u.level === n && u.works.length).map(works)),
    );
    for (let i = 1; i < 5; i++) expect(levels[i], `level ${i + 1}`).toBeGreaterThan(levels[i - 1] + 0.5);
  });
  it('speaks of bars that exist, by the numbers of the page', () => {
    for (const [id, s] of Object.entries(NOTES)) {
      if (!here(id)) continue;
      const bars = /\bbars?\b/.test(s) ? [...s.matchAll(/\b\d+\b/g)].map((m) => +m[0]) : [];
      if (!bars.length) continue;
      const numbers = [...page(id).matchAll(/<measure [^>]*?number="(\d+)"/g)].map((m) => +m[1]);
      for (const b of bars) expect(numbers, `${id}: ${s}`).toContain(b);
    }
  });
  it.runIf(process.env.COURSE_TABLE)('as a table', () => {
    const name = (id: string) => {
      const c = cards.get(id);
      return c ? `${c.title} (${(c.composer ?? '').split(' ').at(-1)}, ${whole(id).toFixed(1)})` : id;
    };
    const rows = COURSE.map(
      (u, i) =>
        `${String(i + 1).padStart(2)}. ${u.id} · level ${u.level} · ${u.title} · ${works(u).toFixed(2)}\n` +
        `    exercises: ${drills(u)
          .map((x) => x.slice(2))
          .join(', ')}\n` +
        (u.studies.length ? `    studies: ${u.studies.map(name).join(' | ')}\n` : '') +
        `    works: ${u.works.map(name).join(' | ')}\n` +
        (u.duet ? `    duet: ${name(u.duet)}\n` : ''),
    );
    console.log(rows.join(''));
  });
});
