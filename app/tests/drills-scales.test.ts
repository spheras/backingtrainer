import { it } from 'vitest';
import { review } from './drills';

it('every one of them could be signed by a teacher', () => review(['scale']), 60000);
