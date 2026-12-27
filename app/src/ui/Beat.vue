<script setup lang="ts">
import { computed } from 'vue';
import type { PieceCard } from '../core/types';
import NoteSign from './NoteSign.vue';
/** “♩. = 72”, as at the head of a score. */
const p = defineProps<{ of: Pick<PieceCard, 'bpm' | 'beat'>; rate?: number }>();
const beat = computed(() => p.of.beat || 1),
  n = computed(() => Math.round((p.of.bpm * (p.rate ?? 1)) / beat.value));
</script>
<template>
  <span class="beat num"><NoteSign :of="beat" />= {{ n }}</span>
</template>
<style scoped>
.beat {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  white-space: nowrap;
}
</style>
