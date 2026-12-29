import { onBeforeUnmount, ref } from 'vue';
import { pieceInfo, theirSample } from '../../core/content';
import { falls, isFine, lightAt, lightsAlong, lightsOf, soundLine, type Lights } from '../../core/doing';
import { pieces } from '../../core/state';
import type { Line } from '../../core/teachers';
import { TimeMap } from '../../core/time';
import type { PieceCard } from '../../core/types';
import { player } from '../player';
import { useTool } from '../tool';

/** A work of the catalogue, as it is recorded: its first seconds, from a moment before its tune begins (`sample`, in tools/bt/build.py) */
interface Taste {
  data: ArrayBuffer;
  /** where the tune begins, in quarters */ from: number;
  map: TimeMap;
}
const BEFORE = 0.25;
const brought = new Map<string, Promise<Taste>>();
export const workOf = (id: string) => pieces.value.find((c) => c.id === id);
function bring(c: PieceCard): Promise<Taste> {
  let x = brought.get(c.id);
  if (!x) {
    x = Promise.all([theirSample(c), pieceInfo(c)]).then(([data, info]) => ({
      data,
      from: Math.min(...info.solo!.flatMap((n) => (n[2] > 0 ? [n[0]] : []))),
      map: new TimeMap(info.map.q, info.map.t),
    }));
    if (brought.size > 8) brought.clear();
    brought.set(c.id, x);
    x.catch(() => brought.delete(c.id));
  }
  return x;
}

/** What is heard in a page, and what moves with it: the note that sounds, and the light of its bar */
export function sounding() {
  const play = player(),
    tool = useTool(),
    /** what sounds, by its name; '' if nothing does */ on = ref(''),
    note = ref(-1),
    light = ref(-1),
    /** the lights of the bar that is going by: another meter has others */ lights = ref<Lights>();
  let timers: number[] = [];
  const still = () => {
    timers.forEach(clearTimeout);
    timers = [];
    play.stop();
    on.value = '';
    note.value = light.value = -1;
    lights.value = undefined;
  };
  onBeforeUnmount(still);
  /** At a moment of the page */
  const when = (at: number, f: () => void) =>
    timers.push(window.setTimeout(f, Math.max(0, at - performance.now())));
  function follow(line: Partial<Line>, ms: (q: number) => number, up = 0) {
    if (!line.music) return;
    const h = soundLine(line as Line, up);
    h.notes.forEach(([q, d], k) => {
      const i = h.heads?.[k] ?? k;
      when(ms(q), () => (note.value = i));
      when(ms(q + d) - 30, () => note.value === i && (note.value = -1));
    });
  }
  /** A line of music; with `count`, the metronome under it: each light a tick, and the beats stronger */
  async function line(l: Line, count = false, id = 'line'): Promise<boolean> {
    still();
    on.value = id;
    const along = lightsAlong(l),
      h = soundLine(l, tool.value.instrument.transpose ?? 0),
      at = await play
        .play(
          count
            ? {
                ...h,
                clicks: along.map(
                  ({ at, i, of }) => [at, of.by > 1 || of.beats ? falls(of, i) : !i] as [number, boolean],
                ),
              }
            : { ...h, exact: true },
        )
        .catch(() => null);
    if (!at) return false;
    const q = 60000 / h.bpm;
    if (l.meter)
      for (const x of along)
        if (count || x.at > -1e-6)
          when(at.from + x.at * q, () => {
            lights.value = x.of;
            light.value = x.i;
          });
    follow(l, (b) => at.from + b * q);
    return new Promise((ok) => when(at.to + 60, () => (still(), ok(true))));
  }
  /** A work, as it is recorded. `each`: the moment of each beat of it, for whoever is going to tap them. -> false if it could not be brought */
  async function work(c: PieceCard, l: Partial<Line>, each?: (beats: number[]) => void): Promise<boolean> {
    still();
    on.value = c.id;
    const x = lightsOf(l.meter ?? [4, 4], isFine(l), l.groups);
    try {
      const w = await bring(c);
      if (on.value !== c.id) return true;
      const at = await play.real(w.data);
      if (!at) return true;
      const zero = w.map.sec(w.from) - BEFORE,
        ms = (q: number) => at.from + (w.map.sec(q) - zero) * 1000,
        bar = x.n * x.unit,
        beats: number[] = [];
      for (let k = Math.ceil(w.from / x.unit - 1e-6); ms(k * x.unit) < at.to - 300; k++) {
        const i = lightAt(x, (k * x.unit) % bar);
        when(ms(k * x.unit), () => (light.value = i));
        if (falls(x, i)) beats.push(ms(k * x.unit));
      }
      follow(l, (q) => ms(w.from + q));
      each?.(beats);
      return new Promise((ok) => when(at.to, () => (still(), ok(true))));
    } catch {
      still();
      return false;
    }
  }
  return { on, note, light, lights, line, work, still };
}
export type Sounding = ReturnType<typeof sounding>;
export type { Lights };
