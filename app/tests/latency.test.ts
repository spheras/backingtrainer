import { describe, expect, it } from 'vitest';
import { weigh } from '../src/core/latency';

const usual = { loop: 0.776, lag: 0.38, byEar: false, mic: null, said: 0.04 };
describe('how long a speaker takes', () => {
  it('does not put down to the speaker what may be of the microphone', () => {
    // The first real recording: 776 ms between both, and the browser said 380 and 40
    expect(weigh(usual)).toEqual({ is: 'doubt' });
    expect(weigh({ ...usual, loop: 0.45 })).toEqual({ is: 'fine' });
  });
  it('learns what the microphone takes from whoever sets the speaker by ear, and then knows the speaker', () => {
    const x = weigh({ ...usual, lag: 0.56, byEar: true });
    expect(x.is).toBe('learnt');
    const mic = x.is === 'learnt' ? x.mic : 0;
    expect(mic).toBeCloseTo(0.216);
    // Another day the same speaker takes a little more; and a wired one, nothing
    expect(weigh({ ...usual, lag: 0.56, byEar: true, mic, loop: 0.9 })).toEqual({ is: 'late', real: 0.68 });
    expect(weigh({ ...usual, lag: 0.56, byEar: true, mic, loop: 0.8 })).toEqual({ is: 'fine' });
    expect(weigh({ ...usual, lag: 0.56, byEar: true, mic, loop: 0.2 })).toEqual({ is: 'late', real: 0 });
  });
  it('does not learn what cannot be', () => {
    expect(weigh({ ...usual, lag: 0.9, byEar: true }).is).toBe('doubt');
    expect(weigh({ ...usual, lag: 0.05, byEar: true }).is).toBe('doubt');
  });
});
