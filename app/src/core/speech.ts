import { ref } from 'vue';
import { lang } from './i18n';

/** The teacher speaking: how the mouth moves and, if it is wanted, aloud with the voice of the device. Only one of them speaks at a time, so all of this is one. */
export type Mouth = 'rest' | 'e' | 'a' | 'o';
export const mouth = ref<Mouth>('rest'),
  talking = ref(false);

const VOWELS: Record<string, Mouth> = { a: 'a', e: 'e', i: 'e', y: 'e', o: 'o', u: 'o' };
/** Milliseconds of a vowel, of what goes between them, and of a comma or a full stop */
const T = { vowel: 115, between: 55, closed: 75, comma: 220, stop: 420 };
/** The shapes of the mouth for a text, one after another, and the letter where each one begins */
export function shapes(text: string): { shape: Mouth; ms: number; at: number }[] {
  const out: { shape: Mouth; ms: number; at: number }[] = [];
  const add = (shape: Mouth, ms: number, at: number) => {
    const last = out.at(-1);
    if (last?.shape === shape) last.ms += ms * 0.6;
    else out.push({ shape, ms, at });
  };
  [...text].forEach((x, i) => {
    const c = x.normalize('NFD')[0].toLowerCase();
    if (VOWELS[c]) add(VOWELS[c], T.vowel, i);
    else if (/[bmp]/.test(c)) add('rest', T.closed, i);
    else if (/[.!?:…]/.test(c)) add('rest', T.stop, i);
    else if (/[,;–]/.test(c)) add('rest', T.comma, i);
    else if (/[a-z\d]/.test(c)) add('e', T.between, i);
  });
  return out;
}

let timer = 0;
function move(text: string, from = 0, long = Infinity) {
  clearTimeout(timer);
  const l = shapes(text).filter((s) => s.at >= from);
  let i = 0,
    spent = 0;
  const next = () => {
    const s = l[i++];
    if (!s || spent > long) {
      mouth.value = 'rest';
      talking.value = false;
      return;
    }
    talking.value = true;
    mouth.value = s.shape;
    spent += s.ms;
    timer = window.setTimeout(next, s.ms);
  };
  next();
}

const synth = typeof speechSynthesis === 'undefined' ? null : speechSynthesis,
  known = ref(0);
synth?.addEventListener?.('voiceschanged', () => known.value++);
/** How somebody sounds. The head of the academy is a man, and each teacher says it of themselves (core/teachers.ts). */
export interface Speaker {
  who?: 'woman' | 'man';
  /** 1 is as the voice comes */ pitch?: number;
  rate?: number;
}
/** Names of women's and men's voices in the usual systems. Otherwise, whatever there is. */
const HERS =
    /female|mujer|google|helena|laura|elvira|sabina|dalia|paulina|m[oó]nica|marisol|zira|jenny|aria|sonia|libby|samantha|karen|moira|hazel|susan/i,
  HIS =
    /\bmale|hombre|pablo|jorge|juan|diego|[aá]lvaro|enrique|david|mark|guy|ryan|george|james|daniel|aaron|arthur/i;
export function choose<V extends Pick<SpeechSynthesisVoice, 'lang' | 'name' | 'default'>>(
  list: readonly V[],
  l: string,
  here = '',
  who?: Speaker['who'],
): V | null {
  const worth = (v: V) =>
    +/natural|neural|enhanced|premium/i.test(v.name) * 4 +
    +(!!who && (who === 'man' ? HIS : HERS).test(v.name)) * 3 +
    +(v.lang.replace('_', '-') === here) * 2 +
    +v.default;
  return (
    list.filter((v) => v.lang.toLowerCase().startsWith(l)).sort((a, b) => worth(b) - worth(a))[0] ?? null
  );
}
const voice = (who?: Speaker['who']) =>
  synth && known.value >= 0 ? choose(synth.getVoices(), lang.value, navigator.language, who) : null;
/** Whether this device can speak the language in use */
export const speaks = () => !!voice();

/** The volume of the app, which is known elsewhere */
export const loud = ref(1);
let turn = 0;
/** Says it. Without a voice, only the mouth moves, and not for long: the text is there to be read. */
export function say(text: string, aloud = false, by: Speaker = {}) {
  hush();
  if (!text) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches,
    v = aloud ? voice(by.who) : null,
    mime = () => still || move(text, 0, 3600);
  if (!v) return void mime();
  const mine = ++turn,
    u = new SpeechSynthesisUtterance(text);
  u.voice = v;
  u.lang = v.lang;
  u.rate = by.rate ?? 1.02;
  u.volume = loud.value;
  // Where there is no man's voice, at least a deeper one
  u.pitch = by.who === 'man' && !HIS.test(v.name) ? 0.7 : (by.pitch ?? 1);
  // Browsers do not let a page speak before it is touched, and they do not say so
  const mute = window.setTimeout(() => mine === turn && mime(), 900);
  u.onstart = () => {
    clearTimeout(mute);
    if (mine === turn && !still) move(text);
  };
  u.onboundary = (e) => {
    if (mine === turn && !still && e.charIndex) move(text, e.charIndex);
  };
  u.onend = u.onerror = () => {
    clearTimeout(mute);
    if (mine === turn) rest();
  };
  synth!.speak(u);
}
function rest() {
  clearTimeout(timer);
  mouth.value = 'rest';
  talking.value = false;
}
/** Quiet at once: somebody is going to play */
export function hush() {
  turn++;
  synth?.cancel();
  rest();
}
