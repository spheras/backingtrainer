export type Ambience = 'fireflies' | 'stars' | 'snow' | 'petals' | 'bubbles' | 'confetti' | 'sparks' | 'none';

/** What the library needs to know about a piece */
export interface PieceCard {
  id: string;
  title: string;
  subtitle: string;
  composer: string;
  collection: string;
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
  contour: number[];
  size: number;
  /** mark of the recording and the score */ rev: string;
  /** mark of its page (piece.json) */ words?: string;
  imported?: boolean;
  /** a score for one: nobody plays along */ alone?: boolean;
  /** an exercise that the app writes itself (core/drills.ts) */ made?: boolean;
  /** two voices and no recording: one is for the player, the other is played on the spot */ duo?: boolean;
  /** in the language in use */ about?: string;
  /** when that is not English: how it is called in English */ en?: string;
  /** id of the library it comes from (core/libraries.ts); none, if it is ours */ library?: string;
  /** its name, as it is shown */ from?: string;
  /** bytes of each of its files */ files?: Record<string, number>;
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
  rating?: Rating;
  /** 0 to 1: written notes that were heard, if the app was listening */ accuracy?: number;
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
}
export interface Profile {
  id: string;
  name: string;
  kids: boolean;
  level: number;
  color: string;
  created: number;
  instrument: string;
  transpose: number;
  goal: number;
}
export interface Settings {
  /** 'auto': the one of the browser */ lang: 'auto' | 'es' | 'en';
  /** the library shows the whole catalogue, in this order (core/catalog.ts) */ whole: boolean;
  /** the library shows the exercises; the one that was last on the bench */ drills: boolean;
  bench: string;
  /** tonic and fifth under the exercises */ drone: boolean;
  volDrone: number;
  sort: string;
  reverse: boolean;
  zoom: number;
  /** id of a paper in fx/looks.ts */ paper: string;
  names: boolean;
  /** only the name of the note that sounds */ nameNow: boolean;
  /** what the player wrote on the scores can be seen */ marks: boolean;
  /** colours of the notes */ hue: 'none' | 'names' | 'height';
  /** id of an effect in fx/index.ts, or 'none' */ fx: string;
  quality: 'auto' | 'low' | 'mid' | 'high';
  /** what automatic quality ended up with on this device */ detail: number;
  /** bars a note waits before the effect takes it */ late: number;
  cursor: 'frame' | 'block' | 'glow' | 'line' | 'none';
  /** the ones that glide leave a tail */ tail: boolean;
  /** its colour, in fx/looks.ts */ tone: string;
  /** the note that sounds takes that colour */ lit: boolean;
  fps: boolean;
  /** which defaults these settings have known, to bring the looks up to date once */ look: number;
  /** judge the playing with the microphone */ ear: boolean;
  /** the gestures of the stand have been explained */ shown: boolean;
  volBand: number;
  volSolo: number;
  volClick: number;
  click: boolean;
  countIn: 0 | 1 | 2;
  wait: 0 | 3 | 6;
  loopBreath: boolean;
  a4: number;
  speakers: Speaker[];
  speaker: string;
  keepAwake: boolean;
  /** the advice to install the app: how many times it was put off, and until when */ invite: {
    no: number;
    until: number;
  };
}
