import type { ImportedPiece } from './db';
import { plays } from './instruments';
import type { Profile, Speaker } from './types';

/** Until December 2026 the data was written in Spanish, and there was a choice of instrument. What people kept from then is read as if it
 *  had always been in English, and for the flute. Since then the instrument comes with the teacher, and a profile says whose it is. */
export const profileNow = (p: Profile): Profile => (p.teacher ? p : { ...p, ...plays() });
export const speakerNow = (s: Speaker): Speaker =>
  s.name === 'Este dispositivo' ? { ...s, name: 'This device' } : s;
export const pieceNow = (p: ImportedPiece): ImportedPiece =>
  p.info.collection === 'Las mías' ? { ...p, info: { ...p.info, collection: 'My own' } } : p;
