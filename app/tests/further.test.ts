import { describe, expect, it } from 'vitest';
import pages from '../src/core/further.json';
import { first, page, search } from '../src/core/further';
const c = (x: object) => ({ id: 'x', title: 'X', subtitle: '', composer: 'Traditional', ...x }),
  asked = (u: string | null) => new URL(u!).searchParams.get('search_query');
describe('to know more about a work', () => {
  it('opens its own page, in the language of who reads if there is one', () => {
    const elise = c({ id: 'para-elisa', title: 'Für Elise', composer: 'Ludwig van Beethoven' });
    expect(page(elise, 'es')).toMatchObject({ kind: 'work', lang: 'es', title: 'Para Elisa' });
    expect(page(elise, 'en')!.href).toBe('https://en.wikipedia.org/wiki/F%C3%BCr_Elise');
    expect(page(c({ id: 'londonderry' }), 'es')!.lang).toBe('en');
  });
  it('without one, the page of who composed it; and if nobody knows, none', () => {
    expect(page(c({ composer: 'Franz Schubert' }), 'es')!.kind).toBe('by');
    expect(page(c({}), 'es')).toBeNull();
    expect(page(c({ id: 'para-elisa', made: true }), 'es')).toBeNull();
  });
  it('looks for it in English or in its own language, never by a title that we translated', () => {
    const was = (title: string, subtitle: string, composer = 'Traditional', more = {}) =>
      asked(
        search(c({ title: 'Otro', subtitle: 'otro', composer, was: [title, subtitle], ...more }), 'flute'),
      );
    expect(was('Rice pudding', 'Arroz con leche · Spain and Latin America')).toBe('Arroz con leche flute');
    expect(was('By the sea', 'Am Meer, D. 957', 'Franz Schubert')).toBe(
      'Am Meer, D. 957 Franz Schubert flute',
    );
    expect(was('Off She Goes', 'Jig')).toBe('Off She Goes Jig flute');
    expect(was('Swallowtail Jig', 'Jig')).toBe('Swallowtail Jig flute');
    expect(was('Theme from Swan Lake', 'The oboe’s tune', 'Pyotr Ilyich Tchaikovsky')).toBe(
      'Swan Lake Pyotr Ilyich Tchaikovsky flute',
    );
    expect(was('Sonata in A minor · 3', 'Op. 2 No. 10 · Largo', 'Benedetto Marcello', { library: 'x' })).toBe(
      'Sonata in A minor Op. 2 No. 10 Benedetto Marcello flute',
    );
    expect(asked(search(c({ id: 'canon-pachelbel', composer: 'Johann Pachelbel' })))).toBe(
      "Pachelbel's Canon",
    );
    expect(search(c({ composer: 'Tutti Academy' }))).toBeNull();
    // Given by who wrote it: there is no recording of it anywhere
    const new_ = c({ composer: 'Somebody New' });
    expect(search(new_, 'flute', 'Work by Somebody New, under the CC BY-SA licence.')).toBeNull();
    expect(search(new_, 'flute', 'Work in the public domain.')).not.toBeNull();
  });
  it('a name that is of many works is asked for by its first words, and a song without an instrument', () => {
    const song = { collection: 'Concert songs', composer: 'Johannes Brahms' };
    expect(asked(search(c({ id: 'golondrinas-brahms', ...song }), 'flute'))).toContain('Die Schwälble');
    expect(
      asked(search(c({ title: 'The blacksmith', subtitle: 'Der Schmied, Op. 19 No. 4', ...song }), 'flute')),
    ).toBe('Der Schmied, Op. 19 No. 4 Johannes Brahms');
  });
  it('an adaptation says what the original is for', () => {
    expect(first(c({ id: 'para-elisa' }))).toBe('piano');
    expect(first(c({}), 'Score from X. The voice goes to the solo instrument; the piano is…')).toBe(
      'voice and piano',
    );
    expect(first(c({ subtitle: 'Op. 9 · originally for piano' }))).toBeNull();
    expect(first(c({}))).toBeNull();
  });
  it('one that is only in Spanish is opened in Spanish', () => {
    const id = Object.entries(pages.works).find(([, v]) => v[1] === null)![0];
    expect(page(c({ id }), 'en')!.lang).toBe('es');
  });
  it('says what each page is', () => {
    for (const [k, v] of Object.entries(pages.works)) expect(['work', 'from', 'form'], k).toContain(v[0]);
  });
});
