/* What a student has done in the class of reading and theory (core/theory.ts). Pure. */
/** What is kept of a student */
export interface Studied {
  /** the unit where they began: those before it are not proposed */ from?: string;
  lessons: string[];
  /** units passed by hand */ known?: string[];
}

/** Two copies of the same student: what was learnt on either side */
export const alike = (a?: Studied, b?: Studied): Studied | undefined =>
  a && b
    ? {
        ...((a.from ?? b.from) && { from: a.from ?? b.from }),
        lessons: [...new Set([...a.lessons, ...b.lessons])],
        ...((a.known || b.known) && { known: [...new Set([...(a.known ?? []), ...(b.known ?? [])])] }),
      }
    : (a ?? b);
