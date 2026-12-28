import paper from '../assets/paper.webp';
import white from '../assets/white.webp';
import parchment from '../assets/parchment.webp';
import kraft from '../assets/kraft.webp';
import watercolour from '../assets/watercolour.webp';
import slate from '../assets/slate.webp';
import walnut from '../assets/walnut.webp';

/** What the music is printed on. To add one: a function in tools/bt/paper.py and a line here. */
export interface Paper {
  id: string;
  name: string;
  /** light ink on a dark page */ night?: boolean;
  /** a paper neither light nor dark: colours need to be deeper */ deep?: number;
  tile?: string;
  /** colour under the tile, or the whole page without one */ page: string;
  edge: string;
  ink: string;
}
export const PAPERS: Paper[] = [
  { id: 'paper', name: 'Cream', tile: paper, page: '#f2e9d5', edge: '#f2e9d5', ink: '#1d1815' },
  { id: 'white', name: 'White', tile: white, page: '#f9f8f5', edge: '#f9f8f5', ink: '#16181b' },
  {
    id: 'parchment',
    name: 'Parchment',
    deep: 0.8,
    tile: parchment,
    page: '#e0c99f',
    edge: '#e0c99f',
    ink: '#2a190d',
  },
  {
    id: 'kraft',
    name: 'Recycled',
    deep: 0.62,
    tile: kraft,
    page: '#cdad82',
    edge: '#cdad82',
    ink: '#1c120b',
  },
  {
    id: 'watercolour',
    name: 'Watercolour',
    tile: watercolour,
    page: '#eff1ed',
    edge: '#eff1ed',
    ink: '#1b2130',
  },
  {
    id: 'night',
    name: 'Night',
    night: true,
    page: 'radial-gradient(120% 90% at 30% 15%,#17303a,#0a1a21 60%,#081318)',
    edge: '#0a1a21',
    ink: '#f7f0e1',
  },
  {
    id: 'slate',
    name: 'Slate',
    night: true,
    tile: slate,
    page: '#2b3b36',
    edge: '#2b3b36',
    ink: '#f2f1e8',
  },
  {
    id: 'walnut',
    name: 'Walnut',
    night: true,
    tile: walnut,
    page: '#362318',
    edge: '#362318',
    ink: '#f6e7cd',
  },
  { id: 'black', name: 'Black', night: true, page: '#000', edge: '#000', ink: '#e9e4d8' },
];
export const paperOf = (id: string) => PAPERS.find((p) => p.id === id) ?? PAPERS[0];
/** A colour for `rgb(var(--…-rgb) / 40%)`: `color-mix` does the same, but tablets from before 2023 do not know it */
export const channels = (hex: string) =>
  (hex.length < 7 ? [...hex.slice(1)].map((c) => c + c) : hex.match(/[^#]{2}/g)!)
    .map((c) => parseInt(c, 16))
    .join(' ');
export const pageStyle = (p: Paper) => ({
  '--page': p.page,
  '--tile': p.tile ? `url(${p.tile})` : 'none',
  '--edge': p.edge,
  '--edge-rgb': channels(p.edge),
  '--pen': p.ink,
  '--pen-rgb': channels(p.ink),
});

/** Colours of the notes. `day` is read on light papers and `dark` on dark ones: the same hue, never the same colour. */
const SCHOOL = {
  day: ['#cf2230', '#d4620c', '#a67c00', '#4f8f12', '#00807a', '#6a3fc4', '#c42a86'],
  dark: ['#ff6b6b', '#ff9f45', '#ffd83d', '#a3e048', '#3fdcc8', '#b99aff', '#ff86c8'],
};
/** From the lowest note of the piece to the highest */
const HEIGHT = {
  day: ['#2b3fb8', '#1670b8', '#00857a', '#4f8f12', '#a67c00', '#cc5a10', '#c4203c'],
  dark: ['#8d9bff', '#62b6ff', '#4fdcc4', '#a3e048', '#ffd83d', '#ffa04d', '#ff7285'],
};
export const HUES = [
  { id: 'none', name: 'Ink', note: 'All of them the colour of the ink' },
  {
    id: 'names',
    name: 'By name',
    note: 'Each note always has its colour, like the coloured bells at school',
  },
  { id: 'height', name: 'By pitch', note: 'From blue, the lowest in the piece, to red, the highest' },
] as const;
export type Hue = (typeof HUES)[number]['id'];
export const SCALE = ['C', 'D', 'E', 'F', 'G', 'A', 'B'];
const deeper = (c: string, k: number) =>
  '#' +
  [1, 3, 5]
    .map((i) =>
      Math.round(parseInt(c.slice(i, i + 2), 16) * k)
        .toString(16)
        .padStart(2, '0'),
    )
    .join('');
export const colours = (h: Hue, p: Paper) =>
  (h === 'height' ? HEIGHT : SCHOOL)[p.night ? 'dark' : 'day'].map((c) => (p.deep ? deeper(c, p.deep) : c));

export const TONES = [
  ['white', 'White', '#ffffff'],
  ['amber', 'Amber', '#ffb02e'],
  ['red', 'Red', '#f0502d'],
  ['green', 'Green', '#2fb878'],
  ['blue', 'Blue', '#3f97f0'],
  ['violet', 'Violet', '#9a6bf0'],
] as const;
/** The same colours as ink, to be read on light papers and on dark ones. White cannot be: a note is painted red instead. */
const INKS: Record<string, [string, string]> = {
  graphite: ['#54524f', '#cdc8bc'],
  amber: ['#b05a00', '#ffb02e'],
  red: ['#d81e0c', '#ff6d4d'],
  green: ['#0b7d4b', '#4fdc95'],
  blue: ['#1668c4', '#6fb6ff'],
  violet: ['#6f3fd0', '#b99aff'],
};
export const inkOf = (id: string, p: Paper) => {
  const c = (INKS[id] ?? INKS.red)[p.night ? 1 : 0];
  return p.deep ? deeper(c, p.deep) : c;
};
/** The pencils of the player (ui/jotter.ts). Red is missing: it belongs to the note that sounds and to the ear. */
export const LEADS = [
  ['graphite', 'Pencil'],
  ['blue', 'Blue'],
  ['green', 'Green'],
  ['violet', 'Violet'],
] as const;
export const leadStyle = (p: Paper) => Object.fromEntries(LEADS.map(([id]) => ['--' + id, inkOf(id, p)]));
export const toneOf = (id: string) => (TONES.find((t) => t[0] === id) ?? TONES[0])[2];
export const CURSORS = [
  ['frame', 'Rectangle'],
  ['measure', 'Whole bar'],
  ['block', 'Stripe'],
  ['glow', 'Light'],
  ['line', 'Line'],
  ['none', 'None'],
] as const;
/** Bars between the moment a note sounds and the moment it goes */
export const GOES = [
  [0, 'When played'],
  [1, 'One bar later'],
  [2, 'Two bars later'],
  [4, 'Four bars later'],
] as const;
