<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { told } from '../core/notes';
import { instrument, type Position } from '../core/teachers';
import Board from './Board.vue';
/** The instrument, with the fingers of a note on it. The drawing and the position come from the library of the teacher. */
const p = defineProps<{ of: Position }>();
const board = computed(() => instrument.value.board),
  hands = computed(() => told(p.of));
</script>
<template>
  <div v-if="board" class="fg" :class="{ tall: board.size[1] > board.size[0] }">
    <Board :press="of.press" :half="of.half" />
    <div v-if="hands.length" class="hs1">
      <p v-for="h in hands" :key="h.hand" :class="h.hand">
        <b>{{ h.hand === 'left' ? t('Left hand') : t('Right hand') }}</b> <span>{{ h.says }}</span>
      </p>
    </div>
  </div>
</template>
<style scoped>
.fg {
  display: grid;
  gap: 6px;
}
.bd {
  margin-bottom: 6px;
}
.hs1 {
  display: grid;
  gap: 6px;
}
/* What is tall goes beside the words, and not on top of them */
.tall {
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: 18px;
  max-width: 420px;
  margin-inline: auto;
}
.tall .bd {
  margin: 0;
}
.tall :deep(svg) {
  width: auto;
  height: min(38vh, 380px);
}
.tall .hs1 {
  gap: 18px;
}
.tall p {
  grid-template-columns: 1.1em 1fr;
}
.tall p span {
  grid-column: 2;
}
p {
  display: grid;
  grid-template-columns: 1.1em auto 1fr;
  gap: 0 8px;
  align-items: baseline;
  font-size: 16px;
  line-height: 1.35;
}
p::before {
  content: '';
  align-self: center;
  width: 0.8em;
  height: 0.8em;
  border-radius: 50%;
  background: var(--amber);
}
p.right::before {
  background: var(--coral);
}
</style>
