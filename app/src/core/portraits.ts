import { person } from './people';
/** Composers whose face is known: the files in assets/people, by the key of `person` (`tools/bt/bust.py` cuts them out, in grey, all of the same size) */
const WHO: Record<string, string> = {
  'Amuedo/J': 'amuedo',
  'Andersen/J': 'andersen',
  'Bach/JS': 'bach',
  'Barre/ML': 'barre',
  'Beethoven/L': 'beethoven',
  'Bizet/G': 'bizet',
  'Boismortier/JB': 'boismortier',
  'Brahms/J': 'brahms',
  'Tchaikovsky/PI': 'tchaikovsky',
  'Chopin/F': 'chopin',
  'Devienne/F': 'devienne',
  'Dvořák/A': 'dvorak',
  'Elgar/E': 'elgar',
  'Fauré/G': 'faure',
  'Gariboldi/G': 'gariboldi',
  'Gaubert/P': 'gaubert',
  'Gluck/CW': 'gluck',
  'Gonzaga/C': 'gonzaga',
  'Gounod/C': 'gounod',
  'Grieg/E': 'grieg',
  'Gruber/FX': 'gruber',
  'Haydn/J': 'haydn',
  'Hensel/F': 'hensel',
  'Holmès/A': 'holmes',
  'Handel/GF': 'handel',
  'Köhler/E': 'kohler',
  'Liguori/A': 'ligorio',
  'Liliʻuokalani/Q': 'liliuokalani',
  'Marcello/B': 'marcello',
  'Massenet/J': 'massenet',
  'Mozart/WA': 'mozart',
  'Nielsen/C': 'nielsen',
  'Purcell/H': 'purcell',
  'Quantz/JJ': 'quantz',
  'Satie/E': 'satie',
  'Schubert/F': 'schubert',
  'Schumann/C': 'clara',
  'Schumann/R': 'schumann',
  'Silcher/F': 'silcher',
  'Silva/P': 'silva',
  'Sullivan/A': 'sullivan',
  'Tegnér/A': 'tegner',
  'Telemann/GP': 'telemann',
  'Valentine/R': 'valentine',
  'Viardot/P': 'viardot',
  'Wagner/R': 'wagner',
  'Weber/CM': 'weber',
  'Bellini/V': 'bellini',
  'Debussy/C': 'debussy',
  'Donizetti/G': 'donizetti',
  'Glinka/M': 'glinka',
  'Gossec/FJ': 'gossec',
  'Joplin/S': 'joplin',
  'Liszt/F': 'liszt',
  'MacDowell/E': 'macdowell',
  'Mascagni/P': 'mascagni',
  'Mendelssohn/F': 'mendelssohn',
  'Rachmaninoff/S': 'rachmaninoff',
  'Rameau/JP': 'rameau',
  'Ravel/M': 'ravel',
  'Rimsky-Korsakov/N': 'rimsky',
  'Saint-Saëns/C': 'saintsaens',
  'Scriabin/A': 'scriabin',
  'Tárrega/F': 'tarrega',
  'Vivaldi/A': 'vivaldi',
  'Work/HC': 'work',
  'Abreu/Z': 'abreu',
  'Arbeau/T': 'arbeau',
  'Charpentier/MA': 'charpentier',
  'Cornelius/P': 'cornelius',
  'Bach/CP': 'cpebach',
  'Lyra/JW': 'lyra',
  'Mason/LW': 'masonlw',
  'Reinecke/C': 'reinecke',
  'Rosas/J': 'rosas',
  'Strauss I/J': 'strauss1',
  'Strauss II/J': 'strauss2',
};
const PICS = import.meta.glob('../assets/people/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;
export const portrait = (key: string): string | undefined => PICS[`../assets/people/${WHO[key]}.webp`];
export const face = (composer: string) => portrait(person(composer));
export const FACES = WHO;
/** Pictures made for a piece, by its id: assets/scenes, one file each (`tools/bt/scene.py`). They go before the portrait. */
const MADE = import.meta.glob('../assets/scenes/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;
export const SCENES = Object.keys(MADE).map((k) => k.split('/').pop()!.replace('.webp', ''));
export const figure = (c: { id: string; composer: string }): string | undefined =>
  MADE[`../assets/scenes/${c.id}.webp`] ?? face(c.composer);
export const PAINTERS =
  'E. G. Haussmann (Bach), J. K. Stieler (Beethoven), É. Carjat (Bizet), J.-S. Duplessis (Gluck), G. Lindstrøm (Nielsen), C. Brasch (Brahms), É. Reutlinger (Tchaikovsky), L.-A. Bisson (Chopin), J.-L. David (attr., Devienne), F. Hanfstaengl (Clara Schumann, Wagner), Bayard & Bertall (Gounod), S. Stief (Gruber), B. Denner (Handel), M. D. Oppenheim (Hensel), V. Roscioni (Marcello), E. Pirou (Massenet), J. N. della Croce (Mozart), J. F. Gerhard (Quantz), H. Manuel (Satie), W. A. Rieder (Schubert), J. Kriehuber (Schumann), C. F. Doerr (Silcher), Ellis & Walery (Sullivan), V. D. Preisler (Telemann), C. Bardua (Weber), Atelier Nadar (Debussy), F. Coghetti (Donizetti), K. Bryullov (attr., Glinka), A. Vestier (Gossec), H. Biow (Liszt), Gavo Studio (Mascagni), E. Magnus (Mendelssohn), Kubey-Rembrandt (Rachmaninoff), J. Aved (attr., Rameau), V. Serov (Rimsky-Korsakov), C. Reutlinger (Saint-Saëns), C.-L. Klary (Scriabin), J. P. Bach (after, C. P. E. Bach), E. Biber (Lyra), E. Linde & Co. (Johann Strauss I), F. Luckhardt (Johann Strauss II); the painters and photographers of Abreu, Arbeau, Bellini, Charpentier (a presumed portrait), Cornelius, Joplin, MacDowell, L. W. Mason, Ravel, Reinecke, Rosas, Tárrega and Vivaldi are not known';
/** Engravings made for the app with an image generator */
export const DRAWN =
  'Abreu, Amuedo, Arbeau, C. P. E. Bach, Boismortier, Charpentier, Cornelius, La Barre, Fauré, Gariboldi, Gaubert, Gonzaga, Haydn, Köhler, Liliʻuokalani, Lyra, L. W. Mason, Purcell, Reinecke, Rosas, Silva, Johann Strauss I and II, Tegnér, Valentine, Work';
/** Those of them with an imagined face, which the credits say */
export const IMAGINED = 'Arbeau, Boismortier, La Barre, Gariboldi, Gaubert, Silva, Valentine';
