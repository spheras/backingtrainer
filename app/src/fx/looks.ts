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
  { id: 'paper', name: 'Crema', tile: paper, page: '#f2e9d5', edge: '#f2e9d5', ink: '#1d1815' },
  { id: 'white', name: 'Blanco', tile: white, page: '#f9f8f5', edge: '#f9f8f5', ink: '#16181b' },
  {
    id: 'parchment',
    name: 'Pergamino',
    deep: 0.8,
    tile: parchment,
    page: '#e0c99f',
    edge: '#e0c99f',
    ink: '#2a190d',
  },
  {
    id: 'kraft',
    name: 'Reciclado',
    deep: 0.62,
    tile: kraft,
    page: '#cdad82',
    edge: '#cdad82',
    ink: '#1c120b',
  },
  {
    id: 'watercolour',
    name: 'Acuarela',
    tile: watercolour,
    page: '#eff1ed',
    edge: '#eff1ed',
    ink: '#1b2130',
  },
  {
    id: 'night',
    name: 'Noche',
    night: true,
    page: 'radial-gradient(120% 90% at 30% 15%,#17303a,#0a1a21 60%,#081318)',
    edge: '#0a1a21',
    ink: '#f7f0e1',
  },
  {
    id: 'slate',
    name: 'Pizarra',
    night: true,
    tile: slate,
    page: '#2b3b36',
    edge: '#2b3b36',
    ink: '#f2f1e8',
  },
  {
    id: 'walnut',
    name: 'Nogal',
    night: true,
    tile: walnut,
    page: '#362318',
    edge: '#362318',
    ink: '#f6e7cd',
  },
  { id: 'black', name: 'Negro', night: true, page: '#000', edge: '#000', ink: '#e9e4d8' },
];
export const paperOf = (id: string) => PAPERS.find((p) => p.id === id) ?? PAPERS[0];
export const pageStyle = (p: Paper) => ({
  '--page': p.page,
  '--tile': p.tile ? `url(${p.tile})` : 'none',
  '--edge': p.edge,
  '--pen': p.ink,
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
  { id: 'none', name: 'Tinta', note: 'Todas del color de la tinta' },
  {
    id: 'names',
    name: 'Por nombre',
    note: 'Cada nota tiene siempre su color, como en las campanas de colores del colegio',
  },
  { id: 'height', name: 'Por altura', note: 'De azul, la más grave de la pieza, a rojo, la más aguda' },
] as const;
export type Hue = (typeof HUES)[number]['id'];
export const DO = ['Do', 'Re', 'Mi', 'Fa', 'Sol', 'La', 'Si'];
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
  ['white', 'Blanco', '#ffffff'],
  ['amber', 'Ámbar', '#ffb02e'],
  ['red', 'Rojo', '#f0502d'],
  ['green', 'Verde', '#2fb878'],
  ['blue', 'Azul', '#3f97f0'],
  ['violet', 'Violeta', '#9a6bf0'],
] as const;
/** The same colours as ink, to be read on light papers and on dark ones. White cannot be: a note is painted red instead. */
const INKS: Record<string, [string, string]> = {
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
export const toneOf = (id: string) => (TONES.find((t) => t[0] === id) ?? TONES[0])[2];
export const CURSORS = [
  ['frame', 'Rectángulo'],
  ['block', 'Franja'],
  ['glow', 'Luz'],
  ['line', 'Línea'],
  ['none', 'Ninguno'],
] as const;
/** Bars between the moment a note sounds and the moment it goes */
export const GOES = [
  [0, 'Al tocarla'],
  [1, 'Un compás después'],
  [2, 'Dos compases después'],
  [4, 'Cuatro compases después'],
] as const;
