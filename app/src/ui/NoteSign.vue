<script setup lang="ts">
/** The note that lasts a beat, drawn: hardly any tablet has a font with a minim. Or the silence of a quaver or a crotchet (`rest`). */
defineProps<{ /** in quarters */ of: number; rest?: boolean }>();
</script>
<template>
  <svg v-if="rest" class="ns" viewBox="0 0 15 22" aria-hidden="true">
    <path
      v-if="of >= 1"
      d="M5 2l5 6.2L7.4 12l4.4 5.4c-3.4-1.6-5.6-.1-3.2 3.6-5-2-4.6-6.4-.6-6L4.2 10.8 7 7.2z"
      fill="currentColor"
    />
    <template v-else>
      <circle cx="4.4" cy="7" r="2.3" fill="currentColor" />
      <path d="M4 9c3.4.8 5.8-1 7.4-3.6L7.4 19" fill="none" stroke="currentColor" stroke-width="1.5" />
    </template>
    <circle v-if="of === 1.5 || of === 0.75" cx="13.4" cy="10" r="1.5" fill="currentColor" />
  </svg>
  <svg v-else class="ns" viewBox="0 0 15 22" aria-hidden="true">
    <ellipse
      cx="5"
      cy="18"
      rx="4.1"
      ry="2.9"
      transform="rotate(-22 5 18)"
      :fill="of >= 2 ? 'none' : 'currentColor'"
      stroke="currentColor"
      stroke-width="1.5"
    />
    <path v-if="of < 4" d="M9.2 17V2" stroke="currentColor" stroke-width="1.5" />
    <path v-if="of < 1" d="M9.2 2c.4 4 5 4.6 3.6 10-.4-3-1.9-4-3.6-4.6z" fill="currentColor" />
    <circle
      v-if="(of % 1 === 0.5 && of > 1) || of === 3 || of === 6"
      cx="13"
      cy="18.5"
      r="1.5"
      fill="currentColor"
    />
  </svg>
</template>
<style scoped>
.ns {
  height: 1.2em;
  flex: none;
}
</style>
