import type { PieceState, Rating, Session } from './types';

export const LEVELS = ['', 'Primeras notas', 'Fácil', 'Intermedio', 'Avanzado', 'Reto'];
export const RATINGS: Record<Rating, string> = {
  lost: 'Me he perdido',
  some: 'Con algún fallo',
  clean: 'Limpia',
};

export const newState = (profile: string, piece: string): PieceState => ({
  key: `${profile}/${piece}`,
  profile,
  piece,
  rate: 1,
  plays: 0,
  completed: 0,
  seconds: 0,
  last: 0,
  best: 0,
  clean: 0,
  stars: 0,
  fav: false,
  heat: {},
});

/** Stars reward finishing: slowly, at full speed, and at full speed without the guide flute */
export function starsFor(s: Pick<Session, 'completed' | 'rate' | 'solo'>): number {
  if (!s.completed) return 0;
  if (s.rate < 0.98) return 1;
  return s.solo ? 2 : 3;
}

export function applySession(st: PieceState, s: Session): PieceState {
  const n = { ...st, heat: { ...st.heat } };
  n.plays++;
  n.seconds += s.seconds;
  n.last = s.at;
  n.rate = s.rate;
  if (s.completed) {
    n.completed++;
    n.best = Math.max(n.best, s.rate);
    n.stars = Math.max(n.stars, starsFor(s));
    if (s.rating === 'clean') n.clean = Math.max(n.clean, s.rate);
  }
  return n;
}

/** What to try next, from how it went */
export function nextRate(rate: number, rating: Rating): number {
  const step = rating === 'clean' ? (rate < 0.8 ? 0.1 : 0.05) : rating === 'lost' ? -0.15 : 0;
  return Math.round(Math.min(1.3, Math.max(0.4, rate + step)) * 100) / 100;
}

/** Local calendar day, as a sortable string */
export const day = (t: number | Date) => {
  const d = new Date(t);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};
export const monday = (t: number | Date) => {
  const d = new Date(t);
  d.setHours(0, 0, 0, 0);
  d.setDate(d.getDate() - ((d.getDay() + 6) % 7));
  return d;
};

export function perDay(
  sessions: Session[],
  days: number,
  now = Date.now(),
): { day: string; date: Date; minutes: number }[] {
  const sum = new Map<string, number>();
  for (const s of sessions) sum.set(day(s.at), (sum.get(day(s.at)) ?? 0) + s.seconds / 60);
  return Array.from({ length: days }, (_, k) => {
    const d = new Date(now);
    d.setHours(12, 0, 0, 0);
    d.setDate(d.getDate() - (days - 1 - k));
    return { day: day(d), date: d, minutes: sum.get(day(d)) ?? 0 };
  });
}

/** The stretch of bars that was repeated most, widened to a playable passage */
export function hardest(heat: Record<number, number>, bars: number): [number, number] | null {
  const top = Object.entries(heat)
    .map(([k, v]) => [+k, v])
    .sort((a, b) => b[1] - a[1] || a[0] - b[0])[0];
  if (!top || top[1] < 3) return null;
  let [a, b] = [top[0], top[0]];
  while (b - a < 3) {
    const l = a > 0 ? (heat[a - 1] ?? 0) : -1,
      r = b < bars - 1 ? (heat[b + 1] ?? 0) : -1;
    if (l < 0 && r < 0) break;
    if (l > r) a--;
    else b++;
  }
  return [a, b];
}

/** From the middle of November to the sixth of January */
export function christmas(now = new Date()) {
  const m = now.getMonth() + 1,
    d = now.getDate();
  return m === 12 || (m === 11 && d >= 15) || (m === 1 && d <= 6);
}

/** Suggestions for the home screen: unfinished first, then new ones at the level of the player. With a day, those of equal merit take turns */
export function suggest<T extends { id: string; level: number; kids: boolean }>(
  cards: T[],
  states: Record<string, PieceState | undefined>,
  level: number,
  n = 6,
  kids = false,
  day = 0,
): T[] {
  const score = (c: T) => {
    const s = states[c.id];
    const far = Math.abs(c.level - level);
    return (
      (s ? (s.completed ? 6 : 1) : 2) + far * 2 + (c.level > level + 1 ? 5 : 0) + (c.kids && !kids ? 3 : 0)
    );
  };
  const turn = (id: string) => {
    let h = (day * 2654435761) >>> 0;
    for (const x of id) h = Math.imul(h ^ x.charCodeAt(0), 16777619) >>> 0;
    h ^= h >>> 15;
    return (Math.imul(h, 2246822519) >>> 0) / 2 ** 32;
  };
  return [...cards]
    .map((c, i) => ({ c, k: score(c) + (day ? turn(c.id) : i / 1000) }))
    .sort((a, b) => a.k - b.k)
    .slice(0, n)
    .map((x) => x.c);
}
