import { t } from '../core/i18n';
import { engine } from './engine';
import { pitch } from './pitch';

/** Whether what is heard can be kept here (core/looks.ts) */
export const canRecord = () => !!navigator.mediaDevices?.getUserMedia && 'MediaRecorder' in self;

/** Listens to one note after another, and says how high each moment is (null, if nothing clear sounds) and how loud, in decibels. What comes in goes nowhere else. */
export async function hark(
  tell: (hz: number | null, db: number) => void,
  low = 180,
  /** the microphone itself, for whoever records it */ open?: (s: MediaStream) => void,
): Promise<() => void> {
  if (!navigator.mediaDevices?.getUserMedia)
    throw new Error(t('The microphone only works on https addresses.'));
  const e = engine();
  await e.unlock();
  let stream: MediaStream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
    });
  } catch (x) {
    throw new Error(
      x instanceof DOMException && x.name === 'NotAllowedError'
        ? window.top !== window
          ? t('This test page cannot use the microphone. In the installed app it works.')
          : t('No permission to use the microphone. You can give it in the settings of the browser.')
        : t('No microphone was found.'),
      { cause: x },
    );
  }
  const src = e.ctx.createMediaStreamSource(stream),
    an = e.ctx.createAnalyser(),
    buf = new Float32Array(4096);
  an.fftSize = 4096;
  src.connect(an);
  open?.(stream);
  let raf = 0;
  const loop = () => {
    raf = requestAnimationFrame(loop);
    an.getFloatTimeDomainData(buf);
    let sum = 0;
    for (const x of buf) sum += x * x;
    tell(pitch(buf, an.context.sampleRate, low)?.hz ?? null, 10 * Math.log10(sum / buf.length + 1e-9));
  };
  loop();
  return () => {
    cancelAnimationFrame(raf);
    src.disconnect();
    stream.getTracks().forEach((x) => x.stop());
  };
}
