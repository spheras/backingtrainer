import type { Sung } from '../audio/voice';

/** How a note is played, in letters: s slurred from the one before, r the same tongue under a slur, . staccato, - tenuto, > accent, ^ strong
 *  accent, `,` a breath after it, | the end of a phrase, n no vibrato. Without any, a tongued note. */
export type How = string;
interface Written {
  q: number;
  d: number;
  m: number;
  joined: boolean;
  tags: Set<string>;
  tie: boolean;
  grace: number[];
  graced: boolean;
}
const STEP: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 },
  SAID =
    /<(staccato|staccatissimo|tenuto|accent|strong-accent|breath-mark|fermata|slur|tie|chord|grace)\b([^>]*)>/g,
  SHORT = ['staccato', 'staccatissimo'],
  AGAIN = [...SHORT, 'tenuto'];
const any = (t: Set<string>, l: string[]) => l.some((x) => t.has(x)),
  part = (x: string, tag: string) => new RegExp(`<${tag}\\b[^>]*>\\s*([^<]*)<`).exec(x)?.[1] ?? '';

/** The notes as they are written, out of the text of a MusicXML file. Not with an XML reader: this has to work also away from the page. */
function written(xml: string): Written[] {
  const N: Written[] = [],
    open = new Set<string>();
  let q = 0,
    div = 1,
    grace: number[] = [],
    first = false;
  const one = xml.slice(xml.indexOf('<part '), xml.indexOf('</part>'));
  for (const [, tag, x] of one.matchAll(/<(note|backup|forward|attributes)\b[^>]*>([^]*?)<\/\1>/g)) {
    if (tag === 'attributes') {
      div = +part(x, 'divisions') || div;
      continue;
    }
    const long = +part(x, 'duration') / div || 0;
    if (tag !== 'note') {
      q += tag === 'forward' ? long : -long;
      continue;
    }
    const tags = new Set<string>();
    const on: string[] = [],
      off: string[] = [];
    let tie = false;
    for (const [, t, more] of x.matchAll(SAID)) {
      const type = /type="(\w+)"/.exec(more)?.[1],
        n = /number="(\w+)"/.exec(more)?.[1] ?? '1';
      if (t === 'slur') {
        if (type === 'start') on.push(n);
        else if (type === 'stop') off.push(n);
      } else if (t === 'tie') tie ||= type === 'start';
      else tags.add(t);
    }
    const joined = open.size > 0;
    for (const n of off) open.delete(n);
    for (const n of on) open.add(n);
    if (tags.has('chord')) continue;
    if (x.includes('<pitch')) {
      const m = STEP[part(x, 'step')] + Math.round(+part(x, 'alter') || 0) + 12 * +part(x, 'octave') + 12,
        was = N[N.length - 1];
      if (tags.has('grace')) {
        if (!grace.length) first = joined;
        grace.push(m);
        continue;
      }
      if (was?.tie) {
        was.d += long;
        for (const t of ['fermata', 'breath-mark']) if (tags.has(t)) was.tags.add(t);
      } else {
        N.push({ q, d: long, m, joined, tags, tie, grace, graced: grace.length > 0 && first });
        grace = [];
      }
      N[N.length - 1].tie = tie;
    }
    q += long;
  }
  return N;
}

/** Says of each note that is played how the score wants it. What is not drawn, as the notes of a trill, goes slurred to its note. Nothing is
 *  said if the score has repeats to be unfolded, or if it cannot be read. */
export function phrased(xml: string, played: Sung[]): Sung[] {
  if (/<repeat\b|<score-timewise/.test(xml)) return played;
  const N = written(xml);
  if (!N.length) return played;
  // An instrument may sound higher or lower than it is written
  const off = new Map<number, number>();
  for (let k = 0, i = 0; i < played.length && i < 60; i++) {
    while (k + 1 < N.length && N[k + 1].q <= played[i][0] + 0.02) k++;
    if (Math.abs(N[k].q - played[i][0]) < 0.02) {
      const d = played[i][2] - N[k].m;
      off.set(d, (off.get(d) ?? 0) + 1);
    }
  }
  const up = [...off].sort((a, b) => b[1] - a[1])[0]?.[0] ?? 0,
    out: Sung[] = [];
  let k = 0,
    crushed = false;
  played.forEach((n, i) => {
    while (k + 1 < N.length && N[k + 1].q <= n[0] + 0.02) k++;
    const s = N[k],
      nx = N[k + 1] as Written | undefined,
      prev = N[k - 1] as Written | undefined,
      m = n[2] - up,
      here = Math.abs(n[0] - s.q) < 0.02,
      before =
        !!nx?.grace.length && n[0] > nx.q - 0.6 && nx.grace.includes(m) && m !== s.m && n[0] > s.q + 0.02,
      lean = s.grace.length > 0 && here && m !== s.m; // an appoggiatura, on the beat
    let how = '',
      long = n[1];
    if ((before || lean) && !crushed)
      how = (before ? nx! : s).graced ? 's' : ''; // the first of the small notes has the tongue
    else if (!here || crushed) how = 's';
    else {
      const dots = any(s.tags, SHORT);
      if (s.grace.length ? s.graced : s.joined)
        how =
          (prev && any(prev.tags, AGAIN) && any(s.tags, AGAIN)) || prev?.m === s.m ? 'r' : dots ? 's.' : 's';
      else if (dots) how = '.';
      if (s.tags.has('tenuto')) how += '-';
      if (s.tags.has('accent')) how += '>';
      if (s.tags.has('strong-accent')) how += '^';
    }
    if (s.tags.has('breath-mark') && (!nx || n[0] + n[1] > nx.q - 0.3)) how += ',';
    if ((s.tags.has('fermata') || !nx || nx.q > s.q + s.d + 0.05) && n[0] + n[1] > s.q + 0.4 * s.d)
      how += '|';
    // As long as it is written: how much of it sounds is for the way of playing it to say
    const next = played[i + 1];
    if (
      here &&
      n[1] > 0.4 * s.d &&
      !how.includes(',') &&
      (!how.includes('|') || how.includes('.')) &&
      !(next && next[0] < s.q + s.d - 0.02)
    )
      long = s.d;
    out.push([n[0], long, n[2], n[3], how]);
    crushed = before;
  });
  return out;
}
