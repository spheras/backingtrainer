import createVerovioModule from 'verovio/wasm';
import { enableLog, enableLogToBuffer, LOG_WARNING, VerovioToolkit } from 'verovio/esm';
import { expect } from 'vitest';
import { artsOf, drill, everyDrill, write, type Recipe } from '../src/core/drills';

declare module 'verovio/esm' {
  /* its types leave these out */
  export const LOG_WARNING: number;
  export function enableLog(level: number, module: unknown): void;
  export function enableLogToBuffer(on: boolean, module: unknown): void;
}

/** Draws them as score/worker.ts does, on a phone, and gathers what the engraver complains about */
export async function drawn(which: (r: Recipe) => boolean) {
  const m = await createVerovioModule();
  enableLog(LOG_WARNING, m);
  enableLogToBuffer(true, m);
  const kit = new VerovioToolkit(m),
    odd: string[] = [];
  // every kind, mode, key and range, each with the next way of tonguing: the whole lot would take a quarter of an hour
  const turn = new Map<string, number>(),
    all = everyDrill()
      .filter((r) => which(r) && r.art === artsOf(r.kind, r.mode)[0])
      .map((r) => {
        const arts = artsOf(r.kind, r.mode),
          n = turn.get(r.kind) ?? 0;
        turn.set(r.kind, n + 1);
        return { ...r, art: arts[n % arts.length] };
      });
  kit.setOptions({
    breaks: 'auto',
    scale: 42,
    pageWidth: 880,
    pageHeight: 100,
    adjustPageHeight: true,
    inputFrom: 'musicxml',
    header: 'none',
    footer: 'none',
  });
  for (const r of all) {
    const { xml, info } = drill(r),
      ok = kit.loadData(xml),
      pages = kit.getPageCount(),
      svg = Array.from({ length: pages }, (_, i) => kit.renderToSVG(i + 1) as string).join(''),
      log = (kit.getLog() as string).trim(),
      count = (c: string) => svg.split(`class="${c}"`).length - 1;
    if (!ok || log) odd.push(`${write(r)}: ${log.split('\n')[0]}`);
    if (count('measure') !== info.bars) odd.push(`${write(r)}: ${count('measure')} bars`);
    const slurs = xml.split('<slur type="start"').length - 1;
    if (count('slur') < slurs) odd.push(`${write(r)}: slurs are missing`);
  }
  expect(all.length).toBeGreaterThan(100);
  expect(odd.slice(0, 8)).toEqual([]);
}
