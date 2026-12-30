import { quick } from './quick';
const raw = { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
  /** the earpiece of a phone is called “Headset earpiece”, and it is the phone itself */
  FAR = /bluetooth|hands-?free|manos libres|headset(?! earpiece)|airpods|buds/i;
/** below this nothing comes in, not even the noise of the room */
export const DEAD = 6e-5;
/** seconds of nothing at all before asking for the microphone in another way */
export const PATIENCE = 1.5;
/** Without the echo it is no call. Cleaning the noise goes late: it takes a held note for noise, and cuts it. */
const strong = { ...raw, autoGainControl: true },
  clean = { ...strong, noiseSuppression: true },
  /** The ways of asking for it, from the best one. `near`: the microphone of the device by its name, and not the one that the phone chooses */ ASKED: {
    as: MediaTrackConstraints | true;
    near?: boolean;
  }[] = [
    { as: raw },
    { as: raw },
    { as: { ...raw, channelCount: 1 }, near: true },
    { as: strong },
    { as: clean },
    // As in a call: first without what cuts the held notes
    { as: { ...raw, echoCancellation: true } },
    { as: true },
  ];
export const WAYS = ASKED.length;
/** From this one on some phones take it for a call: the music goes down, the keys of the volume do nothing to it, and what the speaker plays is taken away from what is heard, with pieces of who plays */
export const CALL = 5;
/** What has happened with the microphone since the app was opened, for whoever has to mend it */
export const diary: string[] = [];
export function jot(what: string) {
  diary.push(`${new Date().toTimeString().slice(0, 8)} ${what}`);
  if (diary.length > 14) diary.shift();
}
const KEY = 'mic-way',
  /** the ones that gave nothing while there was music */ bad = new Set<number>();
let good = 0;
try {
  good = Math.min(CALL - 1, Math.max(0, Number(localStorage.getItem(KEY)) || 0));
} catch {
  /* it is looked for each time */
}
/** This one hears: the next time it is the first. The one of the calls is not kept for another day. */
export function hears(way: number) {
  if (good === way) return;
  good = way;
  try {
    if (way < CALL) localStorage.setItem(KEY, String(way));
  } catch {
    /* for today */
  }
}
export function spoil(way: number) {
  bad.add(way);
  if (bad.size >= WAYS) bad.clear();
}
export const spoilt = (way: number) => bad.has(way);
/** In which order they are tried */
export function ways(): number[] {
  const l = ASKED.map((_, w) => w).filter((w) => w !== good);
  l.unshift(good);
  return [...l.filter((w) => !bad.has(w)), ...l.filter((w) => bad.has(w))];
}
/** Some phones give a microphone that is open and never says anything, and it has to be asked for in another way */
export async function ask(way: number): Promise<MediaStream> {
  const get = (audio: MediaTrackConstraints | true) => navigator.mediaDevices.getUserMedia({ audio }),
    { as, near } = ASKED[way],
    s = await get(as);
  // The microphone of a Bluetooth headset or speaker turns the music into a phone call: the one in the device is better
  if (!near && (way || !FAR.test(s.getAudioTracks()[0]?.label ?? ''))) return s;
  const l = (await navigator.mediaDevices.enumerateDevices()).filter(
      (d) =>
        d.kind === 'audioinput' &&
        d.deviceId &&
        !['default', 'communications'].includes(d.deviceId) &&
        d.label &&
        !FAR.test(d.label),
    ),
    own = l.find((d) => /speaker|altavoz/i.test(d.label)) ?? l[0];
  if (!own) return s;
  s.getTracks().forEach((t) => t.stop());
  return get({ ...(as as MediaTrackConstraints), deviceId: { exact: own.deviceId } });
}

/** What is wrong with the microphone: `site`, refused to this page; `phone`, refused to the whole browser; `waits`, nobody has answered the question; `mute`, open, and nothing comes in; `call`, it only hears as in a call; `asleep`, the sound of the app itself does not start */
export type Fault =
  'none' | 'call' | 'faint' | 'unable' | 'site' | 'phone' | 'waits' | 'absent' | 'taken' | 'mute' | 'asleep';
export interface Found {
  fault: Fault;
  /** what was seen, for whoever has to mend it */ lines: string[];
}
/** How many times the sound could not be made in time, where the browser says it */
export const stumbles = (ctx: AudioContext) =>
  (ctx as { playbackStats?: { toJSON?: () => object } }).playbackStats?.toJSON?.();
/** What the phone has given, whatever it was asked for */
const heardAs = (t: MediaStreamTrack) => {
  const s = t.getSettings();
  return `${s.sampleRate ?? '?'} Hz, echo ${s.echoCancellation}, noise ${s.noiseSuppression}, gain ${s.autoGainControl}`;
};
/** Bits of nothing at all in the middle of the sound: what was lost on the way */
class Holes {
  private n = 0;
  private of = 0;
  private top = 0;
  look(x: Float32Array, rate: number) {
    let run = 0;
    const least = 0.004 * rate;
    for (const v of x) {
      if (!this.top && !v) continue; // it has not begun yet
      this.of++;
      this.top = Math.max(this.top, Math.abs(v));
      if (Math.abs(v) < 1e-5) run++;
      else {
        if (run > least) this.n += run;
        run = 0;
      }
    }
    if (run > least) this.n += run;
  }
  toString() {
    return `${this.of ? Math.round((100 * this.n) / this.of) : '?'}% (${Math.round(20 * Math.log10(this.top + 1e-9))} dB)`;
  }
}
/** Records it as the browser does. -> to stop, and know how it went */
function recorder(s: MediaStream): (ctx: AudioContext) => Promise<string> {
  const none = () => Promise.resolve('-');
  if (!('MediaRecorder' in self)) return none;
  try {
    const m = new MediaRecorder(s),
      parts: Blob[] = [],
      over = new Promise((ok) => (m.onstop = ok));
    m.ondataavailable = (e) => parts.push(e.data);
    m.start();
    return async (ctx) => {
      try {
        if (m.state !== 'inactive') m.stop();
        await Promise.race([over, wait(1000)]);
        const b = await ctx.decodeAudioData(await new Blob(parts).arrayBuffer()),
          h = new Holes();
        h.look(b.getChannelData(0), b.sampleRate);
        return String(h);
      } catch {
        return '-';
      }
    };
  } catch {
    return none;
  }
}
const wait = (ms: number) => new Promise<'late'>((ok) => setTimeout(ok, ms, 'late'));
/** Tries every way of having the microphone, and says why it is not heard */
export async function examine(ctx: AudioContext, tell: (level: number) => void): Promise<Found> {
  const lines: string[] = [],
    say = (k: string, v: unknown) => lines.push(`${k}: ${String(v)}`),
    allowed = async () => {
      try {
        return (await navigator.permissions.query({ name: 'microphone' as PermissionName })).state;
      } catch {
        return 'unknown';
      }
    };
  say('app', matchMedia('(display-mode: browser)').matches ? 'browser' : 'installed');
  say('system', navigator.userAgent.replace(/^Mozilla\/5\.0 /, ''));
  if (!navigator.mediaDevices?.getUserMedia) return { fault: 'unable', lines };
  say('permission', await allowed());
  await Promise.race([ctx.resume().catch(() => {}), wait(1000)]);
  say('sound', `${ctx.state} ${ctx.sampleRate}`);
  let fault: Fault = 'mute',
    best = 0,
    first = -1;
  for (let way = 0; way < WAYS; way++) {
    const asked = ask(way);
    let s: MediaStream | 'late';
    try {
      s = await Promise.race([asked, wait(20000)]);
    } catch (x) {
      const { name, message } = x as DOMException;
      say(`way ${way + 1}`, `${name}, ${message}`);
      if (name === 'NotAllowedError') {
        const now = await allowed();
        say('permission', now);
        // The page has it and all the same it is refused: it is the phone that says no
        return { fault: now === 'granted' || /system/i.test(message) ? 'phone' : 'site', lines };
      }
      fault = name === 'NotFoundError' ? 'absent' : 'taken';
      continue;
    }
    if (s === 'late') {
      void asked.then((l) => l.getTracks().forEach((t) => t.stop())).catch(() => {});
      say(`way ${way + 1}`, 'no answer');
      return { fault: 'waits', lines };
    }
    // The same sound by three roads: the way out of the pieces, with its large cushion; one with a small one; and the recorder of the browser
    const track = s.getAudioTracks()[0],
      src = ctx.createMediaStreamSource(s),
      an = ctx.createAnalyser(),
      buf = new Float32Array(4096),
      near = quick(),
      src2 = near.createMediaStreamSource(s),
      an2 = near.createAnalyser(),
      tape = recorder(s),
      all = new Holes(),
      all2 = new Holes();
    void near.resume().catch(() => {});
    an.fftSize = an2.fftSize = 4096;
    src.connect(an);
    src2.connect(an2);
    let top = 0;
    for (const end = performance.now() + (way ? 2000 : 4000); performance.now() < end; await wait(50)) {
      an.getFloatTimeDomainData(buf);
      all.look(buf, ctx.sampleRate);
      const l = Math.sqrt(buf.reduce((a, x) => a + x * x, 0) / buf.length);
      top = Math.max(top, l);
      tell(l);
      an2.getFloatTimeDomainData(buf);
      all2.look(buf, near.sampleRate);
    }
    say(
      `way ${way + 1}`,
      `${track.label || '?'}, ${track.muted ? 'muted' : 'open'}, ${track.readyState}, ${Math.round(20 * Math.log10(top + 1e-9))} dB, ${heardAs(track)}, holes ${all} / ${all2} / ${await tape(ctx)}`,
    );
    src2.disconnect();
    src.disconnect();
    s.getTracks().forEach((t) => t.stop());
    if (first < 0) fault = 'mute';
    best = Math.max(best, top);
    // All of them are tried: which ones hear is what has to be known of a phone. The first one is used.
    if (top > DEAD && first < 0) {
      first = way;
      hears(way);
    }
  }
  tell(0);
  void quick().suspend();
  const out = stumbles(ctx);
  if (out) say('output', JSON.stringify(out));
  say('delay', `${ctx.baseLatency} ${ctx.outputLatency}`);
  lines.push(...diary);
  if (best > DEAD) return { fault: first >= CALL ? 'call' : best > 0.002 ? 'none' : 'faint', lines };
  try {
    for (const d of await navigator.mediaDevices.enumerateDevices())
      if (d.kind === 'audioinput') say('microphone', d.label || '?');
  } catch {
    /* it is only to know more */
  }
  return { fault: fault === 'mute' && ctx.state !== 'running' ? 'asleep' : fault, lines };
}
