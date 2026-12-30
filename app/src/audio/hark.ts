import { t } from '../core/i18n';
import { engine } from './engine';
import { ask, DEAD, hears, PATIENCE, ways } from './mic';
import { pitch } from './pitch';

/** Whether what is heard can be kept here (core/looks.ts) */
export const canRecord = () => !!navigator.mediaDevices?.getUserMedia && 'MediaRecorder' in self;

/** Listens to one note after another, and says how high each moment is (null, if nothing clear sounds) and how loud, in decibels. What comes in goes nowhere else. */
export async function hark(
  tell: (hz: number | null, db: number) => void,
  low = 180,
  /** the microphone itself, for whoever records it */ open?: (s: MediaStream) => void,
  /** nothing at all comes in, however it is asked for */ deaf?: () => void,
): Promise<() => void> {
  if (!navigator.mediaDevices?.getUserMedia)
    throw new Error(t('The microphone only works on https addresses.'));
  const e = engine();
  // A way out for the sound that does not start is no reason for not asking
  await Promise.race([e.unlock().catch(() => {}), new Promise((ok) => setTimeout(ok, 1000))]);
  const left = ways();
  let way = left.shift()!,
    stream: MediaStream;
  try {
    stream = await ask(way);
  } catch (x) {
    throw new Error(
      x instanceof DOMException && x.name === 'NotAllowedError'
        ? window.top !== window
          ? t('This test page cannot use the microphone. In the installed app it works.')
          : t('No permission to use the microphone. You can give it in the settings of the browser.')
        : x instanceof DOMException && x.name !== 'NotFoundError'
          ? t('The microphone could not be opened. Another app may be using it.')
          : t('No microphone was found.'),
      { cause: x },
    );
  }
  const an = e.ctx.createAnalyser(),
    buf = new Float32Array(4096);
  let src = e.ctx.createMediaStreamSource(stream);
  an.fftSize = 4096;
  src.connect(an);
  open?.(stream);
  let raf = 0,
    hush = performance.now(),
    alive = false,
    shut = false;
  /** Some phones open it and give silence: it is let go, and asked for in the next way. Not while it is being recorded. */
  async function renew() {
    alive = true; // not twice at once
    stream.getTracks().forEach((x) => x.stop());
    while (left.length) {
      way = left.shift()!;
      try {
        const s = await ask(way);
        if (shut) return s.getTracks().forEach((x) => x.stop());
        src.disconnect();
        stream = s;
        src = e.ctx.createMediaStreamSource(s);
        src.connect(an);
        hush = performance.now();
        alive = false;
        return;
      } catch {
        /* the next one */
      }
    }
    if (!shut) deaf?.();
  }
  const loop = () => {
    raf = requestAnimationFrame(loop);
    an.getFloatTimeDomainData(buf);
    let sum = 0;
    for (const x of buf) sum += x * x;
    if (Math.sqrt(sum / buf.length) > DEAD) {
      if (!alive) hears(way);
      alive = true;
    } else if (!alive && !open && performance.now() - hush > PATIENCE * 1000) void renew();
    tell(pitch(buf, an.context.sampleRate, low)?.hz ?? null, 10 * Math.log10(sum / buf.length + 1e-9));
  };
  loop();
  return () => {
    shut = true;
    cancelAnimationFrame(raf);
    src.disconnect();
    stream.getTracks().forEach((x) => x.stop());
  };
}
