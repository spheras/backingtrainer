import { it } from 'vitest';
import { drawn } from './drills-page';

it(
  'the engraver draws them without a complaint',
  () => drawn((r) => ['thirds', 'fourths', 'sixths', 'fours'].includes(r.kind)),
  90000,
);
