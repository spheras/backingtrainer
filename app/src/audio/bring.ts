import { phrasedBy } from '../core/content';
import type { TimeMap } from '../core/time';
import type { PieceCard, PieceInfo } from '../core/types';
import type { Engine } from './engine';
import { voice } from './voice';
/**
 * Everything that sounds in a work, in the engine, for a game: its melody, and the band. A duet has no band: the other voice takes its place. A
 * work for one has nothing else. `mine`: the melody is left out, for whoever is going to play it. -> false if one is no longer there when it is ready
 */
export async function bring(
  e: Engine,
  c: PieceCard,
  info: PieceInfo,
  map: TimeMap,
  f: { backing: ArrayBuffer | null; solo: ArrayBuffer | null },
  alive: () => boolean,
  progress: (f: number) => void,
  mine = false,
): Promise<boolean> {
  await e.load(f.backing, mine ? null : f.solo, info.duration);
  const other = f.backing ? null : (info.played?.[1] ?? info.second),
    share = other ? 0.5 : 1,
    sung = async (l: PieceInfo['solo'], part: 1 | 2, from: number) =>
      voice(
        await phrasedBy(c, l, part),
        (q) => map.sec(q),
        e.ctx,
        info.duration,
        (p) => progress(from + p * share),
      );
  if (!alive()) return false;
  if (!f.solo && !mine) {
    const x = await sung(info.played?.[0] ?? info.solo, 1, 0);
    if (!alive()) return false;
    await e.join(x);
  }
  if (other) {
    const x = await sung(other, 2, 0.5);
    if (!alive()) return false;
    await e.join(x, 'backing');
  }
  return alive();
}
