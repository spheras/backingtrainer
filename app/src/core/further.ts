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
type Of = Pick<PieceCard, 'id' | 'title' | 'subtitle' | 'composer'> &
  Partial<Pick<PieceCard, 'made' | 'was' | 'library' | 'collection'>>;
const WORKS = pages.works as Record<string, (string | null)[]>,
  /** Whose name finds other works: a “Volkslied” or a “Ständchen” is any of a hundred. Asked for by the first words, or by where it comes from. */
  SEARCHES = pages.searches as Record<string, string>,
  PEOPLE = pages.people as Record<string, string[]>,
  NOBODY = /^(traditional|anonymous|tutti academy)/i;

/** A song with its piano: others sing it, and with the name of an instrument what comes out is another work */
export const sung = (c: Of) => c.collection === 'Concert songs';

/** What it was written for, if that is not what is played here: whoever hears it elsewhere will hear something else. The arrangements of a teacher say it under their title. */
export function first(c: Of, rights = ''): string | null {
  if (c.made || /originally/i.test((c.was?.[1] ?? c.subtitle) || '')) return null;
  if (rights.includes('The voice goes to the solo instrument')) return 'voice and piano';
  return (pages.first as Record<string, string>)[c.id] ?? null;
}

/** What its own author gave to a library is nowhere else yet */
const given = (c: Of, rights = '') =>
  /^tutti academy$/i.test(c.composer) || rights.startsWith(`Work by ${c.composer}, under`);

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

const plain = (s: string) => s.replace(/\s*\([^)]*\)/g, ''),
  /** What stands under a title and is not the name of the work in its own language */
  SAYS =
    /\d{4}|\dth |^(from|the|op\.|hob\.|for|five) |traditional|carol|song|dance|jig|reel|hornpipe|polka|waltz|round|march|ballad|version|symphony|voices|reader|orchésographie|andalusia/i,
  NUMBER = /\b(BWV|TWV|HWV|RV|K\.|D|Op\.|op\.|Hob\.)( Anh\.)? ?[\w:.]*\d[\w:]*( ?no\. ?\d+)?/i;

/**
 * What is asked for: how the work is known, who made it, and on what.
 * Everything in English or in the language of the work, whoever asks: there are many more of those, and they are the same music. But a title that we
 * translated is of no use: “Rice pudding” is found as “Arroz con leche”, which is under it.
 */
export function search(c: Of, on = '', rights = ''): string | null {
  if (c.made || given(c, rights)) return null;
  const link = (words: string[]) =>
    `https://www.youtube.com/results?${new URLSearchParams({ search_query: words.filter(Boolean).join(' ') })}`;
  if (SEARCHES[c.id]) return link([SEARCHES[c.id]]);
  const p = page(c, 'en'),
    [title, subtitle] = c.was ?? [c.title, c.subtitle ?? ''],
    who = NOBODY.test(c.composer) ? '' : c.composer.replace(/^attributed to /i, ''),
    surname = who.split(' ').at(-1)!,
    head = subtitle.split(' · ')[0].trim(),
    from = p?.kind === 'from' && plain(p.title) === head,
    called = title
      .replace(/ · \d+$/, '')
      .replace(/^Theme from (the )?/, '')
      .replace(/,? (a round for two|for two|in canon|easy version|first part)$/, '');
  let words: string[];
  if (p?.kind === 'work') words = [plain(p.title)];
  else if (c.library) words = [called, NUMBER.exec(called) ? '' : (NUMBER.exec(subtitle)?.[0] ?? '')];
  else if (from) words = [called, head];
  else if (head && !SAYS.test(head) && !(who && head.includes(surname))) words = [head];
  else words = [called, who || called.includes(head) ? '' : head];
  if (who && !words.join(' ').includes(surname)) words.push(who);
  return link([...words, sung(c) ? '' : on]);
}
