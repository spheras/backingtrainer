import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { measure } from '../scripts/traits';
import { COURSE, NOTES, type Unit } from '../src/core/course';
import { isDrill, read } from '../src/core/drills';
import { ES } from '../src/core/es';
import { ES_COURSE } from '../src/core/es-course';
import { drillCard } from '../src/core/exercises';
import { shelfOf } from '../src/core/guard';
import { OURS } from '../src/core/libraries';
import { asks, rough } from '../src/core/skills';
import type { PieceCard } from '../src/core/types';

/** The pieces, and those of the second library if it is on this computer: BOOKS says where, when it is not beside the project */
const DIR = 'public/content',
  BOOKS = process.env.BOOKS ?? '../.tools/backingtrainer-music/site',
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

const drills = (u: Unit) => [...u.sound, ...u.technique],
  music = (u: Unit) => [...u.studies, ...u.works, ...(u.duet ? [u.duet] : [])],
  told = COURSE.flatMap((u) => [u.title, u.aim, u.listen]),
  mean = (l: number[]) => l.reduce((a, x) => a + x, 0) / l.length;

describe('the course', () => {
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
      within(u.sound, 1, 2, 'sound');
      within(u.technique, 2, 4, 'technique');
      within(u.studies, u.level === 1 ? 0 : 1, 3, 'studies');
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
    for (const s of all) expect(ES_COURSE[s], s).toBeTruthy();
    for (const u of COURSE)
      for (const s of [u.aim, u.listen]) {
        expect(s).toMatch(/^[A-Z].{20,}[.?!]$/);
        expect(ES_COURSE[s]).toMatch(/[.?!]$/);
      }
    expect(Object.keys(ES_COURSE).filter((s) => !all.includes(s))).toEqual([]);
    // A title that is also the name of an exercise would take its Spanish
    for (const s of all) expect(ES[s], s).toBe(ES_COURSE[s]);
  });
  it('gives advice on most of its music, short and about that piece', () => {
    const pieces = COURSE.flatMap((u) => [...u.studies, ...u.works]);
    expect(Object.keys(NOTES).filter((id) => !pieces.includes(id))).toEqual([]);
    expect(Object.keys(NOTES).length).toBeGreaterThan((pieces.length * 2) / 3);
    const said = Object.values(NOTES);
    expect(new Set(said).size).toBe(said.length);
    for (const s of said) {
      expect(s.length, s).toBeLessThanOrEqual(120);
      expect(s).toMatch(/^[A-Z“].{20,}[.?!]$/);
    }
  });
});

describe.skipIf(!mine)('the course and the pieces', () => {
  const all = mine ? measure(DIR) : {},
    whole = (id: string) => asks(all[id] ?? rough(cards.get(id)!)).whole,
    // In a table, one can see what a whole course is like: COURSE_TABLE=1 npx vitest run tests/course.test.ts
    works = (u: Unit) => mean(u.works.map(whole));
  it('every piece is there, and may be published', () => {
    for (const id of COURSE.flatMap(music).filter(here)) {
      expect(cards.has(id), id).toBe(true);
      expect((cards.get(id) as PieceCard & { private?: boolean }).private, id).toBeFalsy();
    }
  });
  it('asks for more and more', () => {
    /*
     * A level spans about one point of the whole demand, so half of that is still within the same level: a unit may be that much easier than
     * the hardest one before it, no more. It needs that much: after the runs of one unit, the slow music or the new key of the next is easy
     * for the fingers, and what is hard in it (the breath, the colour, tuning G sharp) is not in the sum. In the other direction it is as
     * strict: nobody should find a step that is too high.
     */
    let best = 0;
    for (const u of COURSE) {
      const now = works(u),
        easiest = Math.min(...u.works.map(whole));
      expect(now, `${u.id} is a step back`).toBeGreaterThan(best - 0.6);
      if (best) expect(easiest, `${u.id} is too high a step`).toBeLessThan(best + 0.7);
      best = Math.max(best, now);
    }
    const levels = [1, 2, 3, 4, 5].map((n) => mean(COURSE.filter((u) => u.level === n).map(works)));
    for (let i = 1; i < 5; i++) expect(levels[i], `level ${i + 1}`).toBeGreaterThan(levels[i - 1] + 0.5);
  });
  it('speaks of bars that exist, and only where the page and the app count alike', () => {
    for (const [id, s] of Object.entries(NOTES)) {
      if (!here(id)) continue;
      const bars = /\bbars?\b/.test(s) ? [...s.matchAll(/\b\d+\b/g)].map((m) => +m[0]) : [];
      if (!bars.length) continue;
      const numbers = [...page(id).matchAll(/<measure [^>]*?number="(\d+)"/g)].map((m) => +m[1]);
      expect(numbers, `${id} begins with bar 0`).not.toContain(0);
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
