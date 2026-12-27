import { rungs } from './ladder';
import { asked } from './state';
import { legible } from './teacher';
import { begun, over, topic, type Chapter } from './theory';
import { climbOf } from './training';

/** What a work has that this student has not learnt to read yet: the topics of the hardest rhythm and of the hardest notes in it. Of whoever has not
 *  begun with theory nothing is known, and nothing is said. */
export const toRead = (id: string): Chapter[] =>
  !begun.value
    ? []
    : (['rhythm', 'reading'] as const).flatMap((l) => {
        const rung = asked.value[id]?.[l] ?? 0,
          about = rungs(l)[rung - 1]?.topic,
          u = about && rung > climbOf(l).at ? topic(about) : undefined;
        return u && !over(u) ? [u] : [];
      });
legible.value = (id) => !toRead(id).length;
