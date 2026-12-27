import type { Settings } from './types';

/** The background of the app. The plain ones only change what is behind. The old ones, one for each time in which music was heard in another way,
 *  bring their own lights, their letters and a drawing. The colours are in style.css, one class for each. Children have their own, which is always the same. */
const LIT: [string, string] = ['#ff7a59', '#ffb454'];
export const THEMES: {
  id: Settings['theme'];
  name: string;
  bg: string;
  card: string;
  ink: string;
  /** what is lit: the main button, and what is pointed out */ lit: [string, string];
  /** the letters of its titles */ font?: string;
}[] = [
  { id: 'night', name: 'Midnight', bg: '#0f1424', card: '#2a3556', ink: '#f7f0e1', lit: LIT },
  { id: 'walnut', name: 'Walnut', bg: '#21140d', card: '#523727', ink: '#f7f0e1', lit: LIT },
  { id: 'plum', name: 'Curtain', bg: '#1d1019', card: '#4a2e42', ink: '#f7f0e1', lit: LIT },
  { id: 'coal', name: 'Charcoal', bg: '#171514', card: '#3b3531', ink: '#f7f0e1', lit: LIT },
  { id: 'green', name: 'Lagoon', bg: '#0c2027', card: '#1f4550', ink: '#f7f0e1', lit: LIT },
  { id: 'cream', name: 'Cream', bg: '#f3eadb', card: '#fffaf0', ink: '#2c2018', lit: LIT },
  {
    id: 'gramophone',
    name: 'Gramophone',
    bg: '#14100f',
    card: '#43322b',
    ink: '#f6ead2',
    lit: ['#e0a94e', '#f0c674'],
    font: 'Limelight',
  },
  {
    id: 'vinyl',
    name: 'Record player',
    bg: '#2a1220',
    card: '#5c2c3c',
    ink: '#fdeccf',
    lit: ['#ff8a3d', '#ffc145'],
    font: 'Caprasimo',
  },
  {
    id: 'cassette',
    name: 'Cassette',
    bg: '#150a2b',
    card: '#3d2370',
    ink: '#f4ecff',
    lit: ['#ff6ec0', '#ffd166'],
    font: 'Righteous',
  },
  {
    id: 'arcade',
    name: 'Arcade',
    bg: '#0a0a14',
    card: '#2b2b52',
    ink: '#f2f5ff',
    lit: ['#ff6464', '#ffd83d'],
    font: 'Pixelify Sans',
  },
];
/** The class of the page, and the colour of the bars of the telephone */
export function wear(id: string, kids: boolean) {
  const x = THEMES.find((y) => y.id === id) ?? THEMES[0],
    l = document.documentElement.classList;
  for (const y of THEMES) l.toggle(`t-${y.id}`, y === x && !kids);
  l.toggle('kids', kids);
  document.querySelector('meta[name=theme-color]')?.setAttribute('content', kids ? '#cdefff' : x.bg);
}
