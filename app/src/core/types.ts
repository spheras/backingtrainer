export type Ambience = 'fireflies' | 'stars' | 'snow' | 'petals' | 'bubbles' | 'confetti' | 'sparks' | 'none'

/** What the library needs to know about a piece */
export interface PieceCard {
  id: string; title: string; subtitle: string; composer: string; collection: string
  kids: boolean; level: number; duration: number; bpm: number; keyName: string
  palette: [string, string, string]; ambience: Ambience; instrument: string; range: [number, number]
  contour: number[]; size: number; rev: string; imported?: boolean
}

/** Everything about a piece. Positions are quarter notes from the first bar; `map` turns them into seconds of audio. */
export interface PieceInfo extends PieceCard {
  meter: [number, number]; beat: number; swing: boolean; bars: number; end: number
  map: { q: number[]; t: number[] }
  solo: [number, number, number][]
  band: [string, number, number, number][]
  parts: string[]; fire: number[]; reasons: string[]; about: string; rights: string; credits: string
  hasSolo: boolean
}

export interface Bar { i: number; q: number; end: number; beats: number[]; id: string }
export interface ScoreEvent { q: number; end: number; ids: string[]; rest: boolean }

export type Rating = 'lost' | 'some' | 'clean'
export interface Session {
  id?: number; profile: string; piece: string; title: string; at: number
  /** seconds with music sounding */ seconds: number
  rate: number; from: number; to: number; completed: boolean; solo: boolean; loops: number; rating?: Rating
  /** 0 to 1: written notes that were heard, if the app was listening */ accuracy?: number
}
export interface PieceState {
  key: string; profile: string; piece: string
  rate: number; plays: number; completed: number; seconds: number; last: number
  /** fastest speed finished from start to end, and the fastest one rated clean */ best: number; clean: number
  stars: number; fav: boolean
  /** bar index -> how often it was repeated or stopped at */ heat: Record<number, number>
  loop?: [number, number]
  /** accuracy of the last time it was listened to from start to end */ acc?: number
}
export interface Speaker { id: string; name: string; delay: number | null }
export interface Profile {
  id: string; name: string; kids: boolean; level: number; color: string; created: number
  instrument: string; transpose: number; goal: number
}
export interface Settings {
  zoom: number; /** id of a paper in fx/looks.ts */ paper: string; names: boolean; /** colours of the notes */ hue: 'none' | 'names' | 'height'
  /** id of an effect in fx/index.ts, or 'none' */ fx: string; quality: 'auto' | 'low' | 'mid' | 'high'
  /** what automatic quality ended up with on this device */ detail: number
  /** bars a note waits before the effect takes it */ late: number
  cursor: 'block' | 'glow' | 'line' | 'none'; /** the cursor leaves a tail */ tail: boolean; /** its colour, in fx/looks.ts */ tone: string; fps: boolean
  /** judge the playing with the microphone */ ear: boolean; /** and let the guide sound meanwhile */ guide: boolean
  /** the gestures of the stand have been explained */ shown: boolean
  volBand: number; volSolo: number; volClick: number; click: boolean
  countIn: 0 | 1 | 2; wait: 0 | 3 | 6; loopBreath: boolean; a4: number
  speakers: Speaker[]; speaker: string; keepAwake: boolean
}
