import { it } from 'vitest';
import { drawn } from './drills-page';

it('the engraver draws them without a complaint', () => drawn((r) => r.kind === 'turns'), 90000);
