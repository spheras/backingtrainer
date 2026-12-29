import drum from '../assets/drum/drum.webp';
import drum1 from '../assets/drum/drum-1.wav?url';
import drum2 from '../assets/drum/drum-2.wav?url';
import tambourine from '../assets/drum/tambourine.webp';
import tambourine1 from '../assets/drum/tambourine-1.wav?url';
import tambourine2 from '../assets/drum/tambourine-2.wav?url';
import { sleepy } from '../audio/breath';
import { out } from '../audio/out';
import { quick, touching, wake } from '../audio/quick';
import { settings } from '../core/state';
/** What a rhythm is struck on. Pictures of the owner of the app, both seen from the same place.
 *  `wide`: how many times its height. `skin`: where its skin is, as parts of the picture: the centre, and the two radii. `hits`: two strokes, which take turns. */
export const DRUMS = {
  drum: {
    src: drum,
    wide: 1538 / 1442,
    skin: [0.4974, 0.389, 0.4499, 0.336],
    hits: [drum1, drum2],
    name: 'A drum',
  },
  tambourine: {
    src: tambourine,
    wide: 1666 / 1362,
    skin: [0.4979, 0.3928, 0.4169, 0.359],
    hits: [tambourine1, tambourine2],
    name: 'A tambourine',
  },
} as const;

/** Their strokes, ready before the first touch: they are from VSCO 2 CE, and begin at their first sample */
const ready = new Map<string, Promise<AudioBuffer | null>>(),
  here = new Map<string, AudioBuffer>();
function load(url: string) {
  if (!ready.has(url))
    ready.set(
      url,
      fetch(url)
        .then((r) => r.arrayBuffer())
        .then((b) => quick().decodeAudioData(b))
        .then((b) => {
          here.set(url, b);
          return b;
        })
        .catch(() => {
          ready.delete(url);
          return null;
        }),
    );
}
/** The sound of a stroke, in the very moment of the touch. Through a wireless speaker it would come late and lead astray: then there is none. */
export function strokes() {
  const leave = touching();
  let k = 0;
  const get = () => (DRUMS[settings.drum] ?? DRUMS.drum).hits;
  get().forEach(load);
  return {
    leave,
    load: () => get().forEach(load),
    hit() {
      const c = quick();
      wake();
      if (!settings.struck || sleepy(c)) return;
      const b = here.get(get()[k++ % 2]);
      if (!b) return;
      const src = c.createBufferSource(),
        g = c.createGain();
      src.buffer = b;
      // Two strokes are never quite alike
      g.gain.value = 0.9 + Math.random() * 0.2;
      src.connect(g).connect(out(c));
      src.onended = () => g.disconnect();
      src.start();
    },
  };
}
