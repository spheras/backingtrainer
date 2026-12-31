import { describe, expect, it } from 'vitest';
import { apart, isLate, worthSaying } from '../src/core/through';
import type { Speaker } from '../src/core/types';

const device = (x: Partial<Speaker> = {}): Speaker => ({
  id: 'device',
  name: 'This device',
  delay: null,
  ...x,
});
describe('which speaker is sounding', () => {
  it('nobody who said that it sounds through the device itself is told that it is late', () => {
    const own = device(),
      far = { id: 'wireless', name: 'Bluetooth speaker', delay: 0.3 };
    expect(worthSaying([own, far], own, 0.4, 0.04)).toBe(false);
    expect(worthSaying([own, far], far, 0.4, 0.3)).toBe(true);
    // Nobody has been asked: only what no device takes
    expect(worthSaying([own], own, 0.12, 0.04)).toBe(false);
    expect(worthSaying([own], own, 0.4, 0.04)).toBe(true);
  });
  it('a long delay put down to the device goes to a speaker of its own, which stays chosen', () => {
    const x = apart([device({ delay: 0.2, byEar: true })], 'device');
    expect(x.speaker).toBe('wireless');
    expect(x.speakers.map((s) => [s.id, s.delay, !!s.byEar])).toEqual([
      ['device', null, false],
      ['wireless', 0.2, true],
    ]);
    expect(isLate(x.speakers[1]) && !isLate(x.speakers[0])).toBe(true);
  });
  it('only once: set again, it is the device that is slow', () => {
    const { speakers } = apart([device({ delay: 0.2 })], 'device');
    speakers[0].delay = 0.18;
    expect(apart(speakers, 'device')).toEqual({ speakers, speaker: 'device' });
  });
  it('leaves alone what is short, what the browser works out, and whoever had another one', () => {
    for (const l of [[device()], [device({ delay: 0.06 })]])
      expect(apart(l, 'device')).toEqual({ speakers: l, speaker: 'device' });
    const l = [device({ delay: 0.3 }), { id: 's1', name: 'Kitchen', delay: 0.25 }];
    expect(apart(l, 's1').speaker).toBe('s1');
  });
});
