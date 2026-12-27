import { look } from '../core/teachers';

const PICS = import.meta.glob<string>('../assets/instruments/*.webp', { eager: true, import: 'default' });
/** The picture of an instrument: the one that its teacher brings, or the one of the app, if there is any */
export const drawn = (id: string, by = ''): string | undefined =>
  look(by, 'instrument') ?? PICS[`../assets/instruments/${id}.webp`];
