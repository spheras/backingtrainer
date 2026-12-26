import type { PieceState, Session } from './types';
import { applySession, newState } from './practice';

/** Editing the past without breaking it: how sessions are told apart, joined with those of a copy, and what hangs from them made again. No storage here. */

/** The name of a session for ever: moving it to another day does not make it another one */
export const uidOf = (s: Session) => s.uid ?? `${s.profile}/${s.at}/${s.piece}`;

/** What the sessions say of a piece */
const told = (profile: string, piece: string, sessions: Session[]) =>
  sessions
    .filter((s) => s.piece === piece && s.profile === profile)
    .sort((a, b) => a.at - b.at)
    .reduce(applySession, newState(profile, piece));

/**
 * The state of a piece when its sessions change from `before` to `after`. The choices of the player (speed, passage, favourite, voice, heat)
 * stay; the sums are made again. If the state knew of something that no session tells, that is not lost either.
 */
export function rebuild(st: PieceState, before: Session[], after: Session[]): PieceState {
  const was = told(st.profile, st.piece, before),
    is = told(st.profile, st.piece, after),
    sum = (k: 'plays' | 'completed' | 'seconds') => is[k] + Math.max(0, st[k] - was[k]),
    top = (k: 'best' | 'clean' | 'stars') => (st[k] > was[k] ? Math.max(st[k], is[k]) : is[k]);
  return {
    ...st,
    plays: sum('plays'),
    completed: sum('completed'),
    seconds: sum('seconds'),
    best: top('best'),
    clean: top('clean'),
    stars: top('stars'),
    last: st.last > was.last ? Math.max(st.last, is.last) : is.last,
    acc: is.acc ?? (was.acc === undefined ? st.acc : undefined),
  };
}

export interface Merge {
  add: Session[];
  change: Session[];
  drop: Session[];
  same: number;
}
/** What a copy brings. Of the same session, the one changed last stays; what was deleted on either side stays deleted. */
export function merge(here: Session[], there: Session[], goneHere: string[], goneThere: string[]): Merge {
  const mine = new Map(here.map((s) => [uidOf(s), s])),
    gone = new Set([...goneHere, ...goneThere]),
    out: Merge = { add: [], change: [], drop: [], same: 0 },
    seen = new Set<string>();
  for (const s of there) {
    const u = uidOf(s),
      m = mine.get(u);
    if (gone.has(u) || seen.has(u)) continue;
    seen.add(u);
    const { id: _, ...rest } = s;
    if (!m) out.add.push(rest);
    else if ((s.edited ?? 0) > (m.edited ?? 0)) out.change.push({ ...rest, id: m.id });
    else out.same++;
  }
  out.drop = goneThere.flatMap((u) => mine.get(u) ?? []);
  return out;
}
