const raw = { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
  /** the earpiece of a phone is called “Headset earpiece”, and it is the phone itself */
  FAR = /bluetooth|hands-?free|manos libres|headset(?! earpiece)|airpods|buds/i;
/** below this nothing comes in, not even the noise of the room */
export const DEAD = 6e-5;
/** seconds of nothing at all before asking for the microphone in another way */
export const PATIENCE = 1.5;
export const WAYS = 4;
/** As the phone likes it, which some take for a call: the music goes down, and the keys of the volume do nothing to it. Always the last one. */
export const CALL = WAYS - 1;
/** Without the echo it is no call, and the phone gives another of its microphones */
const clean = { echoCancellation: false, noiseSuppression: true, autoGainControl: true };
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
    if (way !== CALL) localStorage.setItem(KEY, String(way));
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
  const l = [0, 1, 2].filter((w) => w !== good);
  if (good !== CALL) l.unshift(good);
  l.push(CALL);
  if (good === CALL) l.unshift(l.pop()!);
  return [...l.filter((w) => !bad.has(w)), ...l.filter((w) => bad.has(w))];
}
/** Some phones give a microphone that is open and never says anything. The ways of asking for it, from the best one: as it is and near; as it is, whichever the phone gives; with its noise cleaned; and as in a call. */
export async function ask(way: number): Promise<MediaStream> {
  const get = (audio: MediaTrackConstraints | true) => navigator.mediaDevices.getUserMedia({ audio }),
    s = await get(way < 2 ? raw : way === CALL ? true : clean);
  // The microphone of a Bluetooth headset or speaker turns the music into a phone call: the one in the device is better
  if (way || !FAR.test(s.getAudioTracks()[0]?.label ?? '')) return s;
  const near = (await navigator.mediaDevices.enumerateDevices()).find(
    (d) =>
      d.kind === 'audioinput' &&
      d.deviceId &&
      !['default', 'communications'].includes(d.deviceId) &&
      d.label &&
      !FAR.test(d.label),
  );
  if (!near) return s;
  s.getTracks().forEach((t) => t.stop());
  return get({ ...raw, deviceId: { exact: near.deviceId } });
}

/** What is wrong with the microphone: `site`, refused to this page; `phone`, refused to the whole browser; `waits`, nobody has answered the question; `mute`, open, and nothing comes in; `asleep`, the sound of the app itself does not start */
export type Fault =
  'none' | 'faint' | 'unable' | 'site' | 'phone' | 'waits' | 'absent' | 'taken' | 'mute' | 'asleep';
export interface Found {
  fault: Fault;
  /** what was seen, for whoever has to mend it */ lines: string[];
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
    best = 0;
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
    const track = s.getAudioTracks()[0],
      src = ctx.createMediaStreamSource(s),
      an = ctx.createAnalyser(),
      buf = new Float32Array(2048);
    src.connect(an);
    let top = 0;
    for (const end = performance.now() + 2500; performance.now() < end; await wait(50)) {
      an.getFloatTimeDomainData(buf);
      const l = Math.sqrt(buf.reduce((a, x) => a + x * x, 0) / buf.length);
      top = Math.max(top, l);
      tell(l);
      if (top > 0.01) break;
    }
    say(
      `way ${way + 1}`,
      `${track.label || '?'}, ${track.muted ? 'muted' : 'open'}, ${track.readyState}, ${Math.round(20 * Math.log10(top + 1e-9))} dB`,
    );
    src.disconnect();
    s.getTracks().forEach((t) => t.stop());
    fault = 'mute';
    best = Math.max(best, top);
    if (top > DEAD) {
      hears(way);
      break;
    }
  }
  tell(0);
  const stats = (ctx as { playbackStats?: { toJSON?: () => object } }).playbackStats;
  if (stats?.toJSON) say('output', JSON.stringify(stats.toJSON()));
  say('delay', `${ctx.baseLatency} ${ctx.outputLatency}`);
  lines.push(...diary);
  if (best > DEAD) return { fault: best > 0.002 ? 'none' : 'faint', lines };
  try {
    for (const d of await navigator.mediaDevices.enumerateDevices())
      if (d.kind === 'audioinput') say('microphone', d.label || '?');
  } catch {
    /* it is only to know more */
  }
  return { fault: fault === 'mute' && ctx.state !== 'running' ? 'asleep' : fault, lines };
}
