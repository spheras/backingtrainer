/** The sheets that a score is printed on, in points */
export const PAPERS = { A4: [595.28, 841.89], Letter: [612, 792] } as const;
export type Paper = keyof typeof PAPERS;
/** The one that is sold where the player lives, as far as their language says */
export const usual = (language: string): Paper =>
  /-(US|CA|MX|CO|CL|VE|PH|PR|GT|SV|CR|PA|NI|DO)$/i.test(language) ? 'Letter' : 'A4';

/** The least air between two lines of music, and the most */
const TIGHT = 12,
  LOOSE = 46;
/** Shares out lines of music of these heights among pages: on which one each goes, and at what height. `first` is how much is taken on the first page by what goes before the music. The air that is left on a full page goes between its lines. */
export function share(heights: number[], high: number, first = 0): { page: number; y: number }[] {
  const pages: number[][] = [[]];
  let used = first;
  heights.forEach((h, i) => {
    let now = pages[pages.length - 1];
    if (now.length && used + TIGHT + h > high) {
      pages.push((now = []));
      used = 0;
    }
    used += h + (now.length ? TIGHT : 0);
    now.push(i);
  });
  // One line alone on the last page looks forgotten
  const end = pages[pages.length - 1],
    before = pages[pages.length - 2];
  if (
    before &&
    end.length === 1 &&
    before.length > 2 &&
    heights[before[before.length - 1]] + TIGHT + heights[end[0]] <= high
  )
    end.unshift(before.pop()!);
  const out: { page: number; y: number }[] = [];
  let gap = (TIGHT + LOOSE) / 2;
  pages.forEach((l, page) => {
    const start = page ? 0 : first,
      free = (high - start - l.reduce((a, i) => a + heights[i], 0)) / Math.max(1, l.length - 1);
    // The last page has the air of the others, and not that of its own emptiness
    if (page < pages.length - 1) gap = Math.min(LOOSE, free);
    let y = start;
    for (const i of l) {
      out[i] = { page, y };
      y += heights[i] + Math.min(gap, free);
    }
  });
  return out;
}
