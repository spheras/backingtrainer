import '../core/older';
import { echo, hall } from './hall';
import { dry, ready, type Line, type Phrased } from './line';

export interface Order {
  notes: Phrased[];
  seconds: number;
  rate: number;
  left: Float32Array;
  right: Float32Array;
  says: Line;
  wet: number;
}
/** Share of the work that goes in the notes; the rest is the hall */
const NOTES = 0.6;
/** Plays a whole line, away from the page */
self.onmessage = ({ data: d }: MessageEvent<Order>) => {
  const tell = (progress: number) => self.postMessage({ progress }),
    x = dry(d.notes, d.seconds, d.rate, ready(d.left, d.right, d.rate, d.says), (f) => tell(NOTES * f));
  echo(x, hall(d.rate), d.wet, (f) => tell(NOTES + (1 - NOTES) * f));
  self.postMessage({ x }, { transfer: [x.buffer] });
};
