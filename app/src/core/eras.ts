import type { PieceCard } from './types';
import { byline, person } from './people';

/** The style of a piece, in the order of history. It comes from who wrote it: whoever is new in the catalogue needs a place here (a test reminds of it). */
export const STYLES = [
  'Medieval and Renaissance',
  'Baroque',
  'Classical',
  'Romantic',
  '20th century to today',
  'Folk',
] as const;
const [OLD, BAR, CLA, ROM, NEW, POP] = STYLES;
const WHO: Record<string, string> = Object.fromEntries(
  (
    [
      [OLD, 'Arbeau/T Encina/J Alfonso_X/'],
      [
        BAR,
        'Eyck/J Charpentier/MA Vivaldi/A Bach/JS Handel/GF Telemann/GP Pachelbel/J Purcell/H Petzold/C O’Carolan/T Liguori/A Quantz/JJ Valentine/R Marcello/B Boismortier/JB Philidor/AD Barre/ML Rameau/J Rameau/JP Marcello/A',
      ],
      [
        CLA,
        'Haydn/J Mozart/WA Beethoven/L Shield/W Zelter/CF Schulz/JA Devienne/F Gluck/CW Gossec/F Gossec/FJ Hoffstetter/R',
      ],
      [
        ROM,
        'Schubert/F Schumann/R Schumann/C Hensel/F Reichardt/L Cornelius/P Brahms/J Weber/CM Rossini/G Verdi/G Offenbach/J Strauss_I/J Strauss_II/J Elgar/E Denza/L Beyer/F Diabelli/A Reinecke/C Kent/J Silcher/F Gruber/FX Werner/H Chopin/F Grieg/E Dvořák/A Tchaikovsky/PI Wagner/R Gounod/C Viardot/P Massenet/J Holmès/A Andersen/J Köhler/E Silva/P Gariboldi/G Fauré/G Elgar/E Sullivan/A Tegnér/A Ebel/E Gauntlett/HJ Bizet/G Mendelssohn/F Liszt/F Bellini/V Donizetti/G Glinka/M Saint-Saëns/C Rimsky-Korsakov/N Mascagni/P Puccini/G MacDowell/E Tárrega/F Borodin/A Field/J Monti/V',
      ],
      [
        NEW,
        'Satie/E Bartók/B Robles/DA Garner/E Kondo/KM Giacchino/M Jobim/AC Amuedo/J Nielsen/C Gaubert/P Debussy/C Ravel/M Rachmaninoff/S Scriabin/A Joplin/S Nazareth/E Abreu/Z Echo/',
      ],
      [
        POP,
        'Mason/LW Lyte/EO Karow/K Reisman/A Parraguez/I Lisle/CJ Gomis/JR Larionov/I Rosas/J Foster/S Work/HC Cottrau/T Dacre/H Gonzaga/C Lyra/JW Winner/J Ridley/G Macpherson/C Bland/JA Skinner/JS Liliʻuokalani/Q Hill/PM Simon/LV Pierpont/JL',
      ],
    ] as [string, string][]
  ).flatMap(([s, l]) => l.split(' ').map((k) => [k.replace('_', ' '), s])),
);
WHO['Tutti Academy/'] = NEW; // the exercises of the house
/** '' for the scores that the family brings, when their author is not known here */
export const style = (p: Pick<PieceCard, 'composer' | 'subtitle' | 'en'>): string =>
  byline(p.composer) === 'Traditional'
    ? /\b1[2-6]th[ -]|\b1[2-5]\d\d\b/.test(p.en ?? p.subtitle)
      ? OLD
      : POP
    : (WHO[person(p.composer)] ?? '');
