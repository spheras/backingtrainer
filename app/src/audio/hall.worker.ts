import '../core/older';
import { echo, hall } from './hall';

/** Puts a whole track in the hall, away from the page */
self.onmessage = ({ data: d }: MessageEvent<{ x: Float32Array<ArrayBuffer>; rate: number; wet: number }>) => {
  echo(d.x, hall(d.rate), d.wet, (f) => self.postMessage({ progress: f }));
  self.postMessage({ x: d.x }, { transfer: [d.x.buffer] });
};
