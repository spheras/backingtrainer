import { computed, inject, type ComputedRef, type InjectionKey } from 'vue';
import { kind } from '../core/notes';
import { instrument, look, solidOf, teacher, type Instrument, type Position } from '../core/teachers';
import { KEYBOARD } from '../core/keyboard';

/** The instrument that a page is about: that of the teacher, or the drawn keyboard of the academy, for whoever has none in their hands */
export interface Tool {
  instrument: Instrument;
  /** the picture under its parts */ picture?: string;
  /** the one with the hands that hold it */ grip?: string;
  /** brings the one that can be turned */ solid?: () => Promise<ArrayBuffer>;
  positions: Position[];
}
const OF: InjectionKey<ComputedRef<Tool>> = Symbol('tool');
const theirs = computed<Tool>(() => ({
  instrument: instrument.value,
  picture: teacher.value ? look(teacher.value.id, 'board') : undefined,
  grip:
    teacher.value && instrument.value.grip
      ? look(teacher.value.id, instrument.value.grip.picture)
      : undefined,
  solid: teacher.value ? solidOf(teacher.value.id) : undefined,
  positions: (instrument.value.positions ?? []).filter((p) => !p.kind || p.kind === kind.value),
}));
export const keyboard = computed<Tool>(() => ({
  instrument: KEYBOARD,
  positions: KEYBOARD.positions!,
}));
export const TOOL = OF;
export const useTool = () => inject(OF, theirs);
export const placesOf = (t: Tool, midi: number) => t.positions.filter((p) => p.notes.includes(midi));
/** The note of a key, where one key is one note */
export const noteOf = (t: Tool, part: string) =>
  t.positions.find((p) => p.press.length === 1 && p.press[0] === part && !p.half?.length)?.notes[0];
