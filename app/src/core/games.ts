import { better, type Best, type Scores } from './hero';
import { profile, saveProfile } from './state';
import type { PieceCard } from './types';

/** What each student has done in the games: “greensleeves:easy”, and “beat”, the machine of rhythms */
export const scoreOf = (piece: string, way: string): Best | undefined =>
  profile.value?.games?.[`${piece}:${way}`];
export async function keepGame(id: string, x: Best) {
  const p = profile.value;
  if (p) await saveProfile({ ...p, games: { ...p.games, [id]: better(p.games?.[id], x) } });
}
/** What has a melody, with a band or without it (audio/bring.ts). A work in several movements is played one by one. */
export const playable = (c: PieceCard) => !c.made && !c.moves && !c.imported;
/** All the stars that are won */
export const starsIn = (s: Scores = {}) => Object.values(s).reduce((a, x) => a + x.stars, 0);
