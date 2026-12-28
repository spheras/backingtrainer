import type { Cut } from './paper';
import type { Room } from './light';

/** A piece of paper at a moment: where it is, how high over what it lies on, and how the air bends it. In pixels of the screen. */
export interface Sheet {
  cut: Cut;
  x: number;
  y: number;
  z: number;
  scale: number;
  rot: number;
  /** turned over along and across, in radians */ pitch: number;
  roll: number;
  /** height of the wave that runs through it, and where it is */ wave: number;
  phase: number;
  /** how far its corners are off the floor */ curl: number;
  /** a part of it with red ink, from 0 to 1 */ lit?: [number, number, number, number];
  alpha: number;
  /** a warm light on it, from 0 to 1: this is the one */ glow: number;
}
/** A flat picture: what is drawn on the folder, a strip of tape, a stroke of pencil */
export interface Decal {
  of: HTMLCanvasElement;
  x: number;
  y: number;
  w: number;
  h: number;
  rot?: number;
  alpha?: number;
  /** how much of it is there, from the left */ upto?: number;
}
export interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}
/** Whoever draws the room: with the graphics card (gl.ts) or, if there is none, on a flat canvas (flat.ts) */
export interface Painter {
  size(w: number, h: number, k: number): void;
  /** the light of the window, already painted, and what it is like */ light(
    sun: HTMLCanvasElement,
    room: Room,
  ): void;
  /** its light does not move, and it needs it only once */ readonly still?: boolean;
  floor(): void;
  board(r: Rect): void;
  sheets(l: Sheet[]): void;
  decal(d: Decal): void;
  /** the picture is finished */ done?(): void;
  /** nothing is seen outside of it until it is called again without any */ clip(r?: Rect): void;
  /** this picture is not needed any more */ drop(c: Cut | HTMLCanvasElement): void;
  /** the memory is given back */ end(): void;
}
export interface Stuff {
  floor: HTMLImageElement;
  cloth: HTMLImageElement;
  paper: HTMLImageElement;
}
