import { describe, expect, it } from 'vitest';
import pages from '../src/core/further.json';
import { page, search } from '../src/core/further';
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
  it('looks for it by its name in its own language, by who made it, and on what', () => {
    expect(
      asked(
        search(
          c({ title: 'Junto al mar', subtitle: 'Am Meer, D. 957', composer: 'Franz Schubert' }),
          'es',
          'flauta',
        ),
      ),
    ).toBe('Junto al mar Am Meer, D. 957 Franz Schubert flauta');
    expect(asked(search(c({ id: 'canon-pachelbel', composer: 'Johann Pachelbel' }), 'en'))).toBe(
      "Pachelbel's Canon",
    );
    expect(search(c({ composer: 'Tutti Academy' }), 'es')).toBeNull();
  });
  it('one that is only in Spanish is opened in Spanish', () => {
    const id = Object.entries(pages.works).find(([, v]) => v[1] === null)![0];
    expect(page(c({ id }), 'en')!.lang).toBe('es');
  });
  it('says what each page is', () => {
    for (const [k, v] of Object.entries(pages.works)) expect(['work', 'from', 'form'], k).toContain(v[0]);
  });
});
