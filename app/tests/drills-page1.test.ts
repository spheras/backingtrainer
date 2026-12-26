import { it } from 'vitest';
import { drawn } from './drills-page';

it(
  'the engraver draws them without a complaint',
  () => drawn((r) => ['long', 'swell', 'semitones', 'octaves', 'scale'].includes(r.kind)),
  90000,
);
