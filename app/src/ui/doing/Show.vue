<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
import type { Hands, Page } from '../../core/teachers';
import { sounds } from '../../core/fingers';
import { finger } from '../../core/notes';
import Board from '../Board.vue';
import Icon from '../Icon.vue';
import { nearHands } from './near';
import { noteOf, useTool } from '../tool';
import { tones } from '../tones';
/** Only to be looked at: the instrument, and the hands on it. It sounds when it is touched. */
const p = defineProps<{ of: NonNullable<Page['show']>; hands?: Hands }>();
const tool = useTool(),
  play = tones(),
  press = computed(() => (p.of.off ? [] : (p.of.press ?? []))),
  half = computed(() => (p.of.off ? [] : (p.of.half ?? []))),
  note = computed(() => sounds(tool.value.positions, { press: press.value, half: half.value })[0]?.midi);
function tap(id: string) {
  const n = noteOf(tool.value, id);
  if (n !== undefined) void play.touch(n);
}
</script>
<template>
  <div class="dg">
    <Board
      :press="press"
      :half="half"
      :hands="hands ?? true"
      :near="nearHands(hands, press)"
      :call="finger"
      touch
      @tap="tap"
    />
    <button v-if="note !== undefined" class="btn soft mid1" @click="play.touch(note)">
      <Icon name="volume" />{{ t('Hear it') }}
    </button>
  </div>
</template>
