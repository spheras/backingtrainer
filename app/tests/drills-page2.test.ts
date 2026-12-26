import { it } from 'vitest';
import { drawn } from './drills-page';

it(
  'the engraver draws them without a complaint',
  () => drawn((r) => ['arpeggio', 'broken', 'threes', 'fives'].includes(r.kind)),
  90000,
);
