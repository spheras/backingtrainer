import { engrave, type Snippet } from '../core/snippet';
import { layoutScore, loadScore } from '../score/client';

/** The engraver holds one score at a time: the bars of a question wait for their turn, and what was drawn once is kept */
const made = new Map<string, Promise<string>>();
let turn: Promise<unknown> = Promise.resolve();
export function draw(s: Snippet): Promise<string> {
  const key = JSON.stringify(s);
  let p = made.get(key);
  if (!p) {
    const mine = turn.then(async () => {
      const data = new TextEncoder().encode(engrave(s)).buffer as ArrayBuffer;
      await loadScore({ data, transpose: '', beat: 0 });
      return (await layoutScore({ width: 1600, zoom: 1 })).systems[0];
    });
    turn = mine.catch(() => {});
    if (made.size > 120) made.clear();
    made.set(key, (p = mine));
    p.catch(() => made.delete(key));
  }
  return p;
}
