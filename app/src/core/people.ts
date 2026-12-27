import type { PieceCard } from './types';

/** “Ludwig van Beethoven” -> “Beethoven, Ludwig van”: people look composers up by their surname */
export function byline(composer: string): string {
  const c = composer.trim().replace(/^(attributed to|atribuid[ao] a) /i, '');
  if (!c) return 'Unknown';
  if (/^(traditional|anonymous|folk|tradicional|popular|an[oó]nimo)/i.test(c)) return 'Traditional';
  if (c === 'Tutti Academy') return c; // ours: it is not a person
  const [first, ...more] = c.split(/ (?:and|y) (?=\S)/),
    one = first.includes(' ') || !more.length,
    name = one ? first : c,
    rest = one && more.length ? ' and ' + more.join(' and ') : '';
  // “Johann Strauss II” is a Strauss; “Alfonso X” is only that
  const i = name.replace(/ [IVX]+$/, '').lastIndexOf(' ');
  return i < 0 ? name + rest : `${name.slice(i + 1)}, ${name.slice(0, i)}${rest}`;
}
/** “Bach, J. S.” and “Bach, Johann Sebastian” are the same person; “Bach, C. P. E.” is not */
export const person = (composer: string) => {
  const [last, names = ''] = byline(composer).split(', ');
  return (
    last +
    '/' +
    (names.match(/(^|[^\p{L}])\p{Lu}/gu) ?? [])
      .slice(0, 2)
      .map((x) => x.slice(-1))
      .join('')
  );
};
/** Everybody who signs one of these pieces, each with the longest form of the name */
export function called(pieces: PieceCard[]): Record<string, string> {
  const o: Record<string, string> = {};
  for (const p of pieces) {
    const b = byline(p.composer),
      k = person(p.composer);
    if (b.length > (o[k]?.length ?? 0)) o[k] = b;
  }
  return o;
}
