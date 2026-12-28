import type { Hearing, Nudge, PieceCard, Rating, Session, Slot } from './types';
import { nextRate, starsFor } from './practice';
import { asks, SKILLS, type Asks, type Skill, type Traits } from './skills';
import { ratingFor } from './verdict';

/**
 * The tutor: how far the player has got, and what to propose. The past goes in and a proposal comes out: no clock, no storage, no chance.
 * The sessions are the only truth. All of this is worked out again from them, so they can be changed, deleted and brought from elsewhere,
 * and so can these numbers. The reasons for each one: docs/design/tutor.md. The net for whoever changes them: tests/tutor.sim.test.ts.
 */
export const C = {
  /** a work that asks for just what the player has comes out 90 % right; one level over, 67 % */ sure: 2.2,
  steep: 1.5,
  /** how much the hardest side of a work rules over the others */ sharp: 3,
  /** a new work is at the level of the player or a touch above, */ target: 0.1,
  width: 0.5,
  /** and none of its sides goes further than this */ over: 0.6,
  /** the estimate learns quickly at first, and slowly later */ most: 1.6,
  least: 0.3,
  half: 4,
  /** each time the plays of a work double, it is worth this much of a level, for that work */ known: 0.3,
  knownMost: 0.9,
  /** nothing over this proves anything: the microphone errs, and so does everybody */ top: 0.95,
  /** notes of a side needed to say something of it */ few: 5,
  /** how often something learnt comes back, in days: at first, at most, and times what after each visit */ first: 3,
  longest: 120,
  again: { clean: 2.2, some: 1.3, lost: 0.5 } as Record<Rating, number>,
  /** days of rest for a work that is stuck, and days without getting further for that */ rest: 10,
  stuck: 3,
  /** days away after which what was known of the player counts half */ away: 30,
  /** practice, in seconds, that makes a work one of the player's */ mine: 180,
};
/** What works of each level ask for: the third quartile of the catalogue of December 2026. Fixed, so that nobody's level moves when the catalogue does. */
const USUAL: Asks[] = [
  { whole: 1.8, high: 1, low: 2, keys: 1.5, fingers: 2.3, rhythm: 2.1, leaps: 1.47, stamina: 2.67 },
  { whole: 2.7, high: 2, low: 2, keys: 1.69, fingers: 3.04, rhythm: 2.35, leaps: 2.1, stamina: 2.67 },
  { whole: 3.7, high: 2, low: 2, keys: 2.32, fingers: 3.44, rhythm: 2.35, leaps: 2.5, stamina: 2.96 },
  { whole: 4.9, high: 3.6, low: 2, keys: 2.68, fingers: 3.5, rhythm: 2.48, leaps: 3.14, stamina: 3.2 },
  { whole: 5.87, high: 3.6, low: 2, keys: 3.48, fingers: 3.87, rhythm: 2.35, leaps: 3.86, stamina: 4.34 },
];
const clamp = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));

export interface Student {
  /** the level, and how much has been seen to say so */ whole: { v: number; n: number };
  /** each side, as how far it is from the usual at that level: a wrong level does not spoil them */ side: Record<
    Skill,
    { d: number; n: number }
  >;
}
/** What somebody at this level usually manages of a side */
export function usual(whole: number, s: Skill): number {
  let i = 1;
  while (i < USUAL.length - 1 && USUAL[i].whole < whole) i++;
  const a = USUAL[i - 1],
    b = USUAL[i];
  return a[s] + clamp((whole - a.whole) / (b.whole - a.whole), 0, 1) * (b[s] - a[s]);
}
export const start = (level: number): Student => ({
  whole: { v: USUAL[clamp(level, 1, 5) - 1].whole, n: 0 },
  side: Object.fromEntries(SKILLS.map((s) => [s, { d: 0, n: 0 }])) as Student['side'],
});
export const has = (st: Student, s: 'whole' | Skill) =>
  s === 'whole' ? st.whole.v : clamp(usual(st.whole.v, s) + st.side[s].d, 0.5, 5.5);

const familiar = (times: number) => Math.min(C.knownMost, C.known * Math.log2(1 + times));
/** Share of right notes to expect, from how far over the player it is */
export const chance = (gap: number) => 1 / (1 + Math.exp(C.steep * gap - C.sure));
export interface Gap {
  /** how far over the player the work is, its hardest side counting most */ all: number;
  by: Asks;
  asks: Asks;
  /** the side that is furthest over the player */ hardest: Skill;
}
export function gapOf(st: Student, t: Traits, rate = 1, times = 0): Gap {
  const a = asks(t, rate),
    by = {} as Asks;
  let sum = 0,
    weight = 0,
    hardest: Skill = 'high';
  for (const s of ['whole', ...SKILLS] as const) {
    const g = (by[s] = a[s] - has(st, s)),
      w = Math.exp(C.sharp * g);
    sum += w * g;
    weight += w;
    if (s !== 'whole' && g > by[hardest]) hardest = s;
  }
  return { all: sum / weight - familiar(times), by, asks: a, hardest };
}

/* ── What a time through teaches ─────────────────────── */
/** A child is not asked: the third star (at full speed, with no help) only tells that it was not too hard */
type Said = Rating | 'stars';
const RANGE: Record<Said, [number, number]> = {
    clean: [C.top, 1],
    some: [0.75, C.top],
    lost: [0, 0.75],
    stars: [0.85, 1],
  },
  /** the share right that each word stands for */ WORTH: Record<Said, number> = {
    clean: 0.96,
    some: 0.85,
    lost: 0.6,
    stars: 0.96,
  };
export interface Evidence {
  rate: number;
  /** times it had been played before */ times: number;
  /** 0 to 1 */ right: number;
  /** said by the player: a range, that speaks of the level and never of its sides */ said?: Said;
  heard?: Hearing;
}
/** `sides`: also learn how each of them goes, from the microphone */
export function learn(st: Student, t: Traits, x: Evidence, sides = true) {
  const g = gapOf(st, t, x.rate, x.times),
    /** the tenth time speaks of the work, not of the player */ once = 1 / (1 + x.times / 2),
    pace = (n: number) => Math.max(C.least, C.most / (1 + n / C.half)) * once,
    cap = (y: number) => Math.min(C.top, y),
    hoped = cap(chance(g.all)),
    /** easy works never prove much */ lift = (d: number) =>
      d > 0 ? d * clamp((g.asks.whole + 1 - st.whole.v) / 0.5, 0, 1) : d,
    move = (d: number, seen: number) => {
      st.whole.v = clamp(st.whole.v + pace(st.whole.n) * lift(d), 0.5, 6);
      st.whole.n += seen * once;
    };
  if (x.said) {
    const [lo, hi] = RANGE[x.said];
    move(hoped < lo ? lo - hoped : hoped > hi ? hi - hoped : 0, 0.6);
    return;
  }
  const h = x.heard,
    judged = h ? h.ok + h.wrong + h.missing : 1;
  // The sides are compared with one another: a bad day, or a bad microphone, is nobody's weak side
  const l =
    h?.by && sides
      ? SKILLS.flatMap((s) => {
          const [ok, n] = h.by![s] ?? [0, 0];
          return n < C.few
            ? []
            : [{ s, w: Math.min(1, n / 20), r: cap(ok / n) - cap(chance(g.by[s] - familiar(x.times))) }];
        })
      : [];
  const mean = l.reduce((a, z) => a + z.r * z.w, 0) / (l.reduce((a, z) => a + z.w, 0) || 1);
  // What it could not hear well makes the rest worth less
  move((cap(x.right) - hoped) * (h ? judged / Math.max(1, judged + h.doubt) : 1), 1);
  for (const { s, w, r } of l) {
    const side = st.side[s];
    side.d = clamp(side.d + pace(side.n) * w * (r - mean), -1.5, 1.5);
    side.n += w * once;
  }
}

/* ── The life of a work ──────────────────────────────── */
export interface Life {
  /** `working` is what the player is on, and `learnt`, an old friend */ now: 'tried' | 'working' | 'learnt';
  times: number;
  seconds: number;
  first: number;
  last: number;
  /** the speed to play it at next */ rate: number;
  /** the last time through: speed, share right, and whether that was heard or said */ took?: {
    rate: number;
    right: number;
    heard: boolean;
  };
  /** days between visits once it is learnt */ every: number;
  /** when it was learnt */ learnt?: number;
  /** asleep until this day */ until?: number;
  /** days played clean, and almost, at full speed */ clean: number[];
  near: number[];
  /** the best of each day: right × speed */ best: [day: number, worth: number][];
}
const birth = (at: number): Life => ({
  now: 'tried',
  times: 0,
  seconds: 0,
  first: at,
  last: at,
  rate: 1,
  every: C.first,
  clean: [],
  near: [],
  best: [],
});
/** Local days, one after another whatever the clocks do */
export const dayNo = (at: number) => {
  const d = new Date(at);
  return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5);
};
/** `right`: how it came out, if it was played whole and something is known of that */
export function live(
  l: Life,
  s: Pick<Session, 'at' | 'rate' | 'seconds' | 'completed' | 'slot'>,
  right: number | null,
  heard = false,
) {
  const day = dayNo(s.at),
    before = dayNo(l.last);
  l.times++;
  l.seconds += s.seconds;
  l.last = s.at;
  if (l.now === 'tried' && (s.completed || s.slot === 'work' || l.seconds >= C.mine)) l.now = 'working';
  if (!s.completed) {
    if (!l.took) l.rate = s.rate;
    return;
  }
  if (right === null) {
    l.rate = s.rate;
    return;
  }
  const how = ratingFor(right);
  l.took = { rate: s.rate, right, heard };
  if (l.now === 'learnt') {
    if (before !== day) l.every = clamp(l.every * C.again[how], 2, C.longest);
    return;
  }
  l.rate = Math.min(Math.max(1, s.rate), nextRate(s.rate, how));
  if (s.rate >= 0.95) {
    if (right >= 0.95 && !l.clean.includes(day)) l.clean.push(day);
    if (right >= 0.9 && !l.near.includes(day)) l.near.push(day);
  }
  const worth = right * Math.min(1, s.rate),
    today = l.best.at(-1);
  if (today?.[0] === day) today[1] = Math.max(today[1], worth);
  else l.best.push([day, worth]);
  // Two clean days, or three nearly clean ones, so that a microphone that errs holds nobody back
  if (l.clean.length >= 2 || l.near.length >= 3) {
    l.now = 'learnt';
    l.learnt = s.at;
    return;
  }
  const top = (b: Life['best']) => Math.max(...b.map((x) => x[1]));
  if (l.best.length >= 2 * C.stuck && top(l.best.slice(-C.stuck)) - top(l.best.slice(0, -C.stuck)) < 0.02) {
    l.until = day + C.rest;
    l.best = [];
  }
}

/* ── The whole past ──────────────────────────────────── */
export interface Past {
  student: Student;
  /** the name of the level, 1 to 5: it does not flicker when the number is on the edge */ level: number;
  lives: Record<string, Life>;
  /** the level at the end of each day that moved it */ steps: { at: number; v: number; learnt: string[] }[];
}
export interface Work {
  traits: Traits;
  kids?: boolean;
}
/** How a time through came out, from the best witness there is. When the player corrects the microphone, the player is right. */
export function verdict(s: Session, kids = false): { right: number; said?: Said; heard?: Hearing } | null {
  if (!s.completed || s.manual) return null;
  if (s.accuracy !== undefined && (!s.rating || !s.edited || s.rating === ratingFor(s.accuracy)))
    return { right: s.accuracy, heard: s.takes?.findLast((t) => t.whole && t.heard)?.heard };
  const said = s.rating ?? (kids ? (starsFor(s) === 3 ? 'stars' : 'some') : undefined);
  return said ? { right: WORTH[said], said } : null;
}
export function replay(
  sessions: Session[],
  work: (id: string) => Work | undefined,
  level: number,
  nudges: Nudge[] = [],
  sides = true,
): Past {
  const student = start(level),
    lives: Past['lives'] = {},
    steps: Past['steps'] = [],
    { whole } = student;
  let name = clamp(Math.floor(whole.v), 1, 5),
    last = 0;
  const mark = (at: number, learnt?: string) => {
      const p = steps.at(-1);
      name = clamp(whole.v >= name + 1.15 || whole.v < name - 0.15 ? Math.floor(whole.v) : name, 1, 5);
      if (p && dayNo(p.at) === dayNo(at)) {
        p.v = whole.v;
        if (learnt) p.learnt.push(learnt);
      } else if (learnt || !p || Math.abs(p.v - whole.v) > 1e-6)
        steps.push({ at, v: whole.v, learnt: learnt ? [learnt] : [] });
    },
    say = (n: Nudge) => {
      if ('to' in n) whole.v = start(n.to).whole.v;
      else whole.v = clamp(whole.v + n.by, 1, 6);
      whole.n = Math.min(whole.n, 2); // and from here on it listens afresh
      name = clamp(Math.floor(whole.v), 1, 5);
      mark(n.at);
    };
  const past = sessions.filter((s) => s.piece && !s.skip).sort((a, b) => a.at - b.at),
    said = [...nudges].sort((a, b) => a.at - b.at);
  for (const s of past) {
    while (said.length && said[0].at <= s.at) say(said.shift()!);
    if (last && s.at - last > C.away * 864e5) {
      whole.n /= 2;
      for (const k of SKILLS) student.side[k].n /= 2;
    }
    last = s.at;
    const w = work(s.piece),
      l = (lives[s.piece] ??= birth(s.at)),
      v = verdict(s, w?.kids),
      known = l.now === 'learnt';
    if (w && v) {
      if (!steps.length) mark(s.at - 1);
      learn(student, w.traits, { ...v, rate: s.rate, times: l.times }, sides);
      // At first sight, at full speed and with hardly a slip: that work was under the player. It soon finds who said less than they know
      if (!v.said && !l.times && s.rate >= 0.98 && v.right >= C.top)
        whole.v = Math.max(whole.v, Math.min(whole.v + 0.5, asks(w.traits).whole + 0.4));
    }
    live(l, s, v && v.right, !!v && !v.said);
    // A work learnt is a proof: the level is never left more than half a step under it. Stars are not: they come by finishing
    if (w && v && v.said !== 'stars' && l.now === 'learnt')
      whole.v = Math.max(whole.v, asks(w.traits).whole - 0.5);
    if (v) mark(s.at, l.now === 'learnt' && !known ? s.piece : undefined);
  }
  said.forEach(say);
  return { student, level: name, lives, steps };
}

/* ── What to propose ─────────────────────────────────── */
export type Reason =
  | 'begin' // nothing is known yet but what the player said
  | 'reach' // new: where it stands, and what will be the work
  | 'focus' // new: it asks for the side that lags behind
  | 'change' // new: nothing like the last ones
  | 'few' // new, though the best there is does not fit well
  | 'faster'
  | 'once-more' // clean at full speed, but only one day
  | 'same'
  | 'slower'
  | 'no-slower' // it went wrong, but not because of the speed
  | 'unfinished'
  | 'back-to' // it was left a while ago, or has been resting
  | 'since' // something learnt, that is due
  | 'welcome'; // something learnt, after a time away
export interface Proposal {
  slot: 'work' | 'new' | 'friend';
  piece: string;
  rate: number;
  why: Reason;
  gap: Gap;
  /** the right notes to expect at that speed */ chance: number;
}
export interface Candidate {
  card: PieceCard;
  traits: Traits;
}
export interface Now {
  /** see dayNo */ day: number;
  student: Student;
  lives: Record<string, Life>;
  kids: boolean;
  season: boolean;
  no?: Set<string>;
  /** ids put off, and until which day */ later?: Record<string, number>;
  /** share of the player's time, by collection */ taste?: Record<string, number>;
  flute?: boolean;
  /** the side to work on. Only from the microphone (see `weak`) */ focus?: Skill | null;
  /** seconds a new work may last */ room?: number;
}
export const CAROLS = 'Christmas';
const FLUTE = ['Solo flute', 'Studies', 'Sonatas', 'Flute duets', 'Arrangements', 'Counterpoint'];
/** Works of equal merit take turns, day by day */
const turn = (id: string, day: number) => {
  let h = Math.imul(day + 1, 2654435761) >>> 0;
  for (const x of id) h = Math.imul(h ^ x.charCodeAt(0), 16777619) >>> 0;
  return ((h ^ (h >>> 15)) >>> 0) / 2 ** 32;
};
/** The side that lags most behind the usual at that level. Without a microphone there is no telling, and nothing is said. */
export function weak(st: Student): Skill | null {
  const s = SKILLS.filter((k) => st.side[k].n >= 1.5).sort((a, b) => st.side[a].d - st.side[b].d)[0];
  return s && st.side[s].d < -0.25 ? s : null;
}
const wanted = (c: Candidate, n: Now) =>
  !n.no?.has(c.card.id) &&
  !((n.later?.[c.card.id] ?? 0) > n.day) &&
  (n.season || c.card.collection !== CAROLS) &&
  (n.kids ? c.card.kids : !c.card.kids);

/** The fastest speed at which most of it should come out; if going slower does not help (the key, the high notes), no slower than needed */
export function startRate(st: Student, t: Traits, times = 0): number {
  const p: [rate: number, chance: number][] = [];
  for (const r of [1, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6]) {
    const x = chance(gapOf(st, t, r, times).all);
    if (x >= 0.85) return r;
    p.push([r, x]);
  }
  const top = Math.max(...p.map((x) => x[1]));
  return p.find((x) => x[1] >= top - 0.02)![0];
}

/** New works, the best first; no more than anybody would look at */
export function rank(all: Candidate[], n: Now): Proposal[] {
  const recent = Object.entries(n.lives)
      .sort((a, b) => b[1].first - a[1].first)
      .slice(0, 5)
      .flatMap(([id]) => all.find((c) => c.card.id === id)?.card ?? []),
    begun = Object.keys(n.lives).length > 0;
  return all
    .filter(
      (c) =>
        wanted(c, n) &&
        !c.card.imported &&
        (n.lives[c.card.id]?.now ?? 'tried') === 'tried' &&
        c.card.duration <= (n.room ?? 600),
    )
    .map((c) => {
      const g = gapOf(n.student, c.traits),
        most = g.by[g.hardest],
        fit =
          Math.exp(-(((g.by.whole - C.target) / C.width) ** 2)) *
          Math.exp(-((Math.max(0, most - C.over) / 0.4) ** 2)),
        focus = n.focus ? clamp(1 - Math.abs(g.by[n.focus] - 0.3) / 0.6, 0, 1) : 0,
        same = recent.length
          ? recent.reduce(
              (a, r) =>
                a +
                (+(r.composer === c.card.composer) +
                  +(r.collection === c.card.collection) +
                  +(r.keyName === c.card.keyName)) /
                  3,
              0,
            ) / recent.length
          : 0;
      const merit =
        0.5 * fit +
        0.15 * focus +
        0.15 * (1 - same) +
        0.1 * (n.taste?.[c.card.collection] ?? 0) +
        0.05 * +(!!n.flute && FLUTE.includes(c.card.collection)) +
        0.05 * turn(c.card.id, n.day);
      const why: Reason =
        fit < 0.25
          ? 'few'
          : !begun
            ? 'begin'
            : focus > 0.5
              ? 'focus'
              : same < 0.15 && recent.length > 1
                ? 'change'
                : 'reach';
      return { merit, c, g, why };
    })
    .sort((a, b) => b.merit - a.merit)
    .slice(0, 24)
    .map(({ c, g, why }) => {
      const rate = startRate(n.student, c.traits);
      return {
        slot: 'new',
        piece: c.card.id,
        rate,
        why,
        gap: g,
        chance: chance(gapOf(n.student, c.traits, rate).all),
      };
    });
}

/** What the player is on, the last one played first; what was left weeks ago, after */
export function ongoing(all: Candidate[], n: Now): Proposal[] {
  return all
    .flatMap((c) => {
      const l = n.lives[c.card.id];
      if (l?.now !== 'working' || !wanted(c, n) || (l.until ?? 0) > n.day) return [];
      const old = n.day - dayNo(l.last) > 21,
        at = (r: number) => gapOf(n.student, c.traits, r, l.times),
        t = l.took;
      let rate = l.rate,
        why: Reason = 'unfinished';
      if (t) {
        const how = ratingFor(t.right);
        why = how === 'clean' ? (rate > t.rate ? 'faster' : 'once-more') : how === 'some' ? 'same' : 'slower';
        if (why === 'slower' && t.rate <= 1 && chance(at(rate).all) - chance(at(t.rate).all) < 0.03) {
          why = 'no-slower';
          rate = t.rate;
        }
      }
      if (old || l.until) why = why === 'unfinished' ? why : 'back-to';
      const gap = at(rate);
      return [
        {
          slot: 'work' as const,
          piece: c.card.id,
          rate,
          why,
          gap,
          chance: chance(gap.all),
          old,
          last: l.last,
        },
      ];
    })
    .sort((a, b) => +a.old - +b.old || b.last - a.last);
}

/** What was learnt and is due, the one that has waited longest for its turn first. `any`: due or not, the best known first. */
export function friends(all: Candidate[], n: Now, any = false): Proposal[] {
  return all
    .flatMap((c) => {
      const l = n.lives[c.card.id];
      if (l?.now !== 'learnt' || !wanted(c, n)) return [];
      const due = (n.day - dayNo(l.last)) / l.every,
        gap = gapOf(n.student, c.traits, 1, l.times);
      if (!any && due < 1) return [];
      return [
        {
          slot: 'friend' as const,
          piece: c.card.id,
          rate: 1,
          why: (any ? 'welcome' : 'since') as Reason,
          gap,
          chance: chance(gap.all),
          k: any ? l.every : due,
        },
      ];
    })
    .sort((a, b) => b.k - a.k);
}

/** Three proposals, in order: go on with something, something new, an old friend. What is missing is filled with more new works, so there is always a choice. */
export interface Offer extends Proposal {
  /** its place, for `skip` */ key: string;
  /** how many others could take it */ others: number;
}
/** The movements of one work are not offered side by side */
const whole = (id: string) => id.replace(/-\d+$/, '');
export function offer(
  all: Candidate[],
  n: Now,
  skip: Partial<Record<string, number>> = {},
  away = false,
): Offer[] {
  const on = ongoing(all, n),
    due = friends(all, n),
    old = away
      ? (due.length ? due : friends(all, n, true)).map((p) => ({ ...p, why: 'welcome' as Reason }))
      : due,
    mine = new Set([...on, ...old].map((p) => whole(p.piece))),
    fresh = rank(all, n).filter((p) => {
      const w = whole(p.piece);
      return !mine.has(w) && mine.add(w);
    }),
    out: Offer[] = [];
  const add = (l: Proposal[], key: string) => {
    if (l.length) out.push({ ...l[(skip[key] ?? 0) % l.length], key, others: l.length - 1 });
  };
  const friend = () =>
    add(
      old.filter((p) => !out.some((o) => whole(o.piece) === whole(p.piece))),
      'friend',
    );
  // After some time away, first something that is known
  if (away) friend();
  add(on, 'work');
  // Each place has new works of its own, so that asking for another in one leaves the rest as they are; and only the best few, that further down do not suit the player
  const places = 3 - out.length - +(!away && old.length > 0),
    few = fresh.slice(0, Math.max(12, places * 6));
  for (let i = 0; i < places; i++)
    add(
      few.filter((_, k) => k % places === i),
      i ? `new${i + 1}` : 'new',
    );
  if (!away) friend();
  return out;
}

export const slotOf = (p: Proposal): Slot => (p.slot === 'friend' ? 'friend' : 'work');
