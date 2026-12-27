import { higher, type Climb, type Ladder } from './ladder';
/* What a student has done in the class of reading and theory (core/theory.ts). Pure. */
/** What is kept of a student */
export interface Studied {
  /** the unit where they began: those before it are not proposed */ from?: string;
  lessons: string[];
  /** topics that they say they know, without a test of ours */ known?: string[];
  /** the last day on which a lesson was finished (dayNo) */ day?: number;
  /** there is nothing left of the course */ whole?: boolean;
  /** how far they are in the training (core/training.ts) */ climbs?: Partial<Record<Ladder, Climb>>;
}

/** Two copies of the same student: what was learnt on either side */
export const alike = (a?: Studied, b?: Studied): Studied | undefined =>
  a && b
    ? {
        ...((a.from ?? b.from) && { from: a.from ?? b.from }),
        lessons: [...new Set([...a.lessons, ...b.lessons])],
        ...((a.known || b.known) && { known: [...new Set([...(a.known ?? []), ...(b.known ?? [])])] }),
        ...((a.day || b.day) && { day: Math.max(a.day ?? 0, b.day ?? 0) }),
        ...((a.whole || b.whole) && { whole: true }),
        ...((a.climbs || b.climbs) && {
          climbs: Object.fromEntries(
            (['rhythm', 'reading'] as const).flatMap((l) => {
              const c = higher(a.climbs?.[l], b.climbs?.[l]);
              return c ? [[l, c]] : [];
            }),
          ),
        }),
      }
    : (a ?? b);
