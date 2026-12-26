import { expect } from 'vitest';
import { drill, everyDrill, read, tempo, write, type Kind, type Mode, type Recipe } from '../src/core/drills';

/* What a teacher would mark in an exercise, looked for in every one that can be asked for. It is read back from the page, as a player does,
 * and compared with what is known of each scale: nothing here is taken from the generator. */
const WHITE = [0, 2, 4, 5, 7, 9, 11],
  LETTERS = 'CDEFGAB',
  SHARPS = 'FCGDAEB',
  SIGN: Record<string, number> = { 'flat-flat': -2, flat: -1, natural: 0, sharp: 1, 'double-sharp': 2 };
/** Notes that may appear, as [degree above the tonic, semitones above the tonic] */
const NATURAL = [
    [0, 0],
    [1, 2],
    [2, 3],
    [3, 5],
    [4, 7],
    [5, 8],
    [6, 10],
  ],
  MAJOR = [
    [0, 0],
    [1, 2],
    [2, 4],
    [3, 5],
    [4, 7],
    [5, 9],
    [6, 11],
  ],
  TRIAD = (third: number) => [
    [0, 0],
    [2, third],
    [4, 7],
  ];
const ALLOWED: Partial<Record<Mode, number[][]>> = {
  major: MAJOR,
  minor: NATURAL,
  harmonic: [...NATURAL.slice(0, 6), [6, 11]],
  melodic: [...NATURAL, [5, 9], [6, 11]],
  pentatonic: MAJOR.filter(([d]) => [0, 1, 2, 4, 5].includes(d)),
  minorpent: NATURAL.filter(([d]) => [0, 2, 3, 4, 6].includes(d)),
  blues: [...NATURAL.filter(([d]) => [0, 2, 3, 4, 6].includes(d)), [3, 6], [4, 6]],
  dom7: [
    [4, 7],
    [6, 11],
    [1, 2],
    [3, 5],
  ],
  dim7: [
    [6, 11],
    [1, 2],
    [3, 5],
    [5, 8],
  ],
};
const mod = (a: number, n: number) => ((a % n) + n) % n;
const tag = (s: string, n: string) => new RegExp(`<${n}>([^<]*)</${n}>`).exec(s)?.[1];
const chord = (r: Recipe) => r.mode === 'dom7' || r.mode === 'dim7';

/** Everything that is wrong with it; nothing, if it can be signed */
export function faults(r: Recipe): string[] {
  const out = new Set<string>(),
    bad = (is: unknown, what: string) => is && out.add(what),
    id = write(r),
    { xml, info } = drill(r),
    keyless = r.mode === 'chromatic' || r.mode === 'whole',
    tonic = LETTERS.indexOf(r.key[0]),
    tonicPc = mod(WHITE[tonic] + (r.key[1] === 's' ? 1 : r.key[1] === 'b' ? -1 : 0), 12),
    fifths = +tag(xml, 'fifths')!,
    beats = +tag(xml, 'beats')!,
    value = +tag(xml, 'beat-type')!,
    bars = xml.match(/<measure[^]*?<\/measure>/g)!,
    heard: [q: number, d: number, midi: number][] = [];
  const signature = (step: string) =>
    fifths > 0 ? +(SHARPS.indexOf(step) < fifths) : -+(SHARPS.indexOf(step) >= 7 + fifths);
  const allowed = new Set(
    [
      ...(ALLOWED[r.mode] ?? []),
      // the triad of the key at the end, where the chord comes to rest
      ...(r.mode === 'major' || r.mode === 'pentatonic' || r.mode === 'dom7' ? TRIAD(4) : TRIAD(3)),
    ].map(([d, s]) => `${mod(tonic + d, 7)}/${mod(tonicPc + s, 12)}`),
  );
  bad(JSON.stringify(read(id)) !== JSON.stringify(r), 'the id does not come back');
  bad(keyless ? fifths : Math.abs(fifths) > 7, 'key signature');
  bad(/undefined|NaN|null/.test(xml + JSON.stringify(info)), 'holes');
  let q = 0,
    air = 0,
    slow = 0,
    slur = 0;
  const second = 60 / tempo(r);
  bars.forEach((bar) => {
    const seen = new Map<string, number>(),
      notes = bar.match(/<note>[^]*?<\/note>/g)!;
    let sum = 0,
      beam = '';
    for (const n of notes) {
      const d = +tag(n, 'duration')!,
        step = tag(n, 'step'),
        type = tag(n, 'type')!,
        dots = (n.match(/<dot\/>/g) ?? []).length;
      bad(
        { '16th': 1, eighth: 2, quarter: 4, half: 8, whole: 16 }[type]! * (dots ? 1.5 : 1) !== d,
        'the figure is not what it lasts',
      );
      const b = /<beam number="1">(\w+)/.exec(n)?.[1] ?? '';
      bad(beam ? !['continue', 'end'].includes(b) : b === 'continue' || b === 'end', 'broken beam');
      beam = b === 'end' ? '' : b;
      if (!step) {
        bad(slur, 'rest under a slur');
        slow = Math.max(slow, air);
        air = 0;
      } else {
        const alter = +(tag(n, 'alter') ?? 0),
          octave = +tag(n, 'octave')!,
          midi = 12 * (octave + 1) + WHITE[LETTERS.indexOf(step)] + alter,
          sign = tag(n, 'accidental'),
          place = step + octave,
          tied = /<tie type="stop"/.test(n);
        if (sign) seen.set(place, SIGN[sign]);
        bad(!tied && (seen.get(place) ?? signature(step)) !== alter, 'it is read as another note');
        bad(Math.abs(alter) > 2, 'a sign that does not exist');
        bad(
          keyless ? Math.abs(alter) > 1 : !allowed.has(`${LETTERS.indexOf(step)}/${mod(midi, 12)}`),
          `${step}${alter} is not of this scale`,
        );
        bad(midi < 60 || midi > 96, 'out of the flute');
        if (tied) heard.at(-1)![1] += d / 4;
        else heard.push([q + sum / 4, d / 4, midi]);
        air += (d / 4) * second;
        if (/<breath-mark/.test(n)) {
          slow = Math.max(slow, air);
          air = 0;
          bad(slur && !/slur type="stop"/.test(n), 'breath under a slur');
        }
        const start = /<slur type="start"/.test(n),
          stop = /<slur type="stop"/.test(n);
        bad(start && stop, 'slur of one note');
        bad(start && slur, 'slur within a slur');
        bad(stop && !slur, 'slur from nowhere');
        slur = start ? 1 : stop ? 0 : slur;
        bad(/<staccato/.test(n) && (slur || stop), 'dot under a slur');
      }
      sum += d;
    }
    // the exercises that go over two bars under a slur are the ones of sound
    if (!['semitones', 'octaves'].includes(r.kind)) bad(slur, 'slur that leaves its bar');
    bad(beam, 'beam that leaves its bar');
    bad(sum !== (beats * 16) / value, 'bar that does not add up');
    q += sum / 4;
  });
  slow = Math.max(slow, air);
  const starts = (xml.match(/<slur type="start"/g) ?? []).length,
    stops = (xml.match(/<slur type="stop"/g) ?? []).length,
    last = heard.at(-1)!;
  bad(slur || starts !== stops, 'slurs left open');
  bad(slow > 16, 'nowhere to breathe');
  bad(mod(last[2], 12) !== tonicPc || last[1] < 3, 'it does not end on a long tonic');
  bad(
    JSON.stringify(heard) !== JSON.stringify(info.solo.map((x) => x.slice(0, 3))),
    'the guide plays something else',
  );
  bad(info.played![0].length !== heard.length, 'the guide leaves notes out');
  bad(info.end !== q || info.bars !== bars.length, 'length');
  bad(info.duration < 18 || info.duration > 200, `lasts ${Math.round(info.duration)} s`);
  bad(info.level < 1 || info.level > 5, 'level');
  bad((r.art === 'double') !== /<text>t<\/text>/.test(xml) && r.art !== 'all', 'tongue');
  bad(!/light-heavy/.test(bars.at(-1)!), 'final barline');
  if (r.span === '1' && ['scale', 'arpeggio', 'long', 'swell'].includes(r.kind) && !chord(r))
    bad(info.range[1] > 86, 'one octave, but too high');
  return [...out];
}

/** The ids, and the faults of each: one line for each kind of fault, with the first exercises that have it */
export function review(kinds: Kind[]) {
  const all = everyDrill().filter((r) => kinds.includes(r.kind)),
    found = new Map<string, string[]>();
  for (const r of all) for (const f of faults(r)) found.set(f, [...(found.get(f) ?? []), write(r)]);
  expect(all.length).toBeGreaterThan(100);
  expect([...found].map(([f, l]) => `${f}: ${l.length}, ${l.slice(0, 4).join(' ')}`)).toEqual([]);
}
