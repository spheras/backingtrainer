/**
 * How long a loudspeaker takes. With the microphone it is only known what both take together, the speaker and the microphone, and what a browser says of
 * each of them may be wrong by some tenths of a second. So it is the ear of somebody that says it the first time (`ui/SpeakerSheet.vue`), and what is
 * left is what the microphone takes, which is always the same; from then on, it can be told when the speaker has changed. Pure.
 */
export interface Loop {
  /** seconds from leaving the app until being recorded */ loop: number;
  /** what the speaker was counted to take */ lag: number;
  /** the speaker was set by ear */ byEar: boolean;
  /** what the microphone takes, if it was found out */ mic: number | null;
  /** what the browser says that it takes */ said: number;
}
export type Finding =
  | { is: 'fine' }
  /** the microphone takes this */
  | { is: 'learnt'; mic: number }
  /** the speaker takes this, for certain */
  | { is: 'late'; real: number }
  /** something is not right, and it is not known how much */
  | { is: 'doubt' };
const /** A microphone does not take longer */ MOST = 0.6;
export function weigh({ loop, lag, byEar, mic, said }: Loop): Finding {
  const left = loop - lag;
  if (mic === null) {
    if (byEar && left >= 0 && left <= MOST) return { is: 'learnt', mic: left };
    return Math.abs(left - said) > 0.15 ? { is: 'doubt' } : { is: 'fine' };
  }
  const real = Math.max(0, Math.round((loop - mic) * 100) / 100);
  return Math.abs(real - lag) >= 0.07 ? { is: 'late', real } : { is: 'fine' };
}
