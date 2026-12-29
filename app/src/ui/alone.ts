import { engine } from '../audio/engine';
import { go } from '../core/nav';
import { patchState } from '../core/state';
import { pace } from '../core/teacher';

/** To the stand with something that is not of the class of today, at the speed at which it goes */
export function playAlone(piece: string) {
  void engine().unlock();
  void patchState(piece, { rate: pace(piece) });
  void go({ piece, stand: true, lesson: false, loop: null, suite: false, flowing: false });
}
