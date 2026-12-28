<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
import type { Hands, Page } from '../../core/teachers';
import { single, sounds } from '../../core/fingers';
import { finger } from '../../core/notes';
import Board from '../Board.vue';
import Icon from '../Icon.vue';
import { nearHands } from './near';
import Todo from './Todo.vue';
import { noteOf, useTool } from '../tool';
import { tones } from '../tones';
/** Only to be looked at: the instrument, and the hands on it. It sounds when it is touched. */
const p = defineProps<{ of: NonNullable<Page['show']>; hands?: Hands }>();
const tool = useTool(),
  play = tones(),
  press = computed(() => (p.of.off ? [] : (p.of.press ?? []))),
  half = computed(() => (p.of.off ? [] : (p.of.half ?? []))),
  notes = computed(() =>
    single(tool.value.positions)
      ? press.value.flatMap((x) => noteOf(tool.value, x) ?? [])
      : sounds(tool.value.positions, { press: press.value, half: half.value })
          .slice(0, 1)
          .map((x) => x.midi),
  );
function tap(id: string) {
  const n = noteOf(tool.value, id);
  if (n !== undefined) void play.touch(n);
}
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        of.off
          ? t('Look at where each hand goes, and put yours in the same place on your instrument.')
          : t('Look at which fingers go down on the drawing, and put yours like that on your instrument.')
      "
    />
    <Board
      :press="press"
      :half="half"
      :hands="hands ?? true"
      :near="nearHands(hands, press)"
      :call="finger"
      touch
      still
      @tap="tap"
    />
    <button v-if="notes.length" class="btn soft mid1" @click="play.touch(...notes)">
      <Icon name="volume" />{{ t('Hear it') }}
    </button>
  </div>
</template>
