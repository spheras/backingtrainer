/**
 * A bar or two of music for a question, as MusicXML. Verovio draws it as it draws any score. It is not for pieces, and knows only what the exams
 * need: notes and chords, rests, ties, one tuplet at a time, beams by the beat, the accidentals that are needed, and a few signs.
 */
export interface Sign {
  /** “C5”, “F#4”, “Bb4”, “F##5”; several, a chord; null, a rest */ n: string | string[] | null;
  /** in quarters, as it sounds */ d: number;
  tie?: boolean;
  /** three in the time of two */ trip?: boolean;
  /** above or below it: staccato, accent… */ mark?: Mark;
  /** its colour is another one: it is what is asked about */ lit?: boolean;
}
export type Mark =
  | 'staccato'
  | 'accent'
  | 'tenuto'
  | 'fermata'
  | 'trill'
  | 'mordent'
  | 'turn'
  | 'breath'
  | 'slur'
  | 'pp'
  | 'p'
  | 'mp'
  | 'mf'
  | 'f'
  | 'ff'
  | 'sfz'
  | 'louder'
  | 'softer';
export interface Snippet {
  bars: Sign[][];
  /** sharps, or flats if negative */ fifths?: number;
  /** not drawn if there is none */ meter?: [number, number];
  /** how long each group of beams is, in quarters, if it is not the beat */ groups?: number[];
  /** the last bar line: the end, a repeat, or an open bar */ end?: 'end' | 'repeat' | 'plain';
  /** only the rhythm: one line, all in the same place */ rhythm?: boolean;
  /** which clef, if it is not the treble one */ clef?: Clef;
}
/** Treble, bass, alto, and the treble one an octave higher, of the recorder */
export type Clef = 'G' | 'F' | 'C' | 'G8';
const CLEF: Record<Clef, string> = {
  G: '<sign>G</sign><line>2</line>',
  F: '<sign>F</sign><line>4</line>',
  C: '<sign>C</sign><line>3</line>',
  G8: '<sign>G</sign><line>2</line><clef-octave-change>1</clef-octave-change>',
};
const DIV = 24,
  WHOLE: [d: number, type: string, dots: number][] = [
    [4, 'whole', 0],
    [3, 'half', 1],
    [2, 'half', 0],
    [1.5, 'quarter', 1],
    [1, 'quarter', 0],
    [0.75, 'eighth', 1],
    [0.5, 'eighth', 0],
    [0.375, '16th', 1],
    [0.25, '16th', 0],
    [0.125, '32nd', 0],
    [6, 'whole', 1],
  ];
const near = (a: number, b: number) => Math.abs(a - b) < 1e-6;
/** The figure that is written for a length */
export const shape = (d: number, trip = false) => WHOLE.find(([x]) => near(x, trip ? d * 1.5 : d));
const flags: Record<string, number> = { eighth: 1, '16th': 2, '32nd': 3 };

export const LETTERS = 'CDEFGAB',
  WHITE = [0, 2, 4, 5, 7, 9, 11];
export interface Name {
  /** 0 to 6, from C */ step: number;
  alter: number;
  octave: number;
}
export function parse(n: string): Name {
  const m = /^([A-G])(#*|b*)(\d)$/.exec(n);
  if (!m) throw new Error(`Not a note: ${n}`);
  return { step: LETTERS.indexOf(m[1]), alter: m[2][0] === 'b' ? -m[2].length : m[2].length, octave: +m[3] };
}
export const spell = ({ step, alter, octave }: Name) =>
  LETTERS[step] + (alter < 0 ? 'b'.repeat(-alter) : '#'.repeat(alter)) + octave;
/** To be read: B♭ */
export const nameOf = ({ step, alter }: Name) =>
  LETTERS[step] + (alter < 0 ? '♭'.repeat(-alter) : '♯'.repeat(alter));
export const midiOf = (x: Name) => WHITE[x.step] + x.alter + 12 * (x.octave + 1);
/** What the signature does to each letter */
export const signature = (fifths: number, step: number) =>
  fifths > 0
    ? 'FCGDAEB'.slice(0, fifths).includes(LETTERS[step])
      ? 1
      : 0
    : 'BEADGCF'.slice(0, -fifths).includes(LETTERS[step])
      ? -1
      : 0;
const ACCIDENTAL: Record<string, string> = {
  '-2': 'flat-flat',
  '-1': 'flat',
  0: 'natural',
  1: 'sharp',
  2: 'double-sharp',
};

/** For each note of a bar, how each level of its beams goes */
function beams(l: Sign[], groups: number[]): string[][] {
  const out = l.map((): string[] => []),
    level = l.map((x) => (x.n === null ? 0 : (flags[shape(x.d, x.trip)?.[1] ?? ''] ?? 0)));
  let at = 0;
  const of = l.map((x) => {
    let k = 0,
      end = groups[0];
    while (at >= end - 1e-6) end += groups[++k % groups.length];
    at += x.d;
    return k;
  });
  l.forEach((_, i) => {
    const joins = (j: number, v: number) => of[j] === of[i] && level[j] >= v;
    for (let v = 1; v <= level[i]; v++) {
      const before = joins(i - 1, v),
        after = joins(i + 1, v);
      if (before || after) out[i].push(before ? (after ? 'continue' : 'end') : 'begin');
      else if (joins(i - 1, 1) || joins(i + 1, 1))
        out[i].push(joins(i + 1, 1) && !joins(i - 1, 1) ? 'forward hook' : 'backward hook');
    }
  });
  return out;
}
const DYNAMIC = new Set<Mark>(['pp', 'p', 'mp', 'mf', 'f', 'ff', 'sfz']),
  ARTICULATION = new Set<Mark>(['staccato', 'accent', 'tenuto', 'breath']),
  ORNAMENT: Partial<Record<Mark, string>> = {
    trill: 'trill-mark',
    mordent: 'inverted-mordent',
    turn: 'turn',
  };

export function engrave(s: Snippet): string {
  const fifths = s.fifths ?? 0,
    [beats, value] = s.meter ?? [4, 4],
    groups = s.groups ?? [value === 8 && beats % 3 === 0 ? 1.5 : value === 8 ? 0.5 * beats : 4 / value],
    direction = (x: string) =>
      `<direction placement="below"><direction-type>${x}</direction-type></direction>`;
  let tied = false,
    slur = false;
  const bars = s.bars.map((l, b) => {
    const now = new Map<number, number>(),
      joined = beams(l, groups);
    let trip = 0;
    const notes = l.map((x, i) => {
      const [, type, dots] = shape(x.d, x.trip) ?? WHOLE[4],
        first = x.trip && near(trip, Math.round(trip));
      if (x.trip) trip += x.d;
      const last = x.trip && near(trip, Math.round(trip)),
        time = x.trip
          ? '<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification>'
          : '',
        tuplet =
          (first ? `<tuplet type="start" bracket="${joined[i].length ? 'no' : 'yes'}"/>` : '') +
          (last ? '<tuplet type="stop"/>' : ''),
        shapeOf = `<duration>${Math.round(x.d * DIV)}</duration>`,
        written = `<type>${type}</type>${'<dot/>'.repeat(dots)}`;
      if (x.n === null)
        return `<note><rest/>${shapeOf}${written}${time}${tuplet ? `<notations>${tuplet}</notations>` : ''}</note>`;
      const stop = tied,
        go = !!x.tie;
      tied = go;
      const m = x.mark,
        closes = slur;
      slur = m === 'slur';
      const before =
          m && DYNAMIC.has(m)
            ? direction(`<dynamics>${m === 'sfz' ? '<sfz/>' : `<${m}/>`}</dynamics>`)
            : m === 'louder' || m === 'softer'
              ? direction(`<wedge type="${m === 'louder' ? 'crescendo' : 'diminuendo'}"/>`)
              : '',
        after =
          i === l.length - 1 && l.some((y) => y.mark === 'louder' || y.mark === 'softer')
            ? direction('<wedge type="stop"/>')
            : '',
        signs =
          (stop ? '<tied type="stop"/>' : '') +
          (go ? '<tied type="start"/>' : '') +
          (closes ? '<slur type="stop" number="1"/>' : '') +
          (slur ? '<slur type="start" number="1"/>' : '') +
          tuplet +
          (m && ORNAMENT[m] ? `<ornaments><${ORNAMENT[m]}/></ornaments>` : '') +
          (m && ARTICULATION.has(m)
            ? `<articulations><${m === 'breath' ? 'breath-mark' : m}/></articulations>`
            : '') +
          (m === 'fermata' ? '<fermata/>' : '');
      const all = (Array.isArray(x.n) ? x.n : [x.n]).map((name, k) => {
        const p = parse(name),
          at = p.octave * 7 + p.step,
          needs = (now.get(at) ?? signature(fifths, p.step)) !== p.alter && !(stop && !k);
        now.set(at, p.alter);
        return `<note${x.lit ? ' color="#d8481f"' : ''}>${k ? '<chord/>' : ''}<pitch><step>${LETTERS[p.step]}</step>${p.alter ? `<alter>${p.alter}</alter>` : ''}<octave>${p.octave}</octave></pitch>${shapeOf}${stop ? '<tie type="stop"/>' : ''}${go ? '<tie type="start"/>' : ''}${written}${needs ? `<accidental>${ACCIDENTAL[p.alter]}</accidental>` : ''}${time}${k ? '' : joined[i].map((h, v) => `<beam number="${v + 1}">${h}</beam>`).join('')}${signs && !k ? `<notations>${signs}</notations>` : ''}</note>`;
      });
      return before + all.join('') + after;
    });
    const last = b === s.bars.length - 1,
      line = !last
        ? ''
        : s.end === 'repeat'
          ? '<barline location="right"><bar-style>light-heavy</bar-style><repeat direction="backward"/></barline>'
          : s.end === 'plain'
            ? ''
            : '<barline location="right"><bar-style>light-heavy</bar-style></barline>';
    const head = b
      ? ''
      : `<attributes><divisions>${DIV}</divisions><key><fifths>${fifths}</fifths></key>${s.meter ? `<time><beats>${beats}</beats><beat-type>${value}</beat-type></time>` : ''}${
          s.rhythm
            ? '<staff-details><staff-lines>1</staff-lines></staff-details><clef><sign>percussion</sign></clef>'
            : `<clef>${CLEF[s.clef ?? 'G']}</clef>`
        }</attributes>`;
    return `<measure number="${b + 1}">${head}${notes.join('')}${line}</measure>`;
  });
  return `<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="4.0"><part-list><score-part id="P1"><part-name></part-name></score-part></part-list><part id="P1">${bars.join('')}</part></score-partwise>\n`;
}
