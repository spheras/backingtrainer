import drum from '../assets/drum/drum.webp';
import tambourine from '../assets/drum/tambourine.webp';
/** What a rhythm is struck on. Pictures of the owner of the app, both seen from the same place.
 *  `wide`: how many times its height. `skin`: where its skin is, as parts of the picture: the centre, and the two radii. */
export const DRUMS = {
  drum: { src: drum, wide: 1538 / 1442, skin: [0.4974, 0.389, 0.4499, 0.336], name: 'A drum' },
  tambourine: {
    src: tambourine,
    wide: 1666 / 1362,
    skin: [0.4979, 0.3928, 0.4169, 0.359],
    name: 'A tambourine',
  },
} as const;
