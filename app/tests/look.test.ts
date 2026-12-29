import { describe, expect, it } from 'vitest';
import { due, excerpt, Hears, kept, L, type Look } from '../src/core/look';

const look = (day: number): Look => ({ day, takes: [] }),
  bar = (n: number, inside: string, more = '') => `<measure number="${n}"${more}>${inside}</measure>`,
  NOTE = '<note><pitch><step>A</step><octave>4</octave></pitch><duration>1</duration></note>',
  REST = '<note><rest/><duration>4</duration></note>';

describe('the look back', () => {
  it('is once a month, and the first one after some days of playing', () => {
    expect(due(undefined, 100, L.days - 1)).toBe(false);
    expect(due(undefined, 100, L.days)).toBe(true);
    expect(due(100, 100 + L.every - 1, 50)).toBe(false);
    expect(due(100, 100 + L.every, 50)).toBe(true);
  });
  it('keeps the first one for ever, and the last ones', () => {
    let l: Look[] = [];
    for (let i = 0; i < 30; i++) l = kept(l, look(i * 28));
    expect(l).toHaveLength(L.keep);
    expect(l[0].day).toBe(0);
    expect(l.at(-1)!.day).toBe(29 * 28);
    // Said again on the same day, it is the same one
    expect(kept(l, { ...look(29 * 28), best: 'now' }).at(-1)!.best).toBe('now');
    expect(kept(l, look(29 * 28))).toHaveLength(L.keep);
  });
  it('says how long a note was, and is over with a silence', () => {
    const h = new Hears('note');
    for (let i = 0; i < 40; i++) expect(h.hear(null, 0, 20)).toBe(false);
    // Out of tune by nearly half a semitone, going to one side and the other, it is still one note
    for (let i = 0; i < 300; i++) expect(h.hear(i % 2 ? 69 : 70, i % 2 ? 48 : -48, 20)).toBe(false);
    let over = false;
    for (let i = 0; i < 100 && !over; i++) over = h.hear(null, 0, 20);
    expect(over).toBe(true);
    expect(h.facts.seconds).toBeCloseTo(6, 0);
    expect(h.facts.sway).toBeLessThan(L.still);
  });
  it('gives up when nobody plays', () => {
    const h = new Hears('scale');
    let n = 0;
    while (!h.hear(null, 0, 50)) n++;
    expect(h.lost).toBe(true);
    expect(n * 50).toBeLessThan(16_000);
  });
  it('takes the bars from the first one that sounds, with the key and the beat that they had', () => {
    const xml = `<score-partwise><part-list><score-part id="P1"><part-name>a</part-name></score-part><score-part id="P2"><part-name>b</part-name></score-part></part-list><part id="P1">${bar(1, `<attributes><divisions>4</divisions><key><fifths>2</fifths></key><time><beats>3</beats><beat-type>4</beat-type></time><clef><sign>G</sign></clef></attributes>${REST}`)}${bar(2, REST)}${bar(3, NOTE)}${bar(4, NOTE)}${bar(5, NOTE)}</part><part id="P2">${bar(1, NOTE)}</part></score-partwise>`,
      x = excerpt(xml, 2);
    expect(x.match(/<measure /g)).toHaveLength(2);
    expect(x).toContain(
      '<measure number="3"><attributes><divisions>4</divisions><key><fifths>2</fifths></key>',
    );
    expect(x).not.toContain('P2');
    expect(new RegExp('</part></score-partwise>$').test(x)).toBe(true);
    const upbeat = xml.replace('number="3"', 'number="3" implicit="yes"');
    expect(excerpt(upbeat, 2).match(/<measure /g)).toHaveLength(3);
  });
});
