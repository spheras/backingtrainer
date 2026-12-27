import type { Settings } from './types';

/** The background of the app. What is lit on it (coral, amber, teal) is the same in all of them: only what is behind changes, and the colours
 *  are in style.css, one class for each. Children have their own, which is always the same. */
export const THEMES: { id: Settings['theme']; name: string; bg: string; card: string; ink: string }[] = [
  { id: 'night', name: 'Midnight', bg: '#0f1424', card: '#2a3556', ink: '#f7f0e1' },
  { id: 'walnut', name: 'Walnut', bg: '#21140d', card: '#523727', ink: '#f7f0e1' },
  { id: 'plum', name: 'Curtain', bg: '#1d1019', card: '#4a2e42', ink: '#f7f0e1' },
  { id: 'coal', name: 'Charcoal', bg: '#171514', card: '#3b3531', ink: '#f7f0e1' },
  { id: 'green', name: 'Lagoon', bg: '#0c2027', card: '#1f4550', ink: '#f7f0e1' },
  { id: 'cream', name: 'Cream', bg: '#f3eadb', card: '#fffaf0', ink: '#2c2018' },
];
/** The class of the page, and the colour of the bars of the telephone */
export function wear(id: string, kids: boolean) {
  const x = THEMES.find((y) => y.id === id) ?? THEMES[0],
    l = document.documentElement.classList;
  for (const y of THEMES) l.toggle(`t-${y.id}`, y === x && !kids);
  l.toggle('kids', kids);
  document.querySelector('meta[name=theme-color]')?.setAttribute('content', kids ? '#cdefff' : x.bg);
}
