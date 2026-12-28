/* Plays a line as the app does, away from it: node tests/guide.mjs < order > samples (32 bits, mono, 44100). Used by tools/bt/taste.py.
 * The order is one line of JSON {xml, played, map, says, from, to}, and then line.mp3 already opened: its left channel and its right one. */
import { readFileSync, writeSync } from 'node:fs';
import { hall, echo } from '../src/audio/hall.ts';
import { dry, ready } from '../src/audio/line.ts';
import { phrased } from '../src/core/phrasing.ts';

const RATE = 44100,
  WET = 0.22,
  all = readFileSync(0),
  cut = all.indexOf(10),
  { xml, played, map, says, from, to } = JSON.parse(all.subarray(0, cut)),
  sound = new Float32Array(Uint8Array.from(all.subarray(cut + 1)).buffer),
  half = sound.length / 2,
  sec = (x) => {
    let i = 0;
    while (i + 2 < map.q.length && map.q[i + 1] <= x) i++;
    return map.t[i] + ((map.t[i + 1] - map.t[i]) * (x - map.q[i])) / (map.q[i + 1] - map.q[i]);
  },
  notes = phrased(xml, played)
    .map(([q, d, midi, v = 0.8, how = '']) => [sec(q) - from, sec(q + d) - from, midi, v, how, q])
    .filter((n) => n[0] >= 0 && n[0] < to - from),
  x = dry(notes, to - from, RATE, ready(sound.slice(0, half), sound.slice(half), RATE, says));
echo(x, hall(RATE), WET);
for (let b = Buffer.from(x.buffer), at = 0; at < b.length;) at += writeSync(1, b, at);
