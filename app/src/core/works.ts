import type { PieceCard, PieceState } from './types';
import { t } from './i18n';

/** What a movement is called: the last thing in its subtitle (“HWV 365 · Larghetto”) */
export const moveName = (m: PieceCard) => m.subtitle.split(' · ').at(-1)!;
const NTH = / · (\d+)$/,
  nth = (p: PieceCard) => +(NTH.exec(p.title)?.[1] ?? 0);

const around = (l: [number, number][]): [number, number] => [
  Math.min(...l.map((r) => r[0])),
  Math.max(...l.map((r) => r[1])),
];
/** The movements of a work (“bach-partita-1”, “Partita in A minor · 1”) become one card, that keeps them in `moves` and stands where the first of them stood */
export function gather(cards: PieceCard[], about: Record<string, string> = {}): PieceCard[] {
  const of = new Map<string, PieceCard[]>(),
    work = (p: PieceCard) =>
      !p.imported && nth(p) && p.id.endsWith('-' + nth(p)) ? p.id.slice(0, p.id.lastIndexOf('-')) : '';
  for (const p of cards) {
    const w = work(p);
    if (w) of.set(w, [...(of.get(w) ?? []), p]);
  }
  const done = new Set<string>();
  return cards.flatMap((p) => {
    const w = work(p),
      all = w ? of.get(w)! : [];
    if (all.length < 2) return [p];
    if (done.has(w)) return [];
    done.add(w);
    const moves = [...all].sort((a, b) => nth(a) - nth(b)),
      a = moves[0],
      sum = (f: (m: PieceCard) => number) => moves.reduce((x, m) => x + f(m), 0),
      kind = a.subtitle.split(' · ').slice(0, -1);
    return [
      {
        ...a,
        id: w,
        title: a.title.replace(NTH, ''),
        subtitle: [...kind, t('{0} movements', moves.length)].join(' · '),
        duration: sum((m) => m.duration),
        size: sum((m) => m.size),
        level: moves.map((m) => m.level).sort()[moves.length >> 1],
        range: around(moves.map((m) => m.range)),
        ...(moves.every((m) => m.voices) && {
          voices: [0, 1].map((k) => around(moves.map((m) => m.voices![k]))),
        }),
        moves,
        about: about[w],
        ...(a.was ? { was: [a.was[0].replace(NTH, ''), a.was[1]] as [string, string] } : {}),
        ...(a.en ? { en: moves.map((m) => m.en).join(' ') } : {}),
      } as PieceCard,
    ];
  });
}

/** How a work is going, from how its movements are: finished when all of them are */
export function together(
  id: string,
  moves: PieceCard[],
  states: Record<string, PieceState | undefined>,
): PieceState | undefined {
  const own = states[id],
    l = moves.map((m) => states[m.id]),
    some = l.filter(Boolean) as PieceState[],
    any = own ?? some[0];
  if (!any) return undefined;
  const least = (f: (s: PieceState) => number) => Math.min(...l.map((s) => (s ? f(s) : 0)));
  return {
    ...any,
    piece: id,
    heat: {},
    loop: undefined,
    fav: !!own?.fav || some.some((s) => s.fav),
    plays: some.reduce((a, s) => a + s.plays, 0),
    seconds: some.reduce((a, s) => a + s.seconds, 0),
    last: Math.max(0, ...some.map((s) => s.last)),
    completed: least((s) => s.completed),
    stars: least((s) => s.stars),
    best: least((s) => s.best),
    clean: least((s) => s.clean),
  };
}
