<script setup lang="ts">
import { computed } from 'vue';
/** The note that lasts a beat, drawn: hardly any tablet has a font with a minim. Or the silence of a quaver or a crotchet (`rest`). */
const p = defineProps<{ /** in quarters; ⅓ and ⅔ are of a triplet */ of: number; rest?: boolean }>();
const three = computed(() => [1, 2].some((x) => Math.abs(p.of * 3 - x) < 0.01)),
  d = computed(() => (three.value ? p.of * 1.5 : p.of));
</script>
<template>
  <svg v-if="rest" class="ns" viewBox="0 0 15 22" aria-hidden="true">
    <template v-if="d >= 2">
      <path d="M1 11h13" stroke="currentColor" stroke-width="1.2" />
      <rect x="3.5" :y="d >= 4 ? 11 : 7" width="8" height="4" fill="currentColor" />
    </template>
    <path
      v-else-if="d >= 1"
      d="M5 2l5 6.2L7.4 12l4.4 5.4c-3.4-1.6-5.6-.1-3.2 3.6-5-2-4.6-6.4-.6-6L4.2 10.8 7 7.2z"
      fill="currentColor"
    />
    <template v-else>
      <circle cx="4.4" cy="7" r="2.3" fill="currentColor" />
      <path d="M4 9c3.4.8 5.8-1 7.4-3.6L7.4 19" fill="none" stroke="currentColor" stroke-width="1.5" />
      <template v-if="d < 0.5">
        <circle cx="3" cy="12" r="2.1" fill="currentColor" />
        <path d="M3 13.8c3 .7 4.8-.7 6-2.4" fill="none" stroke="currentColor" stroke-width="1.4" />
      </template>
    </template>
    <circle
      v-if="d === 1.5 || d === 0.75 || d === 3"
      cx="13.4"
      :cy="d === 3 ? 8 : 10"
      r="1.5"
      fill="currentColor"
    />
  </svg>
  <svg v-else class="ns" viewBox="0 0 15 22" aria-hidden="true">
    <ellipse
      cx="5"
      cy="18"
      rx="4.1"
      ry="2.9"
      transform="rotate(-22 5 18)"
      :fill="d >= 2 ? 'none' : 'currentColor'"
      stroke="currentColor"
      stroke-width="1.5"
    />
    <path v-if="d < 4" d="M9.2 17V2" stroke="currentColor" stroke-width="1.5" />
    <path v-if="d < 1" d="M9.2 2c.4 4 5 4.6 3.6 10-.4-3-1.9-4-3.6-4.6z" fill="currentColor" />
    <path v-if="d < 0.5" d="M9.2 6.4c.4 4 5 4.6 3.6 10-.4-3-1.9-4-3.6-4.6z" fill="currentColor" />
    <circle v-if="[0.375, 0.75, 1.5, 3, 6].includes(d)" cx="13" cy="18.5" r="1.5" fill="currentColor" />
    <text v-if="three" x="1" y="8" font-size="8" font-weight="700" fill="currentColor">3</text>
  </svg>
</template>
<style scoped>
.ns {
  height: 1.2em;
  flex: none;
}
</style>
