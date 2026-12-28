import type { Stuff } from './painter';
import cloth from '../../assets/cloth.webp';
import floor from '../../assets/floor.webp';
import paper from '../../assets/paper.webp';

const had = new Map<string, Promise<HTMLImageElement>>();
/** A picture of the app, once */
export function bring(src: string): Promise<HTMLImageElement> {
  let p = had.get(src);
  if (!p) {
    p = new Promise((ok, no) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = () => no(new Error(src));
      i.src = src;
    });
    had.set(src, p);
    p.catch(() => had.delete(src));
  }
  return p;
}
/** What the room is made of */
export async function stuff(): Promise<Stuff> {
  const [f, c, p] = await Promise.all([floor, cloth, paper].map(bring));
  return { floor: f, cloth: c, paper: p };
}
