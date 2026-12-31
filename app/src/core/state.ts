import { computed, reactive, ref, shallowRef, watch } from 'vue';
import type {
  MarkSheet,
  PieceCard,
  PieceInfo,
  PieceState,
  Profile,
  Session,
  Settings,
  Slot,
  Speaker,
  TutorPrefs,
} from './types';
import { db, getKV, goneKey, plain, setKV, tutorKey } from './db';
import { applySession, newState } from './practice';
import { catalogue, measures, spanish, stored, tidy, worksAbout } from './content';
import type { Texts } from './guard';
import { ours } from './homes';
import { due, libraries, libraryOf, names, openLibraries, refresh, settle, shelves } from './libraries';
import { lacking, meet, mine, openTeachers, OURS_ID, type Teacher } from './teachers';
import { plays, shared } from './instruments';
import { keyOf, merge } from './marks';
import { rebuild, uidOf } from './history';
import { rough, traits, type Traits } from './skills';
import { points } from './grade';
import { TimeMap } from './time';
import { gather, together } from './works';
import { lang, speak, t } from './i18n';
import { weigh } from './latency';
import { profileNow, speakerNow } from './once';
import { home, route, tab } from './nav';
import { apart, isLate, worthSaying } from './through';

const DEFAULTS: Settings = {
  lang: 'auto',
  whole: false,
  beyond: [],
  drills: false,
  bench: 'x.scale.G.major.1.legato',
  drone: true,
  volDrone: 0.7,
  sort: 'level',
  reverse: false,
  zoom: 1,
  theme: 'night',
  paper: 'paper',
  names: false,
  nameNow: false,
  marks: true,
  fx: 'none',
  quality: 'auto',
  detail: 1,
  late: 1,
  hue: 'none',
  cursor: 'frame',
  tail: true,
  tone: 'red',
  lit: true,
  look: 1,
  fps: false,
  ear: false,
  lab: false,
  breeze: true,
  rustle: true,
  theatre: true,
  hall: 'auto',
  rung: 0,
  stave: true,
  buzz: true,
  drum: 'drum',
  needle: true,
  slices: true,
  struck: true,
  lengths: false,
  applause: true,
  roll: true,
  fingersSound: true,
  fingersNames: true,
  solid: false,
  solidHands: true,
  shown: false,
  told: [],
  tell: true,
  led: false,
  phrasing: true,
  further: true,
  vibrato: true,
  volAll: 1,
  volBand: 0.9,
  volSolo: 0.7,
  volClick: 0.7,
  click: false,
  countIn: 1,
  wait: 0,
  loopBreath: true,
  micTakes: null,
  a4: 440,
  speakers: [{ id: 'device', name: 'This device', delay: null }],
  speaker: 'device',
  keepAwake: true,
  speak: false,
  invite: { no: 0, until: 0 },
};
export const settings = reactive<Settings>({ ...DEFAULTS });
export const profiles = ref<Profile[]>([]);
export const profile = ref<Profile | null>(null);
watch(profile, (p) => (mine.value = p), { immediate: true, flush: 'sync' });
const raw = shallowRef<PieceCard[]>([]),
  texts = shallowRef<Texts>({});
/** The catalogue, with its titles in the language in use. The English ones are kept in `en`, to be found by them too. */
export const pieces = computed(() => [
  ...(lang.value === 'en' ? raw.value : told(raw.value, texts.value)),
  ...linked.value,
]);
export const told = (l: PieceCard[], said: Texts) =>
  l.map((p): PieceCard => {
    const x = said[p.id];
    return x && !p.imported ? { ...p, ...x, en: `${p.title} ${p.subtitle}`, was: [p.title, p.subtitle] } : p;
  });
/** The texts of a library in the language in use; if it has none, in English; and if not even that, as they come */
export const wording = (texts: Record<string, Texts>, own: string): Texts =>
  own === lang.value ? {} : (texts[lang.value] ?? (own === 'en' ? {} : texts.en) ?? {});
/** What the libraries that are on bring */
const linked = computed(() => {
  const on = libraries.value.filter(
      // Of one that is off there is still what the teacher at hand takes from it
      (l) => shelves.value[l.id] && (l.on || shelves.value[l.id].cards.some((c) => shared(c.id))),
    ),
    called = names(on, ['My own', ...raw.value.map((p) => p.collection)]);
  return on.flatMap((l) => {
    const s = shelves.value[l.id];
    // The example that ours carries for whoever makes a library is already in the app
    const cards = (
      ours(l) ? s.cards.filter((p) => !raw.value.some((r) => p.id === `${l.id}:${r.id}`)) : s.cards
    ).filter((p) => l.on || shared(p.id));
    return told(cards, wording(s.texts, l.languages[0])).map((p) => ({
      ...p,
      from: ours(l) ? undefined : called[l.id], // ours are among the rest
      kids: p.kids && l.children,
    }));
  });
});
const linkedWorks = computed(() =>
  Object.assign(
    {},
    ...libraries.value.map((l) => {
      const s = shelves.value[l.id],
        said = s ? wording(s.texts, l.languages[0]) : {};
      return { ...s?.works, ...abouts(said) };
    }),
  ),
);
const abouts = (x: Texts) =>
  Object.fromEntries(Object.entries(x).flatMap(([k, v]) => (v.about ? [[k, v.about]] : [])));
/** The same, as it is shown: the movements of a work, together */
export const works = computed(() =>
  gather(pieces.value, {
    ...(lang.value === 'en' ? worksAbout() : abouts(texts.value)),
    ...linkedWorks.value,
  }),
);
const measured = shallowRef<Record<string, Traits>>({});
/** What each score asks for. If its library brings no measures, they are worked out from what the card says. */
export const asked = computed<Record<string, Traits>>(() => ({
  ...Object.fromEntries(linked.value.map((c) => [c.id, c.traits ?? rough(c)])),
  ...measured.value,
}));
/** What is remembered of the works that were played, for when one leaves the catalogue: the past goes on counting it */
export type Known = Pick<
  PieceCard,
  'id' | 'title' | 'composer' | 'collection' | 'keyName' | 'level' | 'kids' | 'subtitle' | 'duration'
> & { traits: Traits };
export const known = shallowRef<Record<string, Known>>({});
export const states = reactive<Record<string, PieceState>>({});
/** With how each work is going */
export const standing = computed<Record<string, PieceState | undefined>>(() => ({
  ...states,
  ...Object.fromEntries(
    works.value.filter((w) => w.moves).map((w) => [w.id, together(w.id, w.moves!, states)]),
  ),
}));
/** Everything that is written down, and what counts: a time through that may only have been listened to waits for a word from the player */
export const diary = shallowRef<Session[]>([]),
  sessions = computed(() => diary.value.filter((s) => !s.unsure));
export const NO_PREFS: TutorPrefs = { off: false, no: [], later: {}, nudges: [] };
export const tutorPrefs = ref<TutorPrefs>({ ...NO_PREFS });
export const offline = ref<Set<string>>(new Set());
export const kids = computed(() => !!profile.value?.kids);
/** Whether whoever teaches is heard. Children hear them until it is turned off: many cannot read yet. */
export const aloud = computed({
  get: () => (kids.value ? settings.tell : settings.speak),
  set: (on) => (settings[kids.value ? 'tell' : 'speak'] = on),
});
export const speaker = computed<Speaker>(
  () => settings.speakers.find((s) => s.id === settings.speaker) ?? settings.speakers[0],
);
/** The least that the overall volume may be */
export const SOFTEST = 0.2;
export const COLORS = ['#ff7a59', '#ffb454', '#5fd0b8', '#7fb2ff', '#c79bff', '#ff8fb1'];
export const loadError = ref('');

export const toasts = ref<{ id: number; text: string; action?: string; run?: () => void }[]>([]);
const waiting: (() => void)[] = [];
let tn = 0,
  hushed = false;
/** Over a game there is nothing to read: what there is to say waits until it is left */
export function hush(on: boolean) {
  hushed = on;
  if (!on) for (const f of waiting.splice(0)) f();
}
export function toast(text: string, action?: string, run?: () => void) {
  if (hushed) return void waiting.push(() => toast(text, action, run));
  const id = ++tn;
  toasts.value = [...toasts.value.slice(-1), { id, text: t(text), action: action && t(action), run }];
  setTimeout(() => dismiss(id), action ? 9000 : 4200);
}
/** Whether it is being asked where the sound comes out */
export const asking = ref(false);
const AWAY = 20 * 60e3;
/** Whoever has a speaker that is late is asked if it is that one: when it is opened, when it is come back to after a while, and when something is plugged in or out */
function askSpeaker() {
  const some = () => settings.speakers.length > 1 && settings.speakers.some(isLate);
  if (isLate(speaker.value) && some()) asking.value = true;
  let left = 0;
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) left = Date.now();
    else if (Date.now() - left > AWAY && isLate(speaker.value) && some()) asking.value = true;
  });
  // Without leave for the microphone they have no name, and having it changes them all: only two lists with names can be compared
  const media = navigator.mediaDevices,
    names = async () => {
      const l = (await media.enumerateDevices().catch(() => [])).filter((d) => d.kind !== 'videoinput');
      return l.some((d) => d.label) ? [...new Set(l.map((d) => d.label))].sort().join() : '';
    };
  let was = '';
  if (!media?.enumerateDevices) return;
  void names().then((x) => (was = x));
  media.addEventListener?.('devicechange', async () => {
    const x = await names();
    if (was && x && x !== was && some()) asking.value = true;
    was = x || was;
  });
}
/** Whether the page to set the speaker by ear is open */
export const fitting = ref(false);
/** The speaker has been heard by the microphone. `loop`: seconds that both take; `lag`: what the speaker was counted to take; `said`: what the browser says of the microphone; `quiet`: nothing is said of the speaker, only the microphone is learnt */
export function timeSpeaker(loop: number, lag: number, said: number, quiet = false) {
  const s = speaker.value,
    x = weigh({ loop, lag, said, byEar: !!s.byEar, mic: settings.micTakes });
  if (x.is === 'learnt') settings.micTakes = x.mic;
  if (quiet) return;
  if (x.is === 'late') {
    if (worthSaying(settings.speakers, s, x.real, lag)) lateSpeaker(x.real, lag);
  } else if (x.is === 'doubt' && !s.doubted && worthSaying(settings.speakers, s, loop - said, lag)) {
    s.doubted = true;
    toast(
      t('Your speaker may not go with the score. Set it once by ear, and from then on I will know'),
      t('Set it'),
      () => (fitting.value = true),
    );
  }
}
/** The speaker takes longer than what was believed, and then the score goes ahead of the music */
function lateSpeaker(real: number, believed: number) {
  toast(
    t(
      'Your speaker is {0} ms late, and I was counting on {1}',
      Math.round(real * 1000),
      Math.round(believed * 1000),
    ),
    t('Adjust it'),
    () => {
      const s = speaker.value;
      if (s.id === 'device') {
        const id = `s${Date.now()}`;
        settings.speakers.push({ id, name: t('Bluetooth speaker'), delay: real });
        settings.speaker = id;
      } else s.delay = real;
    },
  );
}
export const dismiss = (id: number) => {
  toasts.value = toasts.value.filter((x) => x.id !== id);
};

let saving = 0;
export async function boot() {
  const kept = (await getKV<Partial<Settings>>('settings')) ?? {};
  if (!kept.look) {
    delete kept.cursor;
    delete kept.fx;
    if (kept.tone === 'white') delete kept.tone;
  } // until then the notes went up in smoke and the cursor glided: now both are a choice
  known.value = (await getKV<Record<string, Known>>('known')) ?? {};
  if (kept.speakers) Object.assign(kept, apart(kept.speakers.map(speakerNow), kept.speaker ?? 'device'));
  // It could be taken to nothing with a finger that was only passing by, and then nothing was heard and nobody knew why
  if ((kept.volAll ?? 1) < SOFTEST) kept.volAll = 1;
  Object.assign(settings, kept);
  askSpeaker();
  speak(settings.lang);
  watch(
    () => settings.lang,
    async (l) => {
      speak(l);
      await refreshPieces();
    },
  );
  watch(
    settings,
    () => {
      clearTimeout(saving);
      saving = window.setTimeout(
        () =>
          void setKV('settings', settings).catch(() =>
            toast('The settings could not be saved: the browser does not allow it'),
          ),
        250,
      );
    },
    { deep: true },
  );
  profiles.value = (await (await db()).getAll('profiles')).map(profileNow);
  const last = await getKV<string>('profile'),
    p = profiles.value.find((x) => x.id === last) ?? profiles.value[0];
  if (p) await enter(p);
  await openLibraries().catch(() => {});
  await openTeachers().catch(() => {});
  await refreshPieces();
  void seek();
  // On a tablet an app is hardly ever opened: one comes back to it
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && !seeking.value) void refreshLibraries();
  });
}
export async function refreshPieces() {
  try {
    if (lang.value === 'es' && !Object.keys(texts.value).length) texts.value = await spanish();
    const [cards, sums] = await Promise.all([catalogue(), measures()]);
    measured.value = Object.fromEntries(cards.map((c) => [c.id, sums[c.id] ?? own(c)]));
    raw.value = cards;
    loadError.value = '';
    await restock();
    void tidy(raw.value.filter((p) => !p.imported));
  } catch {
    loadError.value = 'The library could not be loaded. Check the connection and try again.';
  }
}
/** Which pieces are on the device */
export const restock = async () => {
  offline.value = await stored(pieces.value);
};
/** Nothing changes under whoever is looking at a piece or playing it */
const free = () =>
  new Promise<void>((ok) => {
    if (!route.piece) return ok();
    const stop = watch(
      () => route.piece,
      (p) => {
        if (p) return;
        stop();
        ok();
      },
    );
  });
/** Asks one library for what is new */
export async function renew(id: string) {
  const fresh = await refresh(id, free),
    l = libraryOf(id);
  if (l && lacking(l)) await meet(l).catch((e) => console.warn(`The teacher of ${l.name}:`, e));
  if (!fresh) return;
  const s = shelves.value[id];
  if (s) await tidy(s.cards, id, s.withdrawn);
  await restock();
}
/** The library never waits for this: what they brought last time is already there */
export const refreshLibraries = async (soon?: number) => {
  if (await settle(free).catch(() => false)) await restock();
  await Promise.all(due(kids.value, Date.now(), lacking, soon).map((l) => renew(l.id)));
};
/** Whoever is enrolling needs a teacher now: whether they are on their way, and how to ask again */
export const seeking = ref(false);
export async function seek(again = false) {
  if (seeking.value) return;
  seeking.value = true;
  try {
    if (again && (await settle(free, true).catch(() => false))) await restock();
    await refreshLibraries(0);
  } finally {
    seeking.value = false;
  }
}

/** The scores that the family brings are measured here, with what came with them */
function own(c: PieceCard): Traits {
  const i = c as PieceInfo;
  if (!c.imported || !i.solo?.length) return rough(c);
  try {
    return traits(i, points(i.solo, new TimeMap(i.map.q, i.map.t)));
  } catch {
    return rough(c);
  }
}
/** Keeps a line of each work that was played */
function remember() {
  const n = { ...known.value };
  let more = false;
  for (const id of new Set(diary.value.map((s) => s.piece))) {
    if (n[id]) continue;
    const c = (id.includes(':') ? linked : raw).value.find((p) => p.id === id);
    if (!c) continue;
    n[id] = {
      id,
      title: c.title,
      subtitle: c.subtitle,
      composer: c.composer,
      collection: c.collection,
      keyName: c.keyName,
      level: c.level,
      kids: c.kids,
      duration: c.duration,
      traits: asked.value[id],
    };
    more = true;
  }
  if (!more) return;
  known.value = n;
  void setKV('known', n).catch(() => {});
}
watch([diary, raw, linked], remember);

export async function enter(p: Profile) {
  const d = await db();
  tutorPrefs.value = { ...NO_PREFS, ...(await getKV<TutorPrefs>(tutorKey(p.id))) };
  for (const k of Object.keys(states)) delete states[k];
  for (const s of await d.getAllFromIndex('states', 'profile', p.id)) states[s.piece] = s;
  diary.value = await d.getAllFromIndex('sessions', 'profile', p.id);
  profile.value = p;
  await setKV('profile', p.id);
}
export async function saveProfile(p: Profile) {
  await (await db()).put('profiles', plain(p));
  const i = profiles.value.findIndex((x) => x.id === p.id);
  profiles.value = i < 0 ? [...profiles.value, p] : profiles.value.map((x) => (x.id === p.id ? p : x));
  if (profile.value?.id === p.id) profile.value = p;
}
/** To the class of another teacher, with the instrument that they teach. What each one knows of the student (the level, the course, the homework)
 *  waits for them, and somebody new knows nothing yet: they have to be told how much time there is, and the level. */
export async function follow(x: Pick<Teacher, 'id' | 'instrument'>) {
  const p = profile.value,
    from = p?.teacher ?? OURS_ID;
  if (!p) return;
  if (x.id !== from) {
    const { others = {}, ...now } = tutorPrefs.value,
      { [x.id]: then, ...rest } = others;
    tutorPrefs.value = {
      ...NO_PREFS,
      told: now.told,
      ...then,
      off: false,
      others: { ...rest, [from]: now },
    };
    await setKV(tutorKey(p.id), tutorPrefs.value);
  }
  await saveProfile({ ...p, teacher: x.id, ...plays(x.instrument) });
}
/** From the children's mode to the complete one and back, whenever one likes */
export async function childish(on: boolean) {
  if (!profile.value) return;
  await saveProfile({ ...profile.value, kids: on });
  tab(home.value);
}
export async function removeProfile(id: string) {
  const d = await db(),
    tx = d.transaction(['profiles', 'states', 'sessions', 'marks', 'kv'], 'readwrite');
  await tx.objectStore('profiles').delete(id);
  const kv = tx.objectStore('kv');
  for (const k of [tutorKey(id), goneKey(id)]) await kv.delete(k);
  // What was recorded goes too (core/looks.ts)
  for (const k of await kv.getAllKeys()) if (String(k).startsWith(`look/${id}/`)) await kv.delete(k);
  for (const s of ['states', 'sessions', 'marks'] as const)
    for (const k of await tx.objectStore(s).index('profile').getAllKeys(id))
      await tx.objectStore(s).delete(k as never);
  await tx.done;
  profiles.value = profiles.value.filter((p) => p.id !== id);
  if (profile.value?.id === id) {
    profile.value = null;
    if (profiles.value[0]) await enter(profiles.value[0]);
  }
}

export const stateOf = (piece: string) => states[piece] ?? newState(profile.value?.id ?? '', piece);
export async function saveState(s: PieceState) {
  states[s.piece] = s;
  if (profile.value) await (await db()).put('states', plain(s));
}
export const patchState = (piece: string, x: Partial<PieceState>) => saveState({ ...stateOf(piece), ...x });

/* What the player writes on the scores */
export const marksOf = async (who: string, piece: string, part: 1 | 2) =>
  (await db()).get('marks', keyOf(who, piece, part));
/** Together with what is there, in case the same piece is open in another window */
export async function saveMarks(s: MarkSheet) {
  const d = await db(),
    old = await d.get('marks', s.key);
  if (!old) void navigator.storage?.persist?.().catch(() => {}); // unlike the practice, a mark cannot be made again by playing
  await d.put('marks', plain(old ? merge(s, old) : s));
}
export async function dropMarks(piece: string) {
  const d = await db();
  for (const s of await d.getAllFromIndex('marks', 'piece', piece)) await d.delete('marks', s.key);
}

/** What the tutor had proposed, if it was accepted: the session will say so */
let proposed: { piece: string; slot: Slot } | null = null;
export const accept = (piece: string, slot: Slot) => {
  proposed = { piece, slot };
};
export async function saveTutor(x: Partial<TutorPrefs>) {
  tutorPrefs.value = { ...tutorPrefs.value, ...x };
  if (profile.value) await setKV(tutorKey(profile.value.id), tutorPrefs.value);
}

/** Heat is written as it happens; the rest of the state when the session ends */
export async function record(x: Session): Promise<Session> {
  if (proposed?.piece !== x.piece) proposed = null;
  const other = profile.value?.teacher,
    s: Session = {
      ...x,
      uid: uidOf(x),
      ...(proposed ? { slot: proposed.slot } : {}),
      ...(other && other !== OURS_ID ? { teacher: other } : {}),
    };
  const id = await (await db()).add('sessions', plain(s));
  const done = { ...s, id: id as number };
  diary.value = [...diary.value, done];
  await saveState(applySession(stateOf(s.piece), done));
  return done;
}
/** How it went; and so it was played, if that was not known */
export async function rate(x: Session) {
  const { unsure, ...s } = x;
  await (await db()).put('sessions', plain(s));
  const waited = unsure ?? diary.value.find((y) => y.id === s.id)?.unsure;
  diary.value = diary.value.map((y) => (y.id === s.id ? s : y));
  if (waited) return saveState(applySession(stateOf(s.piece), s));
  const st = { ...stateOf(s.piece) };
  if (!s.completed) return;
  if (s.rating === 'clean') st.clean = Math.max(st.clean, s.rate);
  if (s.accuracy !== undefined) st.acc = s.accuracy;
  await saveState(st);
}

/* ── Changing the past ─ everything that hangs from it is made again, and what the player chose stays ── */
async function rewrite(touched: string[], after: Session[]) {
  const before = diary.value;
  diary.value = after;
  for (const piece of new Set(touched)) if (piece) await saveState(rebuild(stateOf(piece), before, after));
}
async function gone(change: (l: string[]) => string[]) {
  const k = goneKey(profile.value!.id);
  await setKV(k, change((await getKV<string[]>(k)) ?? []));
}
export async function editSession(s: Session) {
  const old = diary.value.find((x) => x.id === s.id);
  if (!old) return;
  const n: Session = { ...s, uid: uidOf(old), edited: Date.now() };
  await (await db()).put('sessions', plain(n));
  await rewrite(
    [old.piece, n.piece],
    diary.value.map((x) => (x.id === n.id ? n : x)),
  );
}
export async function dropSession(s: Session) {
  await gone((l) => [...l, uidOf(s)]);
  await (await db()).delete('sessions', s.id!);
  await rewrite(
    [s.piece],
    diary.value.filter((x) => x.id !== s.id),
  );
}
/** Puts back one that was deleted, or writes one down by hand */
export async function addSession(s: Session) {
  const n: Session = { ...s, uid: uidOf(s) };
  delete n.id;
  await gone((l) => l.filter((u) => u !== n.uid));
  const id = (await (await db()).add('sessions', plain(n))) as number;
  await rewrite([n.piece], [...diary.value, { ...n, id }]);
}
