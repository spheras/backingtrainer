import { computed, reactive, shallowRef } from 'vue';
import type { Line as Breath } from '../audio/line';
import type { Tone } from '../audio/voice';
import { OURS } from './homes';
import { drawer, libraries, shelves, type Library } from './libraries';
import type { Game } from './echo';
import type { Clef } from './snippet';
import type { Brought, Written } from './exam/brought';
import { db, getKV, setKV } from './db';
import { pull, Trouble } from './door';
import { mp3Seconds, pagesOf, Refused, speechOf, teacherOf, TUTOR, webpSize, type Pages } from './guard';
import { lang, t } from './i18n';
import { RULES, type Rules } from './lesson';
import type { Profile } from './types';
import type { Plan, Practice } from './teaching';
import type { Thread } from './growth';
import { WORDS, type Occasion } from './words';

/**
 * Who can teach. A teacher lives in a library, in a repository of their own (docs/design/teachers.md), and comes with it: how they look, what
 * they say, the course, the advice on each piece, the instrument and how it sounds. All of it is data, read through the same door as the pieces.
 * What one of them does not bring, the app has.
 */

/** A theme of the course */
export interface Unit {
  /** kept for ever: the progress of people hangs from it */ id: string;
  level: 1 | 2 | 3 | 4 | 5;
  title: string;
  /** what one will be able to do at the end */ aim: string;
  /** what the teacher asks to listen to while practising it */ listen?: string;
  /** exercises of sound (core/drills.ts) */ sound: string[];
  /** scales, arpeggios, patterns and articulation, in the keys of its works */ technique: string[];
  studies: string[];
  /** to choose from: one or two finish the unit */ works: string[];
  /** for two */ duet?: string;
  /** the topics of theory that it is built on (core/academy/course.json) */ needs?: string[];
  /** about the instrument itself, before playing */ lessons?: string[];
  /** the exercises of each strand of the class (core/teaching.ts), in the place of `sound` and `technique` */ practice?: Practice;
  /** the strands of each class of the week, if they are not those of the plan */ week?: string[][];
  /** how many weeks it usually takes */ weeks?: number;
  /** how fast its exercises are begun, in crotchets a minute: whoever plays them well is asked for more */ tempo?: number;
  /** the exam of playing that closes it, if it has one: that of the year */ trial?: import('./trial').TrialPart[];
}
export type Time = 'class' | 'practice' | 'homework' | 'review';
/** How loud a held note goes: always the same, more and more, less and less, or both */
export type Shape = 'even' | 'grow' | 'fade' | 'swell';
/** Something about the instrument itself: how to hold it, how to blow, how some notes are made */
export interface Lesson {
  id: string;
  title: string;
  /** what it is for, if it is not a class: something to be repeated, homework of another day, or a review */ is?: Time;
  /** the topics of theory that it takes for granted (core/academy/course.json) */ needs?: string[];
  steps?: Page[];
  /** they are in `lessons-<this number>.json`, which is brought when one of its lessons is opened */ pages?: number;
  /** where the fingers rest in it, if the instrument does not say it */ hands?: Hands;
  /** the notes that are learnt in it, as they sound */ notes?: number[];
  /** played by ear with the teacher at the end; its notes, if they are not all that are known, home first */ game?: {
    is: Game;
    notes?: number[];
  };
}
/** Which part each finger rests on, from the thumb to the little one; '' is none */
export type Hands = Partial<Record<'left' | 'right', string[]>>;
/** A line of music, as in the exams: “G4 A4:0.5 r | F#4:3” */
export interface Line {
  music: string;
  key?: number;
  meter?: [number, number];
  bpm?: number;
  clef?: Clef;
  /** how many quarters the beams join, if it is not a beat: “[1]” in 6/8 is a mistake, to be found */ groups?: number[];
}
/** Something to be heard or looked at, and which of the answers is its own (`sort`) */
export interface Sorted extends Partial<Line> {
  /** a work of the catalogue, as it is recorded */ work?: string;
  /** the music is only heard */ hear?: boolean;
  /** which of the answers, from 0 */ is: number;
  why: string;
}
/** What a teacher says while pointing at the music */
export interface Beat {
  says: string;
  /** these notes, counted from 0 */ notes?: number[];
  /** or one of the signs at the beginning */ sign?: 'clef' | 'key' | 'meter';
  /** it is heard, too */ hear?: boolean;
}
/** A page of a lesson: something to see or to do, one thing in each (docs/design/lessons.md) */
export interface Page {
  says: string;
  /** its name, for whoever comes back to it from a review */ id?: string;
  /** a new part of the lesson begins here, and what it is about */ part?: string;
  picture?: string;
  hands?: Hands;
  /** what may go wrong here, as whoever it happens to would say it, and what is to be done then */ help?: {
    if: string;
    do: string;
  }[];
  /** the instrument, with these parts pressed; `off`, only the hands on it */ show?: {
    press?: string[];
    half?: string[];
    off?: boolean;
  };
  /** which finger is that one, on a drawn hand. The thumb is 1. */ finger?: {
    hand: 'left' | 'right';
    ask: number[];
  };
  /** to be touched on the drawing of the instrument */ find?: {
    notes?: number[];
    parts?: string[];
    /** in any order */ any?: boolean;
    /** the next one is not lit until it goes wrong */ hidden?: boolean;
    /** how each of the notes is said: “D#” */ names?: string[];
    /** which ones they are is not said: it is what the page asks */ secret?: boolean;
  };
  /** heard, touched and played */ tune?: Line & {
    words?: string[];
    ways?: ('listen' | 'touch' | 'play')[];
    exact?: boolean;
    /** at first sight: it can only be heard once it has been played */ unheard?: boolean;
    /** by ear: it can only be seen once it has been played */ copy?: boolean;
  };
  /** air, as long as it holds */ blow?: {
    seconds: number;
    times?: number;
    note?: number;
    /** in its octave */ exact?: boolean;
    /** without the instrument: the microphone has nothing to hear */ air?: boolean;
    /** its loudness is drawn while it sounds, over the one that is asked for */ shape?: Shape;
    /** with `note`: whether it is high or low is drawn */ tuned?: boolean;
  };
  /** a rhythm to be tapped, with what is said on each note */ clap?: Line & {
    words?: string[];
    /** the metronome is not heard from here to here, in quarters */ hush?: [number, number];
    /** the finger stays down for as long as each note lasts: only where that is what is taught */ hold?: boolean;
  };
  /** the beat with one hand, or with the foot, and the rhythm with the other */ both?: Line;
  /** the bar that is not as it sounds (`heard`), or that is badly written (`bars`, from 1): it is touched */ spot?: {
    ask?: string;
    of: (Line & { heard?: string; bars?: number[]; why: string })[];
  };
  /** music without its bar lines, which have to be put */ lines?: Line & { meter: [number, number] };
  ask?: Written;
  /** cards to be put in their order */ order?: { says: string; picture?: string }[];
  /** what to look at in oneself. Nobody answers: only for the body and the instrument */ check?: string[];
  /** music on the wall: it stays there, and the teacher goes on explaining it, a thing at a time */ tell?: Line & {
    /** what it is, and whose */ by?: string;
    /** with what the page says */ hear?: boolean;
    /** the lights of the bar go by under it, and the metronome with them */ count?: boolean;
    /** what comes after that */ beats: Beat[];
  };
  /** a work of the catalogue, as it is recorded, with the lights of its meter; and the notes it begins with, which light up with it */
  work?: Partial<Line> & { id: string; meter: [number, number]; /** the drum, on each beat */ tap?: boolean };
  /** the same thing, written or felt in two ways, one under the other */ versus?: (Line & {
    name: string;
    says: string;
  })[];
  /** one thing after another, and always the same question. What went wrong comes back at the end. */ sort?: {
    ask: string;
    say: string[];
    of: Sorted[];
  };
  /** bars to be written with the figures one knows; and then, with `notes`, a tune out of them */ write?: {
    meter: [number, number];
    bars: number;
    /** in quarters; a rest, if negative */ figures: number[];
    /** those that are there from the beginning */ given?: number[];
    /** a dictation: this is heard, and has to be written */ like?: string;
    /** “G4”, “F#4” */ notes?: string[];
    key?: number;
    clef?: Clef;
    bpm?: number;
    /** a note may go over a beat: syncopations. In a dictation it is known by itself */ across?: boolean;
  };
  /** practice made while it goes, for as long as somebody needs it: a rhythm on a drum, or notes, on a ribbon (core/maker.ts) */
  practise?: import('./maker').Order & {
    /** the drum; or the notes, by their names, on the drawing or on the real instrument, and then the ribbon waits */
    on?: 'drum' | 'names' | 'keys' | 'play';
    /** made for whoever is there: with the notes they have just learnt, with all that they know, or with those of the place that resists; and on
     *  the drum, with the step of the training that they are on */ whose?: 'new' | 'known' | 'hard';
    /** how many bars have to come out: 8, if it is not said */ goal?: number;
  };
  /** what was learnt, in some questions. `back`: the page (`id`) where it is explained, for whoever does not know it */
  recap?: (Written & { back?: string })[];
  /** the notes with a sharp or a flat are looked for. They are written without it, and it sounds wrong until each one is mended; with a `key`,
   *  the ones that the signature changes, and nothing sounds wrong */
  mend?: Line & {
    /** once they are all mended, their signs are gathered into this signature */ gather?: number;
  };
  /** a whole page of music, tapped on a drum and touched on the drawn instrument, for as long as it takes */ score?: Partial<Line> & {
    /** instead of music: a page that the app writes, another each time, of this step of the training: “rhythm.4” */ rung?: string;
    bars?: number;
    title?: string;
    by?: string;
    ways?: ('drum' | 'names' | 'keys')[];
    /** the key is not lit when it goes wrong */ alone?: boolean;
  };
  /** music to look at, that sounds when touched */ staff?: Line & { names?: boolean };
  /** notes to be put on the stave, or on a keyboard */ place?: {
    notes?: number[];
    on?: 'staff' | 'keys';
    /** with their signs, all of them on one stave: “F#4” */ names?: string[];
    key?: number;
    /** which ones they are is not said: it is what the page asks */ secret?: boolean;
    /** in its octave, and not in any */ exact?: boolean;
  };
  /** questions that the app writes */ drill?: {
    subject: string;
    grade: number;
    long?: number;
    /** only about these things (`by`, in core/exam) */ only?: string[];
    /** for reading: from this note to that one, and not as far as the grade goes */ notes?: [string, string];
  };
}
/** Something of the instrument, as it is drawn for the fingers: a hole, a key, or its body, which nobody presses */
export interface Part {
  id: string;
  at: [left: number, top: number, width: number, height: number];
  look: 'body' | 'hole' | 'key' | 'white' | 'black';
  round?: number;
  hand?: 'left' | 'right';
  finger?: 'thumb' | 'index' | 'middle' | 'ring' | 'little';
  says?: string;
}
/** Where the fingers go for a note */
export interface Position {
  notes: number[];
  press: string[];
  half?: string[];
  /** when there are several */ name?: string;
  /** only for this kind of the instrument */ kind?: string;
  says?: string;
}
/** A step of the way through the exercises, for whoever goes on their own */
export interface Stage {
  id: string;
  title: string;
  purpose: string;
  /** 1 to 5 */ level: number;
}
/** A picture of real hands on the instrument, and where the tip of each finger is in it */
export interface Grip {
  picture: string;
  size: [width: number, height: number];
  /** what is seen of it */ view?: [left: number, top: number, width: number, height: number];
  tips: Partial<Record<'left' | 'right', Partial<Record<NonNullable<Part['finger']>, [number, number]>>>>;
  /** hands whose thumb is behind the instrument */ behind?: ('left' | 'right')[];
}
export interface Instrument {
  id: string;
  /** as the pieces call it: “Flute” */ name: string;
  /** as it is chosen: “Transverse flute” */ title: string;
  /** semitones from what sounds to what is written for it */ transpose?: number;
  /** what a student reaches without trouble, as it sounds */ low: number;
  high: number;
  fingerings?: { notes: number[]; names: string[] }[];
  board?: { size: [width: number, height: number]; parts: Part[] };
  /** hands that hold it, as they are */ grip?: Grip;
  /** what is written on each finger, from the thumb, if it is not 1 to 5 */ numbers?: Hands;
  /** kinds of the instrument with other positions, the usual one first, and how to tell which one it is */ kinds?: {
    name: string;
    tell: string;
  }[];
  positions?: Position[];
  tones?: Tone[];
  line?: Breath;
}
/** teacher.json, as it is checked by core/guard.ts */
export interface Script {
  /** what goes on beside the course (core/growth.ts) */ growth?: Thread[];
  /** what a class is made of, and each day of the week (core/teaching.ts) */ plan?: Plan;
  name: string;
  says: string;
  /** what is by others in what they bring */ credits?: string;
  voice?: { who?: 'woman' | 'man'; pitch?: number; rate?: number };
  instrument: Instrument;
  places?: Record<string, [left: number, top: number, width: number]>;
  course: Unit[];
  lessons?: Lesson[];
  /** those that they have written, besides the ones of the app */ exams?: Brought[];
  path?: { stages?: number[]; steps?: Omit<Stage, 'level'>[] };
  notes?: Record<string, string>;
  words?: Partial<Record<Occasion, string[]>>;
  rules?: { [K in keyof Rules]?: Partial<Rules[K]> };
}
/** What is kept of one of them, in the database: the drawings and the voice go to the drawer of the library */
interface Kept {
  revision: string;
  files: Record<string, number>;
  script: Script;
  speech: Record<string, Record<string, string>>;
}
export interface Teacher extends Omit<Script, 'rules' | 'path' | 'words' | 'notes'> {
  /** that of the library where they live */ id: string;
  notes: Record<string, string>;
  path: Stage[];
  rules: Rules;
  has: (picture: string) => boolean;
}

const kept = shallowRef<Record<string, Kept>>({});
/** The languages that the app speaks */
const SPOKEN = ['es', 'en'];

/** Those of the libraries that are on, in the language in use, and with the pieces by the names that they have here */
export const teachers = computed<Teacher[]>(() =>
  libraries.value.flatMap((l) => {
    const k = kept.value[l.id];
    return l.on && k ? [told(l, k)] : [];
  }),
);
function told(l: Library, k: Kept): Teacher {
  const s = k.script,
    say = l.languages[0] === lang.value ? undefined : (k.speech[lang.value] ?? k.speech.en),
    x = (text: string) => (say && Object.hasOwn(say, text) ? say[text] : text),
    /** in this lesson, if it is said there in another way: “the-stave|The first” */ within =
      (at: string) => (text: string) =>
        say && Object.hasOwn(say, `${at}|${text}`) ? say[`${at}|${text}`] : x(text),
    mine = new Set(shelves.value[l.id]?.cards.map((c) => c.id));
  let lessons: Teacher['lessons'];
  /** Of their own library, or else of the app or of the library that is named */
  const id = (p: string) => (mine.has(`${l.id}:${p}`) ? `${l.id}:${p}` : p);
  return {
    ...s,
    id: l.id,
    says: x(s.says),
    credits: s.credits && x(s.credits),
    instrument: {
      ...s.instrument,
      title: x(s.instrument.title),
      board: s.instrument.board && {
        ...s.instrument.board,
        parts: s.instrument.board.parts.map((p) => ({ ...p, ...(p.says && { says: x(p.says) }) })),
      },
      positions: s.instrument.positions?.map((p) => ({ ...p, ...(p.says && { says: x(p.says) }) })),
    },
    // Thousands of pages: they are not said until somebody opens a lesson
    get lessons() {
      return (lessons ??= s.lessons?.map((l) => ({
        ...l,
        title: within(l.id)(l.title),
        steps: l.steps?.map((p) => pageIn(p, within(l.id))),
      })));
    },
    exams: s.exams?.map((e) => ({
      ...e,
      title: x(e.title),
      says: x(e.says),
      questions: e.questions.map((q) => ({
        ...q,
        ask: x(q.ask),
        say: q.say.map(x),
        ...(q.why && { why: x(q.why) }),
      })),
    })),
    ...(s.plan && {
      plan: { ...s.plan, strands: s.plan.strands.map((y) => ({ ...y, title: x(y.title), why: x(y.why) })) },
    }),
    ...(s.growth && {
      growth: s.growth.map((g) => ({
        ...g,
        title: x(g.title),
        why: x(g.why),
        steps: g.steps.map((r) => ({
          ...r,
          title: x(r.title),
          aim: x(r.aim),
          sign: x(r.sign),
          practice: r.practice.map((y) => (y.startsWith('x.') ? y : id(y))),
        })),
      })),
    }),
    course: s.course.map((u) => ({
      ...u,
      title: x(u.title),
      aim: x(u.aim),
      ...(u.listen && { listen: x(u.listen) }),
      studies: u.studies.map(id),
      ...(u.trial && {
        trial: u.trial.map((p) => ({
          ...p,
          title: x(p.title),
          says: x(p.says),
          of: p.of.map((y) => (y.startsWith('x.') ? y : id(y))),
        })),
      }),
      ...(u.practice && {
        practice: Object.fromEntries(
          Object.entries(u.practice).map(([k, l]) => [k, l.map((y) => (y.startsWith('x.') ? y : id(y)))]),
        ),
      }),
      works: u.works.map(id),
      ...(u.duet && { duet: id(u.duet) }),
    })),
    notes: Object.fromEntries(Object.entries(s.notes ?? {}).map(([p, text]) => [id(p), x(text)])),
    path: (s.path?.steps ?? []).map((p, i) => ({
      id: p.id,
      title: x(p.title),
      purpose: x(p.purpose),
      level: levelOf(i, s.path?.stages ?? []),
    })),
    rules: {
      ...RULES,
      ...s.rules,
      share: { ...RULES.share, ...s.rules?.share },
      room: { ...RULES.room, ...s.rules?.room },
    },
    has: (picture) => `${picture}.webp` in k.files,
  };
}

/** A page of a lesson in the language of the app */
export const pageIn = (p: Page, x: (s: string) => string): Page => ({
  ...p,
  says: x(p.says),
  ...(p.part && { part: x(p.part) }),
  ...(p.versus && { versus: p.versus.map((v) => ({ ...v, name: x(v.name), says: x(v.says) })) }),
  ...(p.sort && {
    sort: {
      ask: x(p.sort.ask),
      say: p.sort.say.map(x),
      of: p.sort.of.map((o) => ({ ...o, why: x(o.why) })),
    },
  }),
  ...(p.spot && {
    spot: {
      ...(p.spot.ask && { ask: x(p.spot.ask) }),
      of: p.spot.of.map((o) => ({ ...o, why: x(o.why) })),
    },
  }),
  ...(p.recap && {
    recap: p.recap.map((q) => ({
      ...q,
      ask: x(q.ask),
      say: q.say.map(x),
      ...(q.why && { why: x(q.why) }),
    })),
  }),
  ...(p.ask && {
    ask: { ...p.ask, ask: x(p.ask.ask), say: p.ask.say.map(x), ...(p.ask.why && { why: x(p.ask.why) }) },
  }),
  ...(p.help && { help: p.help.map((h) => ({ if: x(h.if), do: x(h.do) })) }),
  ...(p.order && { order: p.order.map((c) => ({ ...c, says: x(c.says) })) }),
  ...(p.tell && {
    tell: {
      ...p.tell,
      ...(p.tell.by && { by: x(p.tell.by) }),
      beats: p.tell.beats.map((b) => ({ ...b, says: x(b.says) })),
    },
  }),
  ...(p.score && {
    score: {
      ...p.score,
      ...(p.score.title && { title: x(p.score.title) }),
      ...(p.score.by && { by: x(p.score.by) }),
    },
  }),
  ...(p.check && { check: p.check.map(x) }),
  ...(p.tune?.words && { tune: { ...p.tune, words: p.tune.words.map(x) } }),
  ...(p.clap?.words && { clap: { ...p.clap, words: p.clap.words.map(x) } }),
});

/** `stages`: how many steps there are of each level */
const levelOf = (i: number, stages: number[]) => {
  let n = 0;
  while (i >= 0 && n < 5) i -= stages[n++] ?? 0;
  return n || 1;
};

/** Whose student the person at hand is. Until there was a choice, everybody was of the first one. */
export const mine = shallowRef<Pick<Profile, 'teacher'> | null>(null);
export const OURS_ID = OURS.id;
export const teacherId = computed(() => mine.value?.teacher ?? OURS_ID);
export const teacher = computed(() => teachers.value.find((x) => x.id === teacherId.value) ?? null);
/** The instrument at hand. Without a teacher, the flute, which is what there was. */
export const FLUTE = {
  id: 'flute',
  name: 'Flute',
  title: 'Transverse flute',
  transpose: 0,
  low: 60,
  high: 93,
};
export const instrument = computed<Instrument>(() => teacher.value?.instrument ?? FLUTE);

const day = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5);
/** What a teacher says on an occasion, in their own words or in those of the app. With several to choose from, another one each day. */
export function saidBy(id: string, o: Occasion, ...args: unknown[]): string {
  const k = kept.value[id],
    l = teachers.value.some((x) => x.id === id) ? k?.script.words?.[o] : undefined;
  if (!l?.length) return t(WORDS[o], ...args);
  const s = l[(day() + o.length) % l.length],
    own = libraries.value.find((x) => x.id === id)?.languages[0] === lang.value,
    say = own ? undefined : (k.speech[lang.value] ?? k.speech.en);
  return (say && Object.hasOwn(say, s) ? say[s] : s).replace(/\{(\d)\}/g, (_, i) => String(args[+i] ?? ''));
}
export const phrase = (o: Occasion, ...args: unknown[]) => saidBy(teacherId.value, o, ...args);
/** The name of something of the instrument, a fingering or itself: said by the teacher, or by the app */
export function called(name: string): string {
  const say = kept.value[teacherId.value]?.speech[lang.value];
  return say && Object.hasOwn(say, name) ? say[name] : t(name);
}
export const fingerings = (midi: number): string[] =>
  instrument.value.fingerings?.find((f) => f.notes.includes(midi))?.names ??
  instrument.value.positions?.flatMap((p) => (p.notes.includes(midi) && p.name) || []) ??
  [];

/* ── Bringing them ───────────────────────────────────── */
const key = (id: string) => `teacher/${id}`;
/** What was brought other times */
export async function openTeachers() {
  const all: Record<string, Kept> = {};
  for (const l of libraries.value) {
    const k = l.teacher && (await getKV<Kept>(key(l.id)));
    if (k) all[l.id] = k;
  }
  kept.value = all;
}
/** Brings what is new of the teacher of a library, or takes away one that is not there any more. -> whether something changed */
export async function meet(l: Library): Promise<boolean> {
  const now = kept.value[l.id],
    w = l.teacher;
  if (!w) {
    if (!now) return false;
    const { [l.id]: _, ...rest } = kept.value;
    kept.value = rest;
    await (await db()).delete('kv', key(l.id));
    return true;
  }
  if (now?.revision === w.revision) return false;
  const get = (f: string) => pull(`${l.url}teacher/${f}?v=${w.revision}`, TUTOR.json, { bytes: w.files[f] });
  try {
    const script = teacherOf(await get('teacher.json')),
      speech: Kept['speech'] = {};
    for (const x of SPOKEN) if (w.files[`${x}.json`]) speech[x] = speechOf(await get(`${x}.json`));
    const k: Kept = { revision: w.revision, files: w.files, script, speech };
    kept.value = { ...kept.value, [l.id]: k };
    undress(l.id);
    await setKV(key(l.id), k);
    void clear(l.id, w.revision);
    return true;
  } catch (e) {
    if (e instanceof Refused) throw new Trouble('broken', `teacher: ${e.message}`);
    throw e;
  }
}

/* ── How they look and sound ─────────────────────────── */
const box = async (id: string) => {
  try {
    return 'caches' in self ? await caches.open(drawer(id)) : null;
  } catch {
    return null;
  }
};
/** A drawing or the voice of a teacher: the one that is kept, or the one that is published */
async function file(id: string, f: string): Promise<ArrayBuffer> {
  const k = kept.value[id],
    l = libraries.value.find((x) => x.id === id);
  if (!k || !l || !k.files[f]) throw new Trouble('missing');
  const url = new URL(`./content/@${id}/teacher/${f}?v=${k.revision}`, document.baseURI).href,
    c = await box(id),
    hit = await c?.match(url);
  if (hit) return hit.arrayBuffer();
  const kind = f.slice(f.lastIndexOf('.') + 1) as 'webp' | 'mp3' | 'glb' | 'json',
    b = await pull(`${l.url}teacher/${f}?v=${k.revision}`, TUTOR[kind], { bytes: k.files[f] });
  await c
    ?.put(url, new Response(b.slice(0), { headers: { 'content-length': String(b.byteLength) } }))
    .catch(() => {});
  return b;
}
/* The pages of the lessons: a year of them weighs as much as the rest of the app, so each year waits for its first lesson */
const years = shallowRef<Record<string, Pages>>({}),
  yearOf = (id: string, l: Lesson) => `${id}/${kept.value[id]?.revision}/${l.pages}`;
/** Brings those of a lesson, with the others of its year */
export async function openPages(id: string, l: Lesson): Promise<void> {
  const k = yearOf(id, l);
  if (!l.pages || years.value[k]) return;
  const x = pagesOf(await file(id, `lessons-${l.pages}.json`));
  years.value = { ...years.value, [k]: x };
}
/** The pages of a lesson of the teacher at hand, in the language of the app; undefined while they are not here */
export function stepsOf(l: Lesson): Page[] | undefined {
  if (!l.pages) return l.steps ?? [];
  const id = teacherId.value,
    y = years.value[yearOf(id, l)],
    own = libraries.value.find((z) => z.id === id)?.languages[0] === lang.value,
    say = own ? undefined : (y?.speech?.[lang.value] ?? y?.speech?.en),
    find = (k: string) => (say && Object.hasOwn(say, k) ? say[k] : undefined);
  return y && (y.lessons[l.id] ?? []).map((p) => pageIn(p, (s) => find(`${l.id}|${s}`) ?? find(s) ?? s));
}
/** With nothing else to do, the years that are not here are brought to be kept, so that a lesson opens without a connection */
let stocking = false;
async function stock(id: string) {
  const c = await box(id),
    line = (navigator as { connection?: { saveData?: boolean } }).connection;
  if (!c || stocking || line?.saveData) return;
  stocking = true;
  try {
    for (const f of Object.keys(kept.value[id]?.files ?? {}).filter((x) => x.startsWith('lessons-'))) {
      await new Promise((ok) => setTimeout(ok, 4000));
      await file(id, f);
    }
  } catch {
    // another day
  } finally {
    stocking = false;
  }
}
/** The instrument that can be turned, for whoever asks for it; undefined if there is none */
export const solidOf = (id: string) =>
  kept.value[id]?.files['model.glb']
    ? async () => {
        const b = await file(id, 'model.glb'),
          v = new DataView(b),
          long = v.getUint32(12, true),
          j = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 20, long))) as Record<string, unknown[]>;
        // Everything has to be inside: it is not to go and fetch anything
        if ([...(j.buffers ?? []), ...(j.images ?? [])].some((x) => 'uri' in (x as object)))
          throw new Refused('model.glb: something of it is outside');
        return b;
      }
    : undefined;
/** Throws away the drawings of before */
async function clear(id: string, revision: string) {
  const c = await box(id);
  for (const r of (await c?.keys()) ?? [])
    if (r.url.includes('/teacher/') && !r.url.endsWith(`?v=${revision}`)) await c!.delete(r);
}
/** Addresses of the drawings of each one, once they are here */
const looks = reactive<Record<string, Record<string, string>>>({}),
  dressing = new Map<string, Promise<void>>(),
  seen = new Set<string>();
export const look = (id: string, picture: string): string | undefined => looks[id]?.[picture];
async function drawing(id: string, f: string) {
  const b = await file(id, f),
    [w, h] = webpSize(b);
  if (Math.max(w, h) > TUTOR.wide) throw new Refused(`${f}: too big`);
  const url = URL.createObjectURL(new Blob([b], { type: 'image/webp' })),
    i = new Image();
  i.src = url;
  await i.decode().catch(() => {});
  return [f.slice(0, -5), url] as const;
}
/** Brings only the picture of their instrument, for a list: whoever has no class with them does not need the rest */
export async function show(id: string): Promise<void> {
  if (seen.has(id) || dressing.has(id) || !kept.value[id]?.files['instrument.webp']) return;
  seen.add(id);
  try {
    const [k, url] = await drawing(id, 'instrument.webp');
    if (looks[id]?.[k]) URL.revokeObjectURL(url);
    else looks[id] = { ...looks[id], [k]: url };
  } catch {
    seen.delete(id); // without a connection it will be another time
  }
}
/** Brings all of their drawings, decoded: a mouth that had to be fetched would come late */
export function dress(id: string): Promise<void> {
  const k = kept.value[id];
  if (!k) return Promise.resolve();
  let p = dressing.get(id);
  if (!p) {
    const all = Object.keys(k.files).filter((f) => f.endsWith('.webp')),
      one = (f: string) => drawing(id, f);
    p = (async () => {
      // The face and the instrument first, which are what is seen of somebody one does not know yet
      const first = all.filter((f) => /^(face|instrument)\./.test(f));
      looks[id] = Object.fromEntries(await Promise.all(first.map(one)));
      const rest = await Promise.all(all.filter((f) => !first.includes(f)).map(one));
      looks[id] = { ...looks[id], ...Object.fromEntries(rest) };
      if (id === teacherId.value && mine.value) void stock(id);
    })();
    dressing.set(id, p);
    p.catch(() => dressing.delete(id)); // without a connection it will be another time
  }
  return p.catch(() => {});
}
function undress(id: string) {
  for (const url of Object.values(looks[id] ?? {})) URL.revokeObjectURL(url);
  delete looks[id];
  dressing.delete(id);
  seen.delete(id);
}
/** Whose notes the guide would play with, without opening them */
export const voiceOf = () => {
  const x = teacher.value;
  return x?.instrument.tones ? `${x.id}/${kept.value[x.id]?.revision}` : null;
};
/** The notes with which the guide plays, in the instrument at hand, or those with which it phrases; null if it has none, or if they cannot be
 *  brought now */
async function brought<T>(says: T | undefined, f: 'voice.mp3' | 'line.mp3') {
  const id = teacher.value?.id;
  if (!id || !says) return null;
  try {
    const data = await file(id, f),
      s = mp3Seconds(data);
    return s && s <= 61 ? { id: `${id}/${kept.value[id].revision}`, says, data } : null;
  } catch {
    return null;
  }
}
export const voiceNotes = () => brought(teacher.value?.instrument.tones, 'voice.mp3');
export const lineNotes = () => brought(teacher.value?.instrument.line, 'line.mp3');
/** Whether the guide of the one at hand can phrase */
export const phrases = () => !!teacher.value?.instrument.line;
/** and whether it trembles: a melodica does not */
export const trembles = () => !!teacher.value?.instrument.line?.vibrato.length;
/** Whether a library says that somebody teaches with it, and they are not here as they are now. Ours has somebody since the end of 2026: if it
 *  does not say so, what is here is from before. */
export const lacking = (l: Library) =>
  l.teacher?.revision !== kept.value[l.id]?.revision || (l.id === OURS_ID && !l.teacher);
/** Its library is removed */
export async function forget(id: string) {
  const { [id]: _, ...rest } = kept.value;
  kept.value = rest;
  undress(id);
  await (await db()).delete('kv', key(id));
}
