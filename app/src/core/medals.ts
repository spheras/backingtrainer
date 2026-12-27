import { dayNo } from './tutor';
import { style, STYLES } from './eras';
import { isDrill } from './drills';
import { PASSED } from './audition';
import { honours, passed, type Results } from './exam';
import { person } from './people';
import type { PieceCard, PieceState, Session } from './types';

/**
 * The medals (docs/design/exams.md): each one says something that was really done, with its steps from less to more. They are worked out from what
 * is kept of the practice, and once won they are written down: nothing takes them away. Pure; what is on view is in ui/stats/Awards.vue.
 */
export interface Medal {
  id: string;
  icon: string;
  title: string;
  /** what is counted: “{0} works” */ says: [one: string, many: string];
  steps: number[];
  have: number;
}
export interface Done {
  sessions: Session[];
  states: Record<string, PieceState>;
  card: (id: string) => Pick<PieceCard, 'composer' | 'subtitle' | 'en'> | undefined;
  exams: Results;
  /** of the works that were played for a mark, the best of each */ marks: number[];
  /** won in the games */ stars: number;
  /** units of the course that are over, and how many there are */ units: [number, number];
}
export function medals({ sessions, states, card, exams, marks, stars, units }: Done): Medal[] {
  const l = Object.values(states),
    whole = l.filter((s) => s.completed && !isDrill(s.piece)),
    cards = whole.flatMap((s) => card(s.piece) ?? []),
    days = new Set(sessions.map((s) => dayNo(s.at))),
    e = Object.values(exams),
    [over, all] = units;
  const make = (
    id: string,
    icon: string,
    title: string,
    says: [string, string],
    steps: number[],
    have: number,
  ): Medal => ({ id, icon, title, says, steps, have: Math.floor(have) });
  return [
    make('works', 'music', 'Repertoire', ['whole work', 'whole works'], [1, 5, 15, 40, 100], whole.length),
    make(
      'clean',
      'spark',
      'Clean hands',
      ['work played clean at its speed', 'works played clean at their speed'],
      [1, 5, 15, 40],
      whole.filter((s) => s.clean >= 1).length,
    ),
    make(
      'days',
      'heart',
      'Constancy',
      ['day with music', 'days with music'],
      [3, 10, 30, 100, 365],
      days.size,
    ),
    make(
      'hours',
      'metronome',
      'Hours of flight',
      ['hour of music', 'hours of music'],
      [1, 10, 50, 100, 300],
      sessions.reduce((a, s) => a + s.seconds, 0) / 3600,
    ),
    make(
      'drills',
      'tuner',
      'Technique',
      ['exercise', 'exercises'],
      [5, 25, 75, 150],
      l.filter((s) => s.completed && isDrill(s.piece)).length,
    ),
    ...(all
      ? [
          make(
            'units',
            'class',
            'The road',
            ['unit of the course', 'units of the course'],
            [...new Set([1, 5, 15, 25, all].filter((n) => n <= all))],
            over,
          ),
        ]
      : []),
    make(
      'game',
      'play',
      'Good fingers',
      ['star in the games', 'stars in the games'],
      [3, 15, 45, 120],
      stars,
    ),
    make(
      'exams',
      'pencil',
      'Exams',
      ['exam passed', 'exams passed'],
      [1, 4, 10, 20],
      e.filter((r) => passed(r)).length,
    ),
    make(
      'honours',
      'progress',
      'Honours',
      ['exam without a mistake', 'exams without a mistake'],
      [1, 5, 10, 20],
      e.filter((r) => honours(r)).length,
    ),
    make(
      'people',
      'user',
      'Good company',
      ['composer', 'composers'],
      [3, 10, 25, 50],
      new Set(cards.map((c) => person(c.composer)).filter(Boolean)).size,
    ),
    make(
      'ages',
      'library',
      'Through the ages',
      ['age of music', 'ages of music'],
      [2, 4, STYLES.length],
      new Set(cards.map(style).filter(Boolean)).size,
    ),
    make(
      'stage',
      'ear',
      'On stage',
      ['work with a pass mark', 'works with a pass mark'],
      [1, 5, 15, 40],
      marks.filter((m) => m >= PASSED).length,
    ),
  ];
}
/** The steps that are won: “works.5” -> when */
export type Won = Record<string, number>;
/** Those that were not written down yet */
export const fresh = (l: Medal[], won: Won) =>
  l.flatMap((m) =>
    m.steps.filter((n) => m.have >= n && !won[`${m.id}.${n}`]).map((n) => ({ medal: m, step: n })),
  );
/** How far it has got: the best step won, whatever was lost since, and the next one */
export function height(m: Medal, won: Won) {
  const at = m.steps.findLastIndex((n) => m.have >= n || won[`${m.id}.${n}`]);
  return { at, step: m.steps[at] as number | undefined, next: m.steps[at + 1] as number | undefined };
}
