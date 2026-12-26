import type { PieceCard } from './types';
import { byline, person } from './people';

/** The style of a piece, in the order of history. It comes from who wrote it: whoever is new in the catalogue needs a place here (a test reminds of it). */
export const STYLES = [
  'Medieval y renacentista',
  'Barroco',
  'Clasicismo',
  'Romanticismo',
  'Siglo XX y actual',
  'Popular',
] as const;
const [OLD, BAR, CLA, ROM, NEW, POP] = STYLES;
const WHO: Record<string, string> = Object.fromEntries(
  (
    [
      [BAR, 'Bach/JS Händel/GF Telemann/GP Pachelbel/J Purcell/H Petzold/C O’Carolan/T Ligorio/AM Quantz/JJ'],
      [CLA, 'Haydn/J Mozart/WA Beethoven/L Shield/W Zelter/CF Schulz/JA'],
      [
        ROM,
        'Schubert/F Schumann/R Schumann/C Hensel/F Reichardt/L Cornelius/P Brahms/J Weber/CM Silcher/F Gruber/FX Werner/H Chopin/F Grieg/E Dvořák/A Chaikovski/PI Wagner/R Gounod/C Viardot/P Massenet/J Holmès/A Andersen/J Köhler/E Fauré/G Elgar/E Sullivan/A Tegnér/A Ebel/E Gauntlett/HJ',
      ],
      [NEW, 'Satie/E Garner/E Kondo/KM Giacchino/M Jobim/AC Amuedo/J BackingTrainer/'],
      [
        POP,
        'Foster/S Work/HC Cottrau/T Dacre/H Gonzaga/C Lyra/JW Winner/J Ridley/G Macpherson/C Bland/JA Skinner/JS Liliʻuokalani/R Hill/PM Simon/LV Pierpont/JL',
      ],
    ] as [string, string][]
  ).flatMap(([s, l]) => l.split(' ').map((k) => [k, s])),
);
/** '' for the scores that the family brings, when their author is not known here */
export const style = (p: PieceCard): string =>
  byline(p.composer) === 'Tradicional'
    ? /siglos? (XII|XIII|XIV|XV|XVI)(?!I)|\b1[2-5]\d\d\b/.test(p.es ?? p.subtitle)
      ? OLD
      : POP
    : (WHO[person(p.composer)] ?? '');
