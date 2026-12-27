import type { Instrument, Part, Position } from './teachers';
/** Two octaves of a piano, from C to C, to be touched on the screen: where the academy itself shows what a note is */
const LOW = 60,
  HIGH = 84,
  W = 44,
  TALL = 170,
  TOP = 34,
  SHARP = [1, 3, 6, 8, 10],
  id = (n: number) => `k${n}`;
const parts: Part[] = [],
  black: Part[] = [],
  positions: Position[] = [];
let x = 0;
for (let n = LOW; n <= HIGH; n++) {
  positions.push({ notes: [n], press: [id(n)] });
  if (SHARP.includes(n % 12)) black.push({ id: id(n), at: [x - 14, TOP, 28, 104], look: 'black' });
  else {
    parts.push({ id: id(n), at: [x, TOP, W, TALL], look: 'white', round: 0.2 });
    x += W;
  }
}
export const KEYBOARD: Instrument = {
  id: 'keyboard',
  name: 'Keyboard',
  title: 'Keyboard',
  low: LOW,
  high: HIGH,
  board: {
    size: [x, TOP + TALL + 6],
    parts: [{ id: 'box', at: [0, 0, x, TOP + TALL + 6], look: 'body' }, ...parts, ...black],
  },
  positions,
};
