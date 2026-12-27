<script setup lang="ts">
/** The note that lasts a beat, drawn: hardly any tablet has a font with a minim */
defineProps<{ /** in quarters */ of: number }>();
</script>
<template>
  <svg class="ns" viewBox="0 0 15 22" aria-hidden="true">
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
