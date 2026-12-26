import { it } from 'vitest';
import { review } from './drills';

it(
  'every one of them could be signed by a teacher',
  () => review(['long', 'swell', 'semitones', 'octaves', 'arpeggio', 'broken', 'threes', 'fives', 'turns']),
  60000,
);
