import type { Hands } from '../../core/teachers';
/** What has to be seen of a keyboard: where the hands are, and what is pressed or looked for. Nothing in particular, all of it. */
export function nearHands(hands: Hands | undefined, ...more: string[][]): string[] | undefined {
  const l = [...(hands?.left ?? []), ...(hands?.right ?? []), ...more.flat()].filter(Boolean);
  return l.length ? l : undefined;
}
