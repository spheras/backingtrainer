export type RGB = [number, number, number]
export const rgb = (h: string): RGB => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255) as RGB

/** A note at the instant it sounds. Everything in CSS pixels from the top left corner of the glass. */
export interface Struck {
  els: SVGElement[]
  /** where the glass starts on the page: elements measure themselves against the page */ left: number; top: number
  /** centre of the note head */ x: number; y: number
  /** seconds it will sound, and seconds it has already been sounding */ life: number; age: number
}
/** The five lines of one system, the ones that can be seen now */
export interface Staff { x0: number; x1: number; y: number[]; th: number }
export interface Look { night: boolean; ink: RGB; palette: [RGB, RGB, RGB] }

/**
 * What the stand asks of an effect. An effect knows nothing about scores, clocks or settings:
 * it is told what happens, and draws on its canvas. To add one: a file here and a line in index.ts.
 */
export interface Effect {
  /** `scale`: canvas pixels per CSS pixel. Called again whenever the quality changes. */
  size(w: number, h: number, scale: number): void
  look(l: Look): void
  note(n: Struck): void
  /** The band has struck a note; 0 to 1 */
  band?(force: number): void
  /** The page has moved this many pixels up under the glass */
  shift?(d: number): void
  staffs?(s: Staff[]): void
  frame(dt: number): void
  /** Nothing left on the glass */
  clear(): void
  dispose(): void
}
export interface EffectInfo {
  id: string; name: string; note: string
  /** The effect takes the written note with it */ eats?: boolean
  /** The effect draws the lines of the staff itself */ staffs?: boolean
  /** null: this device cannot run it */ make(cv: HTMLCanvasElement): Promise<Effect | null>
}
