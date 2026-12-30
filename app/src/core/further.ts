import pages from './further.json';
import type { PieceCard } from './types';

/**
 * Where to read about a work, and where to hear it: outside the app.
 * The pages of Wikipedia are written down one by one (further.json), and never looked for by their title: a “Minuet” would open any other one.
 * Who has none of its own takes the one of the opera, the cycle or the symphony it comes from, or of its dance; and then, of who composed it.
 * A page may be only in English, or only in Spanish (`null` in the place of the English one).
 * YouTube is only a search: a video goes away any day, and nobody has listened to them for us.
 */
type Kind = 'work' | 'from' | 'form' | 'by';
export interface Page {
  kind: Kind;
  title: string;
  lang: 'en' | 'es';
  href: string;
}
type Of = Pick<PieceCard, 'id' | 'title' | 'subtitle' | 'composer'> & Partial<Pick<PieceCard, 'made'>>;
const WORKS = pages.works as Record<string, (string | null)[]>,
  PEOPLE = pages.people as Record<string, string[]>,
  NOBODY = /^(traditional|anonymous|tutti academy)/i;

/** A movement has the page of its work */
const written = (id: string) => WORKS[id] ?? WORKS[id.replace(/-\d+$/, '')];

export function page(c: Of, lang: string): Page | null {
  if (c.made) return null;
  const own = written(c.id),
    [kind, en, es] = own ?? ['by', ...(PEOPLE[c.composer] ?? [])];
  const l = es && (lang === 'es' || !en) ? 'es' : 'en',
    title = l === 'es' ? es : en;
  if (!title) return null;
  return {
    kind: kind as Kind,
    title,
    lang: l,
    href: `https://${l}.wikipedia.org/wiki/${encodeURIComponent(title.replaceAll(' ', '_'))}`,
  };
}

/** What is asked for: how the work is known, who made it, and on what */
export function search(c: Of, lang: string, on = ''): string | null {
  if (c.made || /^tutti academy/i.test(c.composer)) return null;
  const p = page(c, lang),
    plain = (s: string) => s.replace(/\s*\([^)]*\)/g, ''),
    name = p?.kind === 'work' ? plain(p.title) : c.title,
    who = NOBODY.test(c.composer) ? '' : c.composer.replace(/^attributed to /i, ''),
    // Under the title there is its name in its own language, and it is by that one that it is found
    under = p?.kind === 'work' ? '' : (c.subtitle ?? '').split('·')[0].trim(),
    surname = who.split(' ').at(-1)!;
  const words = [
    name,
    who && under.includes(surname) ? '' : under,
    name.includes(surname) && who ? '' : who,
    on,
  ];
  return `https://www.youtube.com/results?${new URLSearchParams({ search_query: words.filter(Boolean).join(' ') })}`;
}
