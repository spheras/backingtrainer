import type { PieceCard, Session } from './types';
import { day, monday } from './practice';
import { ratingFor } from './verdict';
import { uidOf } from './history';

/** What the sessions tell, ready to be drawn. Days are those of the calendar of this device, so an hour more or less in March changes nothing. */
export const minutes = (l: Session[]) => l.reduce((a, s) => a + s.seconds, 0) / 60;

/** The figure of a day: the longer the practice, the longer the note */
export type Figure = 'rest' | 'eighth' | 'quarter' | 'half' | 'whole' | 'none';
export const FIGURES: [Exclude<Figure, 'rest' | 'none'>, number][] = [
  ['eighth', 10],
  ['quarter', 25],
  ['half', 45],
  ['whole', Infinity],
];
const figure = (min: number): Figure => (min > 0 ? FIGURES.find(([, top]) => min < top)![0] : 'rest');

export interface Day {
  key: string;
  date: Date;
  minutes: number;
  list: Session[];
  figure: Figure;
  /** of the month before, or the one after */ out: boolean;
}
const byDay = (sessions: Session[]) => {
  const m = new Map<string, Session[]>();
  for (const s of sessions) {
    const k = day(s.at),
      l = m.get(k);
    if (l) l.push(s);
    else m.set(k, [s]);
  }
  return m;
};
/** A month in weeks, from Monday to Sunday */
export function month(sessions: Session[], year: number, mon: number, now = Date.now()): Day[][] {
  const all = byDay(sessions),
    first = new Date(year, mon, 1),
    from = monday(first),
    today = day(now),
    out: Day[][] = [];
  for (let w = 0; w < 6; w++) {
    const week = Array.from({ length: 7 }, (_, i): Day => {
      const date = new Date(from.getFullYear(), from.getMonth(), from.getDate() + w * 7 + i, 12),
        key = day(date),
        list = all.get(key) ?? [],
        min = minutes(list),
        other = date.getMonth() !== first.getMonth();
      return {
        key,
        date,
        minutes: min,
        list,
        figure: other || key > today || (key === today && !min) ? 'none' : figure(min),
        out: other,
      };
    });
    if (week.every((d) => d.out)) break;
    out.push(week);
  }
  return out;
}

export type Span = 'days' | 'weeks' | 'months';
export interface Bar {
  from: Date;
  to: Date;
  minutes: number;
  days: number;
  works: number;
}
/** The last seven days, five weeks or twelve months: never so many that a bar is too thin for a finger */
export function bars(sessions: Session[], span: Span, now = Date.now()): Bar[] {
  const n = { days: 7, weeks: 5, months: 12 }[span],
    d = new Date(now),
    start = (i: number) =>
      span === 'days'
        ? new Date(d.getFullYear(), d.getMonth(), d.getDate() - (n - 1 - i))
        : span === 'weeks'
          ? new Date(monday(d).getFullYear(), monday(d).getMonth(), monday(d).getDate() - 7 * (n - 1 - i))
          : new Date(d.getFullYear(), d.getMonth() - (n - 1 - i), 1);
  return Array.from({ length: n }, (_, i) => {
    const from = start(i),
      to = start(i + 1),
      l = sessions.filter((s) => s.at >= from.getTime() && s.at < to.getTime());
    return {
      from,
      to: new Date(to.getTime() - 1),
      minutes: minutes(l),
      days: new Set(l.map((s) => day(s.at))).size,
      works: new Set(l.map((s) => s.piece).filter(Boolean)).size,
    };
  });
}
/** A round number for the line that helps to read the bars */
export const guide = (top: number) =>
  [5, 10, 15, 30, 60, 120, 180, 300, 600, 1200, 1800, 3000, 6000].findLast((x) => x <= top) ?? 5;

export interface Dot {
  key: string;
  at: number;
  rate: number;
  clean: boolean;
  session: Session;
}
/** Of each day, the fastest time a work was played whole; clean, if it was said or heard so */
export function trail(sessions: Session[], piece: string): Dot[] {
  const m = new Map<string, Dot>();
  for (const s of sessions.filter((x) => x.piece === piece && x.completed).sort((a, b) => a.at - b.at)) {
    const key = day(s.at),
      clean = (s.rating ?? (s.accuracy === undefined ? undefined : ratingFor(s.accuracy))) === 'clean',
      o = m.get(key);
    if (!o || +clean > +o.clean || (clean === o.clean && s.rate >= o.rate))
      m.set(key, { key, at: s.at, rate: s.rate, clean, session: s });
  }
  return [...m.values()];
}
/** The fastest clean time through; if there is none, the fastest */
export const fastest = (l: Dot[]) =>
  Math.max(0, ...(l.some((d) => d.clean) ? l.filter((d) => d.clean) : l).map((d) => d.rate));
/** Bar by bar, the mistakes the microphone heard in a work */
export function resists(sessions: Session[], piece: string, bars: number): { bad: number[]; heard: number } {
  const bad = Array.from({ length: bars }, () => 0);
  let heard = 0;
  for (const s of sessions)
    if (s.piece === piece)
      for (const t of s.takes ?? [])
        if (t.heard) {
          heard++;
          for (const [b, n] of Object.entries(t.heard.bad ?? {})) if (+b < bars) bad[+b] += n;
        }
  return { bad, heard };
}

/** Practice shared out by what each work is, the most played first */
export function shares(
  sessions: Session[],
  of: (s: Session) => string | undefined,
): { name: string; minutes: number; works: number }[] {
  const m = new Map<string, { sec: number; works: Set<string> }>();
  for (const s of sessions) {
    const k = of(s);
    if (!k) continue;
    const x = m.get(k) ?? { sec: 0, works: new Set() };
    x.sec += s.seconds;
    x.works.add(s.piece);
    m.set(k, x);
  }
  return [...m]
    .map(([name, x]) => ({ name, minutes: x.sec / 60, works: x.works.size }))
    .sort((a, b) => b.minutes - a.minutes || (a.name < b.name ? -1 : 1));
}

/** The sessions as a table for a spreadsheet. The heads come translated; those that read a comma as a decimal want a semicolon between cells. */
export function csv(
  sessions: Session[],
  card: (id: string) => Pick<PieceCard, 'title' | 'composer'> | undefined,
  say: (en: string) => string,
  comma = false,
): string {
  const sep = comma ? ';' : ',',
    num = (x: number) => (comma ? String(x).replace('.', ',') : String(x)),
    // A cell that begins like a formula would be worked out by the spreadsheet
    cell = (x: string) => {
      const s = /^[=+\-@\t\r]/.test(x) && !/^-?[\d.,]+$/.test(x) ? `'${x}` : x;
      return /["\n\r]/.test(s) || s.includes(sep) ? `"${s.replace(/"/g, '""')}"` : s;
    };
  const heads = ['Day', 'Time', 'Minutes', 'Work', 'Composer', 'Speed (%)', 'From bar', 'To bar', 'Whole'];
  heads.push('How it went', 'Right notes (%)', 'Note', 'Session');
  const rows = [...sessions]
    .sort((a, b) => a.at - b.at)
    .map((s) => {
      const c = card(s.piece),
        d = new Date(s.at),
        app = !s.manual;
      return [
        day(s.at),
        `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`,
        num(Math.round(s.seconds / 6) / 10),
        c?.title ?? (s.title || say('Without the app')),
        say(c?.composer ?? ''),
        app ? num(Math.round(s.rate * 100)) : '',
        app ? num(s.from + 1) : '',
        app ? num(s.to + 1) : '',
        app ? say(s.completed ? 'Yes' : 'In part') : '',
        s.rating ? say({ lost: 'I got lost', some: 'A few slips', clean: 'Clean' }[s.rating]) : '',
        s.accuracy === undefined ? '' : num(Math.round(s.accuracy * 100)),
        s.note ?? '',
        uidOf(s),
      ];
    });
  return [heads.map(say), ...rows].map((r) => r.map(cell).join(sep)).join('\r\n') + '\r\n';
}
