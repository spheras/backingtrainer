import { engrave, type Snippet } from '../core/snippet';
import { layoutScore, loadScore } from '../score/client';

/** The engraver holds one score at a time: the bars of a question wait for their turn, and what was drawn once is kept */
const made = new Map<string, Promise<string[]>>();
let turn: Promise<unknown> = Promise.resolve();
export function draw(s: Snippet): Promise<string> {
  const key = JSON.stringify(s);
  return drawn(key, 1600, 1, () => engrave(s)).then((l) => l[0]);
}
/** Some bars of a score (core/look.ts), line by line */
export const lines = (key: string, width: number, xml: () => string | Promise<string>) =>
  drawn(`${key}|${width}`, width, width < 480 ? 0.95 : 1.15, xml);
function drawn(key: string, width: number, zoom: number, xml: () => string | Promise<string>) {
  let p = made.get(key);
  if (!p) {
    const mine = turn.then(async () => {
      const data = new TextEncoder().encode(await xml()).buffer as ArrayBuffer;
      await loadScore({ data, transpose: '', beat: 0 });
      return (await layoutScore({ width, zoom })).systems;
    });
    turn = mine.catch(() => {});
    if (made.size > 120) made.clear();
    made.set(key, (p = mine));
    p.catch(() => made.delete(key));
  }
  return p;
}
