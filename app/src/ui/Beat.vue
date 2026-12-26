<script setup lang="ts">
import { computed } from 'vue';
import type { PieceCard } from '../core/types';
/** “♩. = 72”, as at the head of a score. The note is drawn: hardly any tablet has a font with a minim. */
const p = defineProps<{ of: Pick<PieceCard, 'bpm' | 'beat'>; rate?: number }>();
const beat = computed(() => p.of.beat || 1),
  n = computed(() => Math.round((p.of.bpm * (p.rate ?? 1)) / beat.value));
</script>
<template>
  <span class="beat num"
    ><svg viewBox="0 0 15 22" aria-hidden="true">
      <ellipse
        cx="5"
        cy="18"
        rx="4.1"
        ry="2.9"
        transform="rotate(-22 5 18)"
        :fill="beat >= 2 ? 'none' : 'currentColor'"
        stroke="currentColor"
        stroke-width="1.5"
      />
      <path d="M9.2 17V2" stroke="currentColor" stroke-width="1.5" />
      <path v-if="beat < 1" d="M9.2 2c.4 4 5 4.6 3.6 10-.4-3-1.9-4-3.6-4.6z" fill="currentColor" />
      <circle
        v-if="(beat % 1 === 0.5 && beat > 1) || beat === 3"
        cx="13"
        cy="18.5"
        r="1.5"
        fill="currentColor"
      /></svg
    >= {{ n }}</span
  >
</template>
<style scoped>
.beat {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  white-space: nowrap;
}
svg {
  height: 1.15em;
  width: auto;
  flex: none;
}
</style>
