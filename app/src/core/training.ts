import { computed } from 'vue';
import { within } from './coach';
import { asked, pieces, profile, saveProfile } from './state';
import { after, FIRST, PULSE, READING, RHYTHM, rungs, type Climb, type Ladder, type Outcome } from './ladder';
import { TIES } from './figures';
import type { Route } from './nav';
import type { PieceCard } from './types';
import { dayNo } from './tutor';
import { studyId, studyIn } from './studies';

/**
 * The training of reading and of rhythm of the student at hand (docs/design/training.md), and what it opens: the works that can be read with what
 * one knows, and studies for the instrument. What is climbed is kept with what they have studied of theory (core/studied.ts).
 */
/* ── Where one is ── */
export const climbOf = (l: Ladder): Climb => profile.value?.academy?.climbs?.[l] ?? FIRST;
const keep = async (l: Ladder, c: Climb) => {
  const p = profile.value,
    a = p?.academy ?? { lessons: [] };
  if (p) await saveProfile({ ...p, academy: { ...a, climbs: { ...a.climbs, [l]: c } } });
};
/** After a page of the rung where one is; whether one goes up */
export async function climbed(l: Ladder, o: Outcome, leap: boolean): Promise<boolean> {
  const { up, ...c } = after(l, climbOf(l), o, dayNo(Date.now()), leap);
  await keep(l, c);
  return !!up;
}
/** To begin from another rung: nobody asks why */
export const climbTo = (l: Ladder, at: number) =>
  keep(l, { ...climbOf(l), at, clean: 0, days: 0, won: undefined });
export const trainedToday = computed(() => {
  const now = dayNo(Date.now());
  return (['rhythm', 'reading'] as const).reduce((n, l) => {
    const c = climbOf(l);
    return n + (c.last === now ? (c.today ?? 0) : 0);
  }, 0);
});

/* ── What it opens ── */
/** Works where what is learnt on a rung is the hardest thing of its kind: the ones that go with the level of the student, first */
export function worksAt(
  l: Ladder,
  rung: number,
  most = 6,
  /** with a finger, any note can be reached */ all = false,
) {
  const other: Ladder = l === 'rhythm' ? 'reading' : 'rhythm',
    level = profile.value?.level ?? 1,
    can = climbOf(other).at,
    far = (c: PieceCard) =>
      Math.abs(c.level - level) * 2 +
      Math.max(0, (asked.value[c.id][other] ?? 1) - can) / 2 +
      (c.level > level + 1 ? 6 : 0);
  return pieces.value
    .filter((c) => !c.made && asked.value[c.id]?.[l] === rung && (all || within(c)))
    .map((c) => [far(c), c] as const)
    .sort((a, b) => a[0] - b[0] || a[1].title.localeCompare(b[1].title))
    .slice(0, most)
    .map((x) => x[1]);
}
/** The rung that a score is good for: its hardest thing of that kind */
export function rungOf(id: string, l: Ladder): number | undefined {
  const s = studyIn(id);
  return s ? (s.ladder === l ? s.rung : undefined) : asked.value[id]?.[l];
}
/** The next whole score to be read on a rung: a work of the catalogue, and one written for it, in turns. The same one until it has been read. */
export function pageAt(l: Ladder, rung: number, not = ''): string {
  const c = climbOf(l),
    day = dayNo(Date.now()),
    n = day * 7 + (c.last === day ? (c.today ?? 0) : 0),
    works = worksAt(l, rung, 12, true).filter((x) => x.id !== not && !x.moves);
  if (n % 2 && works.length) return works[(n >> 1) % works.length].id;
  const id = studyId({ ladder: l, rung, seed: (n * 13 + rung) % 1e6 });
  return id === not ? studyId({ ladder: l, rung, seed: (n * 13 + rung + 7) % 1e6 }) : id;
}
/** How fast its first time on the drum: at the pulse that this person has shown. Against what is written, from 0.5 to 1. */
export const paceOf = (c: Pick<PieceCard, 'bpm'>, beat: number) =>
  Math.round(Math.min(1, Math.max(0.5, ((climbOf('rhythm').pulse ?? PULSE) * beat) / c.bpm)) * 20) / 20;
/** Where a time of practice begins: with what is new, the first times on a rung, and then straight at the stand, with a whole score */
export function practice(
  ladder: Ladder,
  rung: number,
  {
    met,
    leap,
    piece,
    not,
  }: {
    met?: boolean;
    /** the test to go up at once */ leap?: boolean;
    piece?: string;
    /** the one that has just been read */ not?: string;
  } = {},
): Partial<Route> {
  const c = climbOf(ladder),
    fresh =
      ladder === 'rhythm' ? rung === TIES || !!RHYTHM[rung - 1].cells.length : !!READING[rung - 1].fresh;
  if (
    !met &&
    !leap &&
    !piece &&
    fresh &&
    c.at === rung &&
    c.clean < 2 &&
    !(c.last === dayNo(Date.now()) && c.today)
  )
    return { train: `${ladder}.${rung}.new` };
  return {
    train: `${ladder}.${rung}${leap ? '.leap' : ''}`,
    piece: piece ?? pageAt(ladder, rung, not),
    stand: true,
    hand: ladder,
    loop: null,
  };
}
/** A new study each day, and the same one all day long: one goes back to it */
export const studyToday = (ladder: Ladder, rung: number) =>
  studyId({ ladder, rung, seed: dayNo(Date.now()) % 1e6 });
/** The rungs where the matter of a topic is practised */
export const rungsAbout = (topic: string): { ladder: Ladder; rung: number }[] =>
  (['reading', 'rhythm'] as const).flatMap((ladder) =>
    rungs(ladder).flatMap((r, i) => (r.topic === topic ? [{ ladder, rung: i + 1 }] : [])),
  );
/** “rhythm.7” */
export const rungIn = (id: string): { ladder: Ladder; rung: number } | null => {
  const m = /^(rhythm|reading)\.(\d+)$/.exec(id);
  return m && +m[2] >= 1 && +m[2] <= rungs(m[1] as Ladder).length
    ? { ladder: m[1] as Ladder, rung: +m[2] }
    : null;
};
