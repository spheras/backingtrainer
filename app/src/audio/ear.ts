import tapUrl from './tap.worklet.js?url&no-inline';
import type { Expected, Report } from './judge';
import type { Take } from './ear.worker';
import type { Place, Written } from './follow';
import type { Awaited, Caught } from './catch';
export type { Expected, Heard, Report, Verdict } from './judge';
export type { Awaited, Caught, Place, Take, Written };

const raw = { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
  /** the earpiece of a phone is called “Headset earpiece”, and it is the phone itself */
  FAR = /bluetooth|hands-?free|manos libres|headset(?! earpiece)|airpods|buds/i,
  /** below this nothing comes in, not even the noise of the room */ DEAD = 6e-5,
  /** seconds of nothing at all before asking for the microphone in another way */ PATIENCE = 1.5,
  WAYS = 3;
/** Some phones give a microphone that is open and never says anything. The ways of asking for it, from the best one: as it is and near; as it is, whichever the phone gives; and as the phone likes it. */
async function ask(way: number): Promise<MediaStream> {
  const get = (audio: MediaTrackConstraints | true) => navigator.mediaDevices.getUserMedia({ audio }),
    s = await get(way < 2 ? raw : true);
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

/** `note`: what is heard in each moment, or 0. `shift`: how much later than what was believed the loudspeaker is, once it is known. */
type Listener = (l: Caught[], note: number, shift: number) => void;
/** Opens the microphone for as long as somebody is at the stand, and asks for a verdict when they stop */
export class Ear {
  private stream: MediaStream | null = null;
  private src: MediaStreamAudioSourceNode | null = null;
  private node: AudioWorkletNode | null = null;
  private w: Worker | null = null;
  private n = 0;
  private out: AudioNode | null = null;
  private tell: ((p: Place) => void) | null = null;
  private caught: Listener | null = null;
  private wait = new Map<
    number,
    { ok: (r: any) => void; no: (e: Error) => void; step?: (p: number) => void }
  >();
  name = '';
  /** what was heard before this moment of the audio clock is not there: the microphone was not open yet, or it was forgotten */ since = 0;
  /** how much comes in now, from 0 to 1 */ level = 0;
  /** it is open, and nothing at all comes in, however it is asked for */ silent = false;
  private way = 0;
  private renewing = false;
  /** something has come in since it was opened */ private alive = false;
  /** the first moment of the nothing that there is now */ private hush = 0;
  get on() {
    return this.renewing || this.stream?.getAudioTracks()[0]?.readyState === 'live';
  }
  /** It was asked for as the phone likes it, which some take for a call: the music goes down, and the keys of the volume do nothing to it */
  get call() {
    return this.way === WAYS - 1 && !!this.stream;
  }
  static get possible() {
    return !!navigator.mediaDevices?.getUserMedia && !!window.AudioWorkletNode;
  }

  /** Throws an error with a text for the user */
  async open(ctx: AudioContext, out: AudioNode) {
    if (this.on) return;
    this.close();
    if (!Ear.possible) throw new Error('To listen to you, the app has to be opened on an https address.');
    try {
      const s = await ask(0);
      this.stream = s;
      this.name = s.getAudioTracks()[0]?.label ?? '';
      await ctx.audioWorklet.addModule(tapUrl);
      if (this.stream !== s) return;
      this.w = new Worker(new URL('./ear.worker.ts', import.meta.url), { type: 'module' });
      this.w.onmessage = ({ data: d }) => {
        if (d.level !== undefined) return this.weigh(d.level);
        if (d.place) return this.tell?.(d.place);
        if (d.caught) return this.caught?.(d.caught, d.note, d.shift);
        const p = this.wait.get(d.id);
        if (d.progress !== undefined) return p?.step?.(d.progress);
        this.wait.delete(d.id);
        if (d.report ?? d.take) p?.ok(d.report ?? d.take);
        else p?.no(new Error(d.error));
      };
      this.w.onerror = (e) => {
        for (const p of this.wait.values()) p.no(new Error(e.message));
        this.wait.clear();
      };
      this.src = ctx.createMediaStreamSource(s);
      this.node = new AudioWorkletNode(ctx, 'tap', {
        numberOfInputs: 2,
        numberOfOutputs: 1,
        outputChannelCount: [1],
      });
      this.out = out;
      const ch = new MessageChannel();
      this.node.port.postMessage({ to: ch.port1 }, [ch.port1]);
      this.w.postMessage({ port: ch.port2, rate: ctx.sampleRate }, [ch.port2]);
      this.src.connect(this.node, 0, 0);
      out.connect(this.node, 0, 1);
      this.since = this.hush = ctx.currentTime;
      this.node.connect(ctx.destination); // it gives silence; connected so that every browser runs it
    } catch (x) {
      this.close();
      const n = x instanceof DOMException ? x.name : '';
      throw new Error(
        n === 'NotAllowedError'
          ? window.top !== window
            ? 'This test page cannot use the microphone. In the app it works.'
            : 'No permission to use the microphone. You can give it in the settings of the browser.'
          : n === 'NotFoundError'
            ? 'No microphone was found.'
            : n
              ? 'The microphone could not be opened. Another app may be using it.'
              : (x as Error).message,
      );
    }
  }
  private weigh(level: number) {
    this.level = level;
    const now = this.src?.context.currentTime ?? 0,
      track = this.stream?.getAudioTracks()[0];
    if (level > DEAD) {
      this.alive = true;
      this.silent = false;
      this.hush = now;
    } else if (!this.tell || this.renewing || this.silent || now - this.hush < PATIENCE)
      return; // never while there is music: it stops for a moment, and as a call it is turned down
    // One that has worked may be cleaning the noise of a quiet room: it is only believed to be lost if the browser says so
    else if (!this.alive || track?.muted || track?.readyState !== 'live') void this.renew();
  }
  /** Asks for the microphone in the next way. Who listens goes on as they were: only where the sound comes from changes. */
  private async renew() {
    const { node, src } = this;
    if (!node || !src) return;
    this.way = this.alive ? 0 : this.way + 1;
    this.alive = false;
    this.renewing = true;
    // First it is let go: some phones give silence to the second one who asks
    this.stream?.getTracks().forEach((t) => t.stop());
    for (; this.way < WAYS; this.way++) {
      let s: MediaStream;
      try {
        s = await ask(this.way);
      } catch {
        continue;
      }
      if (this.node !== node) return s.getTracks().forEach((t) => t.stop()); // they left meanwhile
      this.src = (src.context as AudioContext).createMediaStreamSource(s);
      src.disconnect();
      this.src.connect(node, 0, 0);
      this.stream = s;
      this.name = s.getAudioTracks()[0]?.label ?? '';
      break;
    }
    if (this.node !== node) return;
    this.renewing = false;
    this.silent = this.way >= WAYS;
    this.since = this.hush = src.context.currentTime;
  }
  /** Forget what was heard until now */
  clear() {
    this.since = this.src?.context.currentTime ?? 0;
    this.w?.postMessage({ clear: true });
  }
  /** Notes in seconds of the audio clock. `from`: what was heard before does not count. */
  judge(notes: Expected[], from: number, step?: (p: number) => void): Promise<Report> {
    return this.ask({ notes, from }, step);
  }
  /** What the microphone heard between two moments of the audio clock */
  take(from: number, to: number, both = false): Promise<Take> {
    return this.ask({ take: [from, to], both });
  }
  /** Whether what the app plays is kept whole as well */
  lab(on: boolean) {
    this.w?.postMessage({ lab: on });
  }
  /** What the browser says that it takes */
  get latency(): number {
    return (this.track as { latency?: number }).latency || 0.03;
  }
  /** Seconds between what the app has just played and its coming in by the microphone. `clear`: it is heard well enough to believe it */
  loop(): Promise<{ delay: number; clear: boolean }> {
    return this.ask({ loop: true });
  }
  /** The microphone as it is, whatever it was asked for */
  get track() {
    return this.stream?.getAudioTracks()[0]?.getSettings() ?? {};
  }
  /** Says which note is being played, as it is heard, beginning with the note `from`. The moments are those of the audio clock. */
  follow(notes: Written[], from: number, tell: (p: Place) => void) {
    this.tell = tell;
    this.hush = this.src?.context.currentTime ?? 0;
    this.node?.port.postMessage({ size: 1024 });
    this.w?.postMessage({ follow: notes, from });
  }
  /** The player goes to another note, and says so */
  go(to: number) {
    this.w?.postMessage({ go: to });
  }
  /** Says which of these notes sound, with the band sounding too, as soon as each one is known. `seeks`: the delay is not known for certain, and may be found out */
  expect(notes: Awaited[], tuning: number, seeks: boolean, tell: Listener) {
    this.caught = tell;
    this.node?.port.postMessage({ size: 1024 });
    this.w?.postMessage({ await: notes, tuning, seeks });
  }
  leave() {
    this.tell = this.caught = null;
    this.node?.port.postMessage({ size: 4096 });
    this.w?.postMessage({ follow: null });
    this.w?.postMessage({ await: null });
  }
  private ask<T>(m: object, step?: (p: number) => void): Promise<T> {
    const w = this.w;
    if (!w) return Promise.reject(new Error('The microphone is closed'));
    return new Promise((ok, no) => {
      const id = ++this.n;
      this.wait.set(id, { ok, no, step });
      w.postMessage({ id, ...m });
    });
  }
  close() {
    this.renewing = this.alive = this.silent = false;
    this.way = this.level = 0;
    this.stream?.getTracks().forEach((t) => t.stop());
    this.stream = null;
    this.src?.disconnect();
    this.src = null;
    if (this.node) {
      try {
        this.out?.disconnect(this.node);
      } catch {
        /* it was not connected yet */
      }
      this.node.port.postMessage({ end: true });
      this.node.disconnect();
    }
    this.node = null;
    this.w?.terminate();
    this.w = null;
    for (const p of this.wait.values()) p.no(new Error('cerrado'));
    this.wait.clear();
  }
}
