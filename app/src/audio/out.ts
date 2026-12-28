import { watch } from 'vue';
import { settings } from '../core/state';

/** What everything the app plays goes through: its own volume, since a page is not allowed to touch that of the device */
const doors = new Map<BaseAudioContext, GainNode>(),
  level = () => settings.volAll ** 2;
export function out(ctx: AudioContext): AudioNode {
  let g = doors.get(ctx);
  if (!g) {
    g = ctx.createGain();
    g.gain.value = level();
    g.connect(ctx.destination);
    doors.set(ctx, g);
  }
  return g;
}
watch(
  () => settings.volAll,
  () => {
    for (const [ctx, g] of doors)
      if (ctx.state === 'closed') doors.delete(ctx);
      else g.gain.setTargetAtTime(level(), ctx.currentTime, 0.03);
  },
);
