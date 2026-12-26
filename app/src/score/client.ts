import type { Laid, LayoutRequest, LoadRequest, Parsed } from './worker';
export type { Parsed };

/** The engraver lives in its own thread: laying out a score never stops an animation */
let w: Worker | null = null,
  n = 0;
const wait = new Map<number, { ok: (x: any) => void; no: (e: Error) => void }>();
function worker() {
  if (w) return w;
  w = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });
  w.onmessage = (e) => {
    const p = wait.get(e.data.id);
    wait.delete(e.data.id);
    if (e.data.error) p?.no(new Error(e.data.error));
    else p?.ok(e.data.ok);
  };
  w.onerror = (e) => {
    for (const p of wait.values()) p.no(new Error(e.message || 'No se ha podido abrir la partitura'));
    wait.clear();
    w = null;
  };
  return w;
}
const ask = <T>(m: object): Promise<T> =>
  new Promise((ok, no) => {
    const id = ++n;
    const t = worker();
    wait.set(id, { ok, no });
    t.postMessage({ id, ...m });
  });
export const warmUp = () => void worker();
export const loadScore = (load: LoadRequest) => ask<Parsed>({ load });
export const layoutScore = (layout: LayoutRequest) => ask<Laid>({ layout });
