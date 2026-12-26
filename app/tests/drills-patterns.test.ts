import { it } from 'vitest';
import { review } from './drills';

it(
  'every one of them could be signed by a teacher',
  () => review(['thirds', 'fourths', 'sixths', 'fours']),
  60000,
);
