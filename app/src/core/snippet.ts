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
  /** the same, as many as there are, and those of its bar: a repeat, *fine*… (core/music.ts) */ marks?: string[];
  /** a slur begins here, “(”, or ends, “)” */ slur?: string;
  /** a small note before it, crossed out or not */ grace?: { kind: 'acci' | 'appo'; n: string };
  /** a word over it */ words?: string;
  /** from here on, another signature, or another time */ key?: number;
  meter?: [number, number];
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
  /** quarters a minute, for the mark that says them */ bpm?: number;
  /** the time it is in, if it is not written: it was at the beginning of the page */ inside?: [
    number,
    number,
  ];
  /** its first bar is not whole: it begins before the beat */ upbeat?: boolean;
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
const LOUD = new Set(['pp', 'p', 'mp', 'mf', 'f', 'ff', 'fp', 'sfz']),
  ARTICULATION: Record<string, string> = {
    staccato: '<staccato/>',
    accent: '<accent/>',
    marcato: '<strong-accent type="up"/>',
    tenuto: '<tenuto/>',
    breath: '<breath-mark/>',
  },
  ORNAMENT: Record<string, string> = {
    trill: 'trill-mark',
    mordent: 'inverted-mordent',
    lower: 'mordent',
    turn: 'turn',
  },
  JUMP: Record<string, [text: string, sound: string]> = {
    fine: ['Fine', 'fine="yes"'],
    dc: ['D.C. al Fine', 'dacapo="yes"'],
    ds: ['D.S. al Fine', 'dalsegno="segno"'],
    tocoda: ['To Coda', 'tocoda="coda"'],
  };
const direction = (x: string, place = 'below') =>
    `<direction placement="${place}"><direction-type>${x}</direction-type></direction>`,
  safe = (x: string) => x.replaceAll('&', '&amp;').replaceAll('<', '&lt;'),
  words = (x: string, more = '') => direction(`<words font-weight="bold"${more}>${safe(x)}</words>`, 'above');

export function engrave(s: Snippet): string {
  let fifths = s.fifths ?? 0,
    [beats, value] = s.meter ?? s.inside ?? [4, 4];
  const beatsOf = () =>
    s.groups ?? [value === 8 && beats % 3 === 0 ? 1.5 : value === 8 ? 0.5 * beats : 4 / value];
  let tied = false,
    slur = false,
    wedge = false;
  // A row that begins with another time has to say it, as any other bar would
  const timed = s.meter ?? s.bars[0]?.[0]?.meter;
  const bars = s.bars.map((l, b) => {
    // Another signature or another time, before the first note of the bar
    const { key, meter } = l[0] ?? {},
      change =
        b && (key !== undefined || meter)
          ? `<attributes>${key !== undefined ? `<key><fifths>${key}</fifths></key>` : ''}${meter ? `<time><beats>${meter[0]}</beats><beat-type>${meter[1]}</beat-type></time>` : ''}</attributes>`
          : '';
    if (key !== undefined) fifths = key;
    if (meter) [beats, value] = meter;
    const now = new Map<number, number>(),
      joined = beams(l, beatsOf()),
      whole = l.length === 1 && l[0].n === null && near(l[0].d, (beats * 4) / value);
    let trip = 0;
    const of = (m: string) => l.some((x) => x.marks?.includes(m));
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
      const marks: string[] = [...(x.marks ?? []), ...(x.mark ? [x.mark] : [])],
        is = (m: string) => marks.includes(m);
      const loud = marks.find((m) => LOUD.has(m)),
        opens = is('<') || is('louder') ? 'crescendo' : is('>') || is('softer') ? 'diminuendo' : '';
      let before = '',
        after = '';
      if (wedge && (loud || opens)) {
        before += direction('<wedge type="stop"/>');
        wedge = false;
      }
      if (is('bpm') && s.bpm) {
        const three = value === 8 && beats % 3 === 0;
        before += direction(
          `<metronome><beat-unit>quarter</beat-unit>${three ? '<beat-unit-dot/>' : ''}<per-minute>${Math.round(three ? s.bpm / 1.5 : s.bpm)}</per-minute></metronome>`,
          'above',
        );
      }
      if (x.words) before += words(x.words, ' font-style="italic"');
      if (is('segno')) before += direction('<segno/>', 'above');
      if (is('coda')) before += direction('<coda/>', 'above');
      if (loud) before += direction(`<dynamics><${loud}/></dynamics>`);
      if (opens) {
        before += direction(`<wedge type="${opens}"/>`);
        wedge = true;
      }
      for (const m of ['fine', 'dc', 'ds', 'tocoda'])
        if (is(m))
          before += `<direction placement="above"><direction-type><words font-weight="bold">${s.bars.flat().some((y) => y.marks?.includes('tocoda')) ? JUMP[m][0].replace('al Fine', 'al Coda') : JUMP[m][0]}</words></direction-type><sound ${JUMP[m][1]}/></direction>`;
      // A hairpin of the exams ends with its bar; one of a lesson, where it says, or at the end
      if (
        wedge &&
        (is('=') ||
          (i === l.length - 1 &&
            (b === s.bars.length - 1 || l.some((y) => y.mark === 'louder' || y.mark === 'softer'))))
      ) {
        after += direction('<wedge type="stop"/>');
        wedge = false;
      }
      if (x.n === null)
        return `${before}<note>${whole ? '<rest measure="yes"/>' : '<rest/>'}${shapeOf}${whole ? '' : written}${time}${tuplet || is('fermata') ? `<notations>${tuplet}${is('fermata') ? '<fermata/>' : ''}</notations>` : ''}</note>${after}`;
      const stop = tied,
        go = !!x.tie;
      tied = go;
      const ends = b === s.bars.length - 1 && i === l.length - 1,
        // The slur of the exams goes to the next note; that of a lesson, as far as it says
        closes = slur && (x.slur?.includes(')') || (!x.slur && l[i - 1]?.mark === 'slur') || ends),
        begins = !ends && (x.slur?.includes('(') || is('slur'));
      if (closes) slur = false;
      if (begins) slur = true;
      const touch = marks.flatMap((m) => ARTICULATION[m] ?? []).join(''),
        signs =
          (stop ? '<tied type="stop"/>' : '') +
          (go ? '<tied type="start"/>' : '') +
          (closes ? '<slur type="stop" number="1"/>' : '') +
          (begins ? '<slur type="start" number="1"/>' : '') +
          tuplet +
          marks.flatMap((m) => (ORNAMENT[m] ? `<ornaments><${ORNAMENT[m]}/></ornaments>` : [])).join('') +
          (touch && `<articulations>${touch}</articulations>`) +
          (is('fermata') ? '<fermata/>' : '');
      const small = () => {
        if (!x.grace) return '';
        const p = parse(x.grace.n),
          at = p.octave * 7 + p.step,
          needs = (now.get(at) ?? signature(fifths, p.step)) !== p.alter;
        now.set(at, p.alter);
        return `<note><grace${x.grace.kind === 'acci' ? ' slash="yes"' : ''}/><pitch><step>${LETTERS[p.step]}</step>${p.alter ? `<alter>${p.alter}</alter>` : ''}<octave>${p.octave}</octave></pitch><type>eighth</type>${needs ? `<accidental>${ACCIDENTAL[p.alter]}</accidental>` : ''}</note>`;
      };
      const all = (Array.isArray(x.n) ? x.n : [x.n]).map((name, k) => {
        const p = parse(name),
          at = p.octave * 7 + p.step,
          needs = ((now.get(at) ?? signature(fifths, p.step)) !== p.alter && !(stop && !k)) || is('court');
        // What a tie brings over the bar line does not stay for the other notes of the bar
        if (!(stop && !k)) now.set(at, p.alter);
        return `<note${x.lit ? ' color="#d8481f"' : ''}>${k ? '<chord/>' : ''}<pitch><step>${LETTERS[p.step]}</step>${p.alter ? `<alter>${p.alter}</alter>` : ''}<octave>${p.octave}</octave></pitch>${shapeOf}${stop ? '<tie type="stop"/>' : ''}${go ? '<tie type="start"/>' : ''}${written}${needs ? `<accidental${is('court') ? ' parentheses="yes"' : ''}>${ACCIDENTAL[p.alter]}</accidental>` : ''}${time}${is('up') ? '<stem>up</stem>' : is('down') ? '<stem>down</stem>' : ''}${k ? '' : joined[i].map((h, v) => `<beam number="${v + 1}">${h}</beam>`).join('')}${signs && !k ? `<notations>${signs}</notations>` : ''}</note>`;
      });
      return before + small() + all.join('') + after;
    });
    const last = b === s.bars.length - 1,
      ending = of('1st') ? '1' : of('2nd') ? '2' : '',
      back = of('back') || (last && s.end === 'repeat'),
      final = of('end') || of('fine') || (last && s.end !== 'plain' && !back);
    const left =
        of('open') || ending
          ? `<barline location="left">${of('open') ? '<bar-style>heavy-light</bar-style>' : ''}${ending ? `<ending number="${ending}" type="start"/>` : ''}${of('open') ? '<repeat direction="forward"/>' : ''}</barline>`
          : '',
      right =
        back || final || ending || of('double')
          ? `<barline location="right">${back || final ? '<bar-style>light-heavy</bar-style>' : of('double') ? '<bar-style>light-light</bar-style>' : ''}${ending ? `<ending number="${ending}" type="${ending === '1' ? 'stop' : 'discontinue'}"/>` : ''}${back ? '<repeat direction="backward"/>' : ''}</barline>`
          : '';
    const head = b
      ? change
      : `<attributes><divisions>${DIV}</divisions><key><fifths>${fifths}</fifths></key>${timed ? `<time><beats>${beats}</beats><beat-type>${value}</beat-type></time>` : ''}${
          s.rhythm
            ? '<staff-details><staff-lines>1</staff-lines></staff-details><clef><sign>percussion</sign></clef>'
            : `<clef>${CLEF[s.clef ?? 'G']}</clef>`
        }</attributes>`;
    const short = s.upbeat && !b;
    return `<measure number="${b + (s.upbeat ? 0 : 1)}"${short ? ' implicit="yes"' : ''}>${left}${head}${notes.join('')}${right}</measure>`;
  });
  return `<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="4.0"><part-list><score-part id="P1"><part-name></part-name></score-part></part-list><part id="P1">${bars.join('')}</part></score-partwise>\n`;
}
