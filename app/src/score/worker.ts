import '../core/older';
import createVerovioModule from 'verovio/wasm';
import { VerovioToolkit } from 'verovio/esm';
import type { Bar, ScoreEvent } from '../core/types';
import { beatsOf } from '../core/time';
import { harmless } from './harmless';

export interface LoadRequest {
  data: ArrayBuffer;
  transpose: string;
  beat: number;
}
export interface Parsed {
  events: ScoreEvent[];
  bars: Bar[];
  end: number;
  notes: [number, number, number][];
  /** what is to be played: what is tied is one note */ solo: [number, number, number][];
  meter: [number, number];
  /** quarters per minute, if the score says so */ tempo: number;
  title: string;
  composer: string;
  staves: number;
  names: Record<string, string>;
  /** ♯ or ♭ of the notes that have one, also when it comes from the key */ signs: Record<string, string>;
}
export interface LayoutRequest {
  width: number;
  zoom: number;
  /** each system is what the score says, and not what fits (score/torn.ts); `loose`: with its natural width */ written?:
    'full' | 'loose';
}
export interface Laid {
  systems: string[];
}

let kit: any;
const ready = createVerovioModule().then((m: any) => {
  kit = new VerovioToolkit(m);
});
let loaded = false,
  transpose = '';

function setup(width: number, zoom: number, written?: 'full' | 'loose') {
  // Every system is its own page: turning a note on repaints one line of music, not the whole piece
  kit.setOptions({
    breaks: written ? 'encoded' : 'auto',
    noJustification: written === 'loose',
    scale: Math.round(zoom * 40),
    pageWidth: Math.max(600, Math.round((width * 100) / (zoom * 40))),
    pageHeight: 100,
    adjustPageHeight: true,
    pageMarginLeft: 30,
    pageMarginRight: 30,
    pageMarginTop: 25,
    pageMarginBottom: 25,
    inputFrom: 'musicxml', // never guessed: an MEI file could bring its own drawing, with anything inside
    header: 'none',
    footer: 'none',
    svgViewBox: true,
    svgRemoveXlink: true,
    transpose,
    transposeToSoundingPitch: false,
    spacingLinear: 0.28,
    spacingNonLinear: 0.58,
    justificationSystem: 0,
    font: 'Leipzig',
    lyricSize: 4.5,
    minLastJustification: 0.6,
    mnumInterval: 0,
  });
}

function read(req: LoadRequest): Parsed {
  transpose = req.transpose;
  loaded = false;
  setup(1200, 1);
  const head = new Uint8Array(req.data.slice(0, 2)),
    zip = head[0] === 0x50 && head[1] === 0x4b;
  const text = zip
    ? ''
    : new TextDecoder(
        head[0] === 0xff && head[1] === 0xfe
          ? 'utf-16le'
          : head[0] === 0xfe && head[1] === 0xff
            ? 'utf-16be'
            : 'utf-8',
      )
        .decode(req.data)
        .replace(/<part-name[^>]*>[^<]*<\/part-name>/g, '<part-name print-object="no"></part-name>')
        .replace(/<part-abbreviation[^>]*>[^<]*<\/part-abbreviation>/g, '')
        // Editions leave out the number of a triplet when the one before already has it: whoever is learning needs them all
        .replace(/(<tuplet\b[^>]*?) show-number="none"/g, '$1')
        // Some programs write marks they do not understand as this word, and it would be printed over the music
        .replace(/<direction[ >](?:(?!<\/direction>)[^])*?<\/direction>/g, (d) =>
          /<other-dynamics[^>]*?(\/>|>\s*(other-dynamics)?\s*<\/other-dynamics>)/.test(d) &&
          !/<(words|wedge|metronome|segno|coda)[ />]|<sound(?! dynamics="[^"]*"\s*\/>)/.test(d)
            ? ''
            : d,
        );
  if (!(zip ? kit.loadZipDataBuffer(req.data) : kit.loadData(text)))
    throw new Error('The score cannot be understood. Try exporting it as MusicXML.');
  loaded = true;
  kit.renderToMIDI(); // fills in repeats and note times
  const tm = kit.renderToTimemap({ includeMeasures: true, includeRests: true }) as {
    qstamp: number;
    on?: string[];
    off?: string[];
    restsOn?: string[];
    restsOff?: string[];
    measureOn?: string;
  }[];
  const written = (id: string) => kit.getNotatedIdForElement(id) || id;
  const events: ScoreEvent[] = [],
    notes: [number, number, number][] = [],
    solo: [number, number, number][] = [],
    on = new Map<string, number>(),
    marks: { q: number; id: string }[] = [];
  let end = 0;
  // The notes where a tie ends: they do not sound again, they go on
  const mei = kit.getMEI() as string,
    goesOn = new Set([...mei.matchAll(/<tie [^>]*?endid="#([^"]+)"/g)].map((m) => m[1])),
    tails = new Map<number, [number, number, number]>();
  // Small notes take their time from the note before. After a rest, or the same note, there is none to take, and Verovio puts them on the beat and
  // the great note late: it goes back to its place, which is where the music has it
  const small = new Set(
      [...mei.matchAll(/<note (?=[^>]*grace="unacc")[^>]*?xml:id="([^"]+)"/g)].map((m) => m[1]!),
    ),
    onGrid = (q: number) => Math.abs(q * 48 - Math.round(q * 48)) < 1e-6;
  let late: { q: number; at: ScoreEvent; last: string[] } | undefined;
  for (const e of tm) {
    end = Math.max(end, e.qstamp);
    const fresh = (e.on ?? []).map(written),
      goingOn = late && e.off?.some((id) => late!.last.includes(id)) ? late : undefined;
    for (const id of e.off ?? [])
      if (on.has(id)) {
        const q = on.get(id)!;
        on.delete(id);
        const m = kit.getMIDIValuesForElement(id);
        if (!m?.pitch) continue;
        notes.push([q, e.qstamp - q, m.pitch]);
        const before = goesOn.has(written(id)) ? tails.get(m.pitch) : undefined;
        if (before && Math.abs(before[0] + before[1] - q) < 0.02) before[1] = e.qstamp - before[0];
        else {
          const n: [number, number, number] = [q, e.qstamp - q, m.pitch];
          solo.push(n);
          tails.set(m.pitch, n);
        }
      }
    if (e.measureOn) marks.push({ q: e.qstamp, id: written(e.measureOn) });
    const tiny = (e.on ?? []).filter((id) => small.has(written(id)));
    if (goingOn && e.on?.length && !onGrid(e.qstamp)) {
      for (const id of e.on) on.set(id, tiny.includes(id) ? e.qstamp : goingOn.q);
      if (tiny.length) goingOn.last = tiny;
      else {
        // The cursor goes straight to the great note
        goingOn.at.ids = [...new Set([...goingOn.at.ids.filter((id) => !small.has(id)), ...fresh])];
        late = undefined;
      }
      continue;
    }
    for (const id of e.on ?? []) on.set(id, e.qstamp);
    if (e.on?.length) {
      const at = { q: e.qstamp, end: 0, ids: [...new Set(fresh)], rest: false };
      events.push(at);
      late = tiny.length && onGrid(e.qstamp) ? { q: e.qstamp, at, last: tiny } : undefined;
    } else if (e.restsOn?.length)
      events.push({ q: e.qstamp, end: 0, ids: e.restsOn.map(written), rest: true });
  }
  if (!marks.length || !events.length) throw new Error('The score has no notes');
  events.forEach((e, i) => {
    e.end = events[i + 1]?.q ?? end;
  });
  const sig = /<meterSig[^>]*?>/.exec(mei)?.[0] ?? '',
    num = (k: string, d: number) => +(new RegExp(`${k}="(\\d+)"`).exec(sig)?.[1] ?? d);
  const def = /<scoreDef[^>]*>/.exec(mei)?.[0] ?? '',
    pick = (k: string, d: number) => num(k, +(new RegExp(`meter\\.${k}="(\\d+)"`).exec(def)?.[1] ?? d));
  const meter: [number, number] =
    sig.includes('sym="common"') && !sig.includes('count')
      ? [4, 4]
      : sig.includes('sym="cut"') && !sig.includes('count')
        ? [2, 2]
        : [pick('count', 4), pick('unit', 4)];
  const beat = req.beat || (meter[1] === 8 && meter[0] % 3 === 0 ? 1.5 : 4 / meter[1]);
  const uniq = marks.filter((m, i) => i === 0 || m.q > marks[i - 1].q + 1e-6);
  const bars = uniq
    .map((m, i) => {
      const e = uniq[i + 1]?.q ?? end;
      return { i, q: m.q, end: e, id: m.id, beats: beatsOf(m.q, e, beat, i === 0) };
    })
    .filter((b) => b.end > b.q);
  const tag = (n: string) =>
    (new RegExp(`<${n}[^>]*>(?:\\s*<[^>]+>)*\\s*([^<]+)`).exec(text)?.[1] ?? '').trim();
  const names: Record<string, string> = {};
  const SIGN: Record<string, string> = { s: '♯', f: '♭', ss: '𝄪', x: '𝄪', ff: '𝄫' },
    signs: Record<string, string> = {};
  for (const m of mei.matchAll(/<note [^>]*?\/>|<note [^>]*>[^]*?<\/note>/g)) {
    const id = /xml:id="([^"]+)"/.exec(m[0]),
      p = /pname="([a-g])"/.exec(m[0]),
      a = /\saccid(?:\.ges)?="(\w+)"/.exec(m[0]);
    if (!id || !p) continue;
    names[id[1]] = p[1].toUpperCase();
    if (a && SIGN[a[1]]) signs[id[1]] = SIGN[a[1]];
  }
  return {
    names,
    signs,
    events,
    bars,
    end,
    notes: notes.sort((a, b) => a[0] - b[0]),
    solo: solo.sort((a, b) => a[0] - b[0]),
    meter,
    tempo: +(/midi\.bpm="([\d.]+)"/.exec(mei)?.[1] ?? 0),
    title: tag('work-title') || tag('movement-title'),
    composer: tag('creator type="composer"'),
    staves: (mei.match(/<staffDef /g) ?? []).length,
  };
}

function lay(r: LayoutRequest): Laid {
  if (!loaded) throw new Error('The score is missing');
  setup(r.width, r.zoom, r.written);
  kit.redoLayout();
  const systems = Array.from({ length: kit.getPageCount() }, (_, i) => kit.renderToSVG(i + 1) as string);
  if (!systems.every(harmless))
    throw new Error('The score cannot be understood. Try exporting it as MusicXML.');
  return { systems };
}

self.onmessage = async (e: MessageEvent<{ id: number; load?: LoadRequest; layout?: LayoutRequest }>) => {
  const { id, load, layout } = e.data;
  try {
    await ready;
    self.postMessage({ id, ok: load ? read(load) : lay(layout!) });
  } catch (x) {
    self.postMessage({ id, error: x instanceof Error ? x.message : String(x) });
  }
};
