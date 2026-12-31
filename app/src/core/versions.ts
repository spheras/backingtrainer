import type { PieceCard, Version } from './types';

/** How the versions of a work are called. Few works have more than one: it is written by hand, in tools/texts/versions.txt */
export const VERSIONS: Record<Version, string> = {
  easy: 'Easy version',
  short: 'Short version',
  main: '',
  whole: 'Complete version',
};
const ORDER = Object.keys(VERSIONS);

/** What has to be known before opening it. The easy ones already say it in their title, and the main one has no name but its own. */
export const notable = (c: PieceCard) =>
  c.version?.kind === 'short' || c.version?.kind === 'whole' ? VERSIONS[c.version.kind] : '';

/** The other versions of the same work, from the easiest to the whole one */
export const others = (c: PieceCard, all: PieceCard[]): PieceCard[] =>
  c.version
    ? all
        .filter((x) => x.id !== c.id && x.library === c.library && x.version?.of === c.version!.of)
        .sort((a, b) => ORDER.indexOf(a.version!.kind) - ORDER.indexOf(b.version!.kind))
    : [];
