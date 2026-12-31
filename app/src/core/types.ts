import type { Scores } from './hero';
import type { Results } from './exam';
import type { Skill, Traits } from './skills';

export type Ambience = 'fireflies' | 'stars' | 'snow' | 'petals' | 'bubbles' | 'confetti' | 'sparks' | 'none';

/** What the library needs to know about a piece */
/** Which one of the versions of a work it is (core/versions.ts) */
export type Version = 'easy' | 'short' | 'main' | 'whole';

export interface PieceCard {
  id: string;
  title: string;
  subtitle: string;
  composer: string;
  collection: string;
  /** of counterpoint: how its voices go together (`FORMS` in core/filter.ts) */ forms?: string[];
  kids: boolean;
  level: number;
  duration: number;
  /** quarters a minute */ bpm: number;
  /** quarters in each tick of the metronome */ beat?: number;
  keyName: string;
  palette: [string, string, string];
  ambience: Ambience;
  instrument: string;
  range: [number, number];
  /** of a duet, the range of each voice: only the one being played has to fit in the instrument */ voices?: [
    number,
    number,
  ][];
  contour: number[];
  size: number;
  /** mark of the recording and the score */ rev: string;
  /** mark of its page (piece.json) */ words?: string;
  imported?: boolean;
  /** a score for one: nobody plays along */ alone?: boolean;
  /** an exercise that the app writes itself (core/drills.ts) */ made?: boolean;
  /** two voices and no recording: one is for the player, the other is played on the spot */ duo?: boolean;
  /** its accompaniment is written by hand for an orchestra, and not worked out from its chords */ orchestra?: boolean;
  /** it can be played round and round (`round`, in its page) */ rounds?: boolean;
  /** if its work has several, or if it is only a part of it: `of` is the same in all of them */ version?: {
    of: string;
    kind: Version;
  };
  /** in the language in use */ about?: string;
  /** when that is not English: how it is called in English */ en?: string;
  /** and the same, its title and its subtitle apart */ was?: [title: string, subtitle: string];
  /** id of the library it comes from (core/libraries.ts); none, if it is ours */ library?: string;
  /** its name, as it is shown */ from?: string;
  /** bytes of each of its files */ files?: Record<string, number>;
  /** what its score asks for, if its library has measured it */ traits?: Traits;
  /** a work in several movements, which are pieces themselves (core/works.ts) */ moves?: PieceCard[];
}

/** Everything about a piece. Positions are quarter notes from the first bar; `map` turns them into seconds of audio. */
export interface PieceInfo extends PieceCard {
  meter: [number, number];
  beat: number;
  swing: boolean;
  bars: number;
  end: number;
  map: { q: number[]; t: number[] };
  /** semitones that it goes up for the instrument at hand: `solo` and the rest are so already, and the score is not */ up?: number;
  /** quarter, length, midi and how strongly the guide plays it */ solo: [
    q: number,
    d: number,
    midi: number,
    v?: number,
  ][];
  /** the other voice of a duet */ second?: [q: number, d: number, midi: number, v?: number][];
  /** each voice as it is played, if it is not note for note: ornaments, staccatos and breaths */ played?: [
    q: number,
    d: number,
    midi: number,
    v?: number,
  ][][];
  band: [string, number, number, number][];
  /** it can be played round and round: when the quarter `to` arrives it goes back to the first one instead of going to the end. The way back is recorded
   *  after the piece: its second `at` is the second 0, and from the quarter `until` on, the piece itself sounds again */ round?: {
    to: number;
    until: number;
    at: number;
    /** whose is what comes after the last round: of our arrangement, or of the work itself */ coda?:
      'ours' | 'work';
  };
  parts: string[];
  fire: number[];
  reasons: string[];
  about: string;
  rights: string;
  credits: string;
  /** SPDX code, in those of a library */ licence?: string;
  /** page where the music was found */ source?: string;
  hasSolo: boolean;
}

export interface Bar {
  i: number;
  q: number;
  end: number;
  beats: number[];
  id: string;
}
export interface ScoreEvent {
  q: number;
  end: number;
  ids: string[];
  rest: boolean;
}

export type Rating = 'lost' | 'some' | 'clean';
/** What the microphone made of one time through, in a couple of hundred bytes. It is never certain: whoever uses it has to allow for its mistakes. */
export interface Hearing {
  ok: number;
  wrong: number;
  missing: number;
  doubt: number;
  /** of the notes that put each side to the test: right ones, and judged ones */ by?: Partial<
    Record<Skill, [ok: number, judged: number]>
  >;
  /** bar index -> mistakes heard */ bad?: Record<number, number>;
  /** the bars where each side went wrong. Without it, it was heard before 2026-12-27, when the ear could take the band for the player */ at?: Partial<
    Record<Skill, number[]>
  >;
  /** bars where nothing could be told */ dim?: number[];
  /** seconds: against the band, and how much the notes vary around the player's own usual */ lean?:
    number | null;
  spread?: number | null;
  /** midi -> how far from in tune, and how many notes say so */ cents?: Record<
    number,
    [median: number, n: number]
  >;
}
/** One time through the whole or through a passage */
export interface Take {
  rate: number;
  /** bar indexes */ from: number;
  to: number;
  whole: boolean;
  at: number;
  /** laps alike in a row, if more than one */ n?: number;
  heard?: Hearing;
}
/** The parts of a day of practice; the tutor proposes `work` and `friend` (something learnt) */
export type Slot = 'warm' | 'work' | 'passage' | 'friend';
export interface Session {
  id?: number;
  profile: string;
  piece: string;
  title: string;
  at: number;
  /** seconds with music sounding */ seconds: number;
  rate: number;
  from: number;
  to: number;
  completed: boolean;
  solo: boolean;
  loops: number;
  /** with the score following: bar index -> times one went back from it */ back?: Record<number, number>;
  rating?: Rating;
  /** 0 to 1: written notes that were heard, if the app was listening */ accuracy?: number;
  /* Everything from here on came later: old sessions, and old copies, do not have it */
  /** its name for ever, whatever is changed in it (core/history.ts) */ uid?: string;
  takes?: Take[];
  /** the tutor had proposed it */ slot?: Slot;
  note?: string;
  /** written by hand: music without the app */ manual?: boolean;
  /** somebody else was playing: not for the tutor */ skip?: boolean;
  /** nobody has said that it was played, and not only listened to: it counts for nothing until then */ unsure?: boolean;
  /** when it was last changed by hand */ edited?: number;
  /** whose student one was, if it was not the first teacher there was (core/teachers.ts) */ teacher?: string;
}
/** “Too easy” is +0.5 and “too hard”, −0.5; `to` is a level said in the profile */
export type Nudge = { at: number; by: number } | { at: number; to: number };
export interface TutorPrefs {
  off: boolean;
  /** pieces that are not wanted */ no: string[];
  /** put off, and until when */ later: Record<string, number>;
  nudges: Nudge[];
  /** the level said the first time, if another one was said later */ began?: number;
  /** the minutes of a class */ minutes?: number;
  /** the days of the week on which one can, from Monday (0), and how this week goes (core/week.ts) */ days?: number[];
  week?: import('./week').Week;
  /** at what time, and whether the app itself reminds of it (core/remind.ts) */ remind?: {
    at?: string;
    app?: boolean;
  };
  /** the class of a day: it does not change under whoever is doing it */ today?: Today;
  /** where the course began, the units passed by hand, and the work chosen for the class */ course?: {
    from: string;
    known: string[];
    work?: string;
  };
  /** false: nothing of Maestro Tutti in this class */ theory?: boolean;
  /** exams put off, and until which day */ exams?: Record<string, number>;
  /** the exam of playing that has been begun (core/trial.ts) */ trial?: import('./trial').Trial;
  /** lessons about the instrument that are done, and which kind of it one has */ lessons?: string[];
  kind?: string;
  /** how many notes the echo has got to */ echo?: number;
  /** bars that resisted and are not worth remembering any more, and since which day (core/memory.ts) */ forgot?: Record<
    string,
    number
  >;
  /** the advice on the app already given */ told?: number;
  /** the day the teacher was given off (see dayNo) */ free?: number;
  /** homework */ tasks?: import('./lesson').Task[];
  /** what goes on beside the course: the step of each thread, and the goals of these weeks (core/growth.ts) */ growth?: import('./growth').Growth;
  /** the class of a child, and the stickers of all of them */ child?: import('./child').Plan;
  stickers?: string[];
  /** the same with other teachers, for when one goes back to them */ others?: Record<string, TutorPrefs>;
}
/** What was prepared for a day (see core/lesson.ts) */
export interface Today {
  day: number;
  unit: string | null;
  steps: import('./lesson').Step[];
  /** the ones passed over */ skip: string[];
  /** what goes before them: homework of another day (its pieces), and lessons about the instrument */ tasks?: string[];
  lessons?: string[];
  /** minutes with Maestro Tutti */ theory?: number;
  /** the homework for the next day has been given */ given?: boolean;
}
export interface PieceState {
  key: string;
  profile: string;
  piece: string;
  rate: number;
  plays: number;
  completed: number;
  seconds: number;
  last: number;
  /** fastest speed finished from start to end, and the fastest one rated clean */ best: number;
  clean: number;
  stars: number;
  fav: boolean;
  /** the voice of a duet that was chosen */ part?: 1 | 2;
  /** bar index -> how often it was repeated or stopped at */ heat: Record<number, number>;
  loop?: [number, number];
  /** accuracy of the last time it was listened to from start to end */ acc?: number;
  /** the score follows the player here, and nothing sounds */ follow?: boolean;
  /** quarters in each click of the metronome, if it is not the usual one */ click?: number;
}
/** Where a mark hangs: the quarter where the note starts and how it sounds (0: a rest) */
export interface Hook {
  q: number;
  midi: number;
}
export type MarkKind = 'breath' | 'finger' | 'ring' | 'sign' | 'dynamic' | 'look' | 'text' | 'star';
export type Lead = 'graphite' | 'blue' | 'green' | 'violet';
/** Something the player wrote on the score. It hangs from a note, never from a place on the page. */
export interface Mark {
  id: string;
  kind: MarkKind;
  at: Hook;
  /** the breath, the sign, the dynamic, the fingering or the words */ text?: string;
  color: Lead;
  /** last change: the newest wins when two copies meet */ when: number;
  /** the score changed under it, and nobody has looked at it since */ check?: boolean;
}
/** A mark that was rubbed out, so that an old copy does not bring it back */
export interface Gone {
  id: string;
  when: number;
  gone: true;
}
/** The marks of one person on one voice of one piece */
export interface MarkSheet {
  /** profile/piece/part/layer */ key: string;
  profile: string;
  piece: string;
  part: 1 | 2;
  /** 'own'; one day, also the ones a teacher sends */ layer: string;
  /** the notes it was written on: quarter and how they sound */ basis: [q: number, midi: number][];
  marks: (Mark | Gone)[];
  last: number;
}
export interface Speaker {
  id: string;
  name: string;
  delay: number | null;
  /** set by whoever heard it */ byEar?: boolean;
  /** it has been said that it may not be right */ doubted?: boolean;
  /** of the device: its delay is its own, and not that of a speaker that was not named */ own?: boolean;
}
export interface Profile {
  id: string;
  name: string;
  kids: boolean;
  level: number;
  color: string;
  created: number;
  /** the library of the teacher; until there was a choice, nothing was said */ teacher?: string;
  instrument: string;
  transpose: number;
  goal: number;
  /* What came later */
  /** exams passed, or only tried: “rhythm.2” (core/exam.ts) */ exams?: Results;
  /** the steps of the medals that are won, and when: “works.5” (core/medals.ts) */ prizes?: Record<
    string,
    number
  >;
  /** the best of each game (core/games.ts) */ games?: Scores;
  /** what is known of reading and theory (core/theory.ts) */ academy?: import('./studied').Studied;
  /** the name for the certificates, if it is not the same */ fullName?: string;
}
export interface Settings {
  /** 'auto': the one of the browser */ lang: 'auto' | 'es' | 'en';
  /** other instruments whose works are shown too, if they can be played on the one at hand */ beyond: string[];
  /** the library shows the whole catalogue, in this order (core/catalog.ts) */ whole: boolean;
  /** the library shows the exercises; the one that was last on the bench */ drills: boolean;
  bench: string;
  /** tonic and fifth under the exercises */ drone: boolean;
  volDrone: number;
  sort: string;
  reverse: boolean;
  zoom: number;
  /** the background of the app (core/themes.ts) */ theme:
    'night' | 'walnut' | 'plum' | 'coal' | 'green' | 'cream' | 'gramophone' | 'vinyl' | 'cassette' | 'arcade';
  /** id of a paper in fx/looks.ts */ paper: string;
  names: boolean;
  /** only the name of the note that sounds */ nameNow: boolean;
  /** what the player wrote on the scores can be seen */ marks: boolean;
  /** colours of the notes */ hue: 'none' | 'names' | 'height';
  /** id of an effect in fx/index.ts, or 'none' */ fx: string;
  quality: 'auto' | 'low' | 'mid' | 'high';
  /** what automatic quality ended up with on this device */ detail: number;
  /** bars a note waits before the effect takes it */ late: number;
  cursor: 'frame' | 'measure' | 'block' | 'glow' | 'line' | 'none';
  /** the ones that glide leave a tail */ tail: boolean;
  /** its colour, in fx/looks.ts */ tone: string;
  /** the note that sounds takes that colour */ lit: boolean;
  /** in the score in the wind: what moves by itself, and the noise of the paper */ breeze: boolean;
  rustle: boolean;
  /** in the rain of notes: the theatre around the road, and the score over it */ theatre: boolean;
  /** the theatre goes by, or stands still, which is much less work */ hall: 'auto' | 'moving' | 'still';
  /** the step on which it had to stay on this device (ui/rain/hall.ts) */ rung: number;
  /** and each note that is hit, on a stave under the keys */ stave: boolean;
  /** the phone shakes a little with each note that is hit */ buzz: boolean;
  /** in the circles of rhythm: a hand that goes round, and the slices */ needle: boolean;
  slices: boolean;
  /** what a rhythm is struck on (ui/drums.ts) */ drum: 'drum' | 'tambourine';
  /** and it sounds */ struck: boolean;
  /** on the drum, the length of each note counts too, and not only where it begins */ lengths: boolean;
  /** the music and the hall when a game is over */ applause: boolean;
  roll: boolean;
  fps: boolean;
  /** which defaults these settings have known, to bring the looks up to date once */ look: number;
  /** judge the playing with the microphone */ ear: boolean;
  /** each take can be saved to a file, to improve the ear */ lab: boolean;
  /** the instrument that can be touched: it sounds, and its keys have their names */ fingersSound: boolean;
  fingersNames: boolean;
  /** the instrument is seen in three dimensions, if its teacher has brought it */ solid: boolean;
  /** and with hands that hold it */ solidHands: boolean;
  /** the gestures of the stand have been explained */ shown: boolean;
  /** and these of its buttons */ told: string[];
  /** whoever teaches children says it aloud too */ tell: boolean;
  /** and how the score follows the player */ led: boolean;
  /** links to read about a work and to hear it, outside the app */ further: boolean;
  /** the guide plays slurs, tongue and accents as the score says, and with vibrato */ phrasing: boolean;
  vibrato: boolean;
  /** of all that the app plays */ volAll: number;
  volBand: number;
  volSolo: number;
  volClick: number;
  click: boolean;
  countIn: 0 | 1 | 2;
  wait: 0 | 3 | 6;
  loopBreath: boolean;
  /** seconds that the microphone of this device takes, once it is known (core/latency.ts) */ micTakes:
    number | null;
  a4: number;
  speakers: Speaker[];
  speaker: string;
  keepAwake: boolean;
  /** the teacher speaks aloud, with the voice of the device */ speak: boolean;
  /** the advice to install the app: how many times it was put off, and until when */ invite: {
    no: number;
    until: number;
    /** the page that advises it was seen */ told?: boolean;
  };
}
