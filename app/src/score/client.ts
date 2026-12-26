import type { Laid, LayoutRequest, LoadRequest, Parsed } from './worker';
export type { Parsed };

/** The engraver lives in its own thread: laying out a score never stops an animation */
let w: Worker | null = null,
  n = 0;
const wait = new Map<number, { ok: (x: any) => void; no: (e: Error) => void }>();
/** Starts again with another engraver: this one is not coming back */
function fire(why: string) {
  w?.terminate();
  w = null;
  for (const p of wait.values()) p.no(new Error(why));
  wait.clear();
}
function worker() {
  if (w) return w;
  w = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });
  w.onmessage = (e) => {
    const p = wait.get(e.data.id);
    wait.delete(e.data.id);
    if (e.data.error) p?.no(new Error(e.data.error));
    else p?.ok(e.data.ok);
  };
  w.onerror = (e) => fire(e.message || 'The score could not be opened');
  return w;
}
const ask = <T>(m: object, limit = 0): Promise<T> =>
  new Promise<T>((ok, no) => {
    const id = ++n;
    const t = worker();
    const late = limit && setTimeout(() => fire('The score takes too long to be drawn'), limit);
    const end =
      <X>(f: (x: X) => void) =>
      (x: X) => {
        clearTimeout(late);
        f(x);
      };
    wait.set(id, { ok: end(ok), no: end(no) });
    t.postMessage({ id, ...m });
  });
export const warmUp = () => void worker();
/** `limit`, in ms, for the scores of other people: one could be made so that it never ends */
export const loadScore = (load: LoadRequest, limit?: number) => ask<Parsed>({ load }, limit);
export const layoutScore = (layout: LayoutRequest, limit?: number) => ask<Laid>({ layout }, limit);
