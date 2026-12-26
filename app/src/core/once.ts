import type { ImportedPiece } from './db';
import type { Profile, Speaker } from './types';

/** Until December 2026 the data was written in Spanish. What people kept from then is read as if it had always been in English. */
const INSTRUMENTS: Record<string, string> = {
  Flauta: 'Flute',
  'Flauta de pico': 'Recorder',
  Violín: 'Violin',
  Clarinete: 'Clarinet',
  Trompeta: 'Trumpet',
  'Saxo alto': 'Alto sax',
  'Saxo tenor': 'Tenor sax',
};
export const profileNow = (p: Profile): Profile => ({
  ...p,
  instrument: INSTRUMENTS[p.instrument] ?? p.instrument,
});
export const speakerNow = (s: Speaker): Speaker =>
  s.name === 'Este dispositivo' ? { ...s, name: 'This device' } : s;
export const pieceNow = (p: ImportedPiece): ImportedPiece =>
  p.info.collection === 'Las mías' ? { ...p, info: { ...p.info, collection: 'My own' } } : p;
