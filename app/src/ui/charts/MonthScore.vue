<script setup lang="ts">
import { computed } from 'vue';
import { lang, t } from '../../core/i18n';
import type { Day } from '../../core/stats';
import Figure from './Figure.vue';
/** A month as a page of music: a line for each week, a bar for each day. The longer the practice, the longer the note; a day without playing is a rest, which is music too. */
defineProps<{ weeks: Day[][]; say: (min: number) => string }>();
const sel = defineModel<string>();
const names = computed(() =>
  Array.from({ length: 7 }, (_, i) =>
    new Date(2024, 0, 1 + i).toLocaleDateString(lang.value, { weekday: 'narrow' }),
  ),
);
const full = (d: Date) =>
  d.toLocaleDateString(lang.value, { weekday: 'long', day: 'numeric', month: 'long' });
</script>
<template>
  <div class="ms">
    <div class="names" aria-hidden="true">
      <span v-for="(n, i) in names" :key="i">{{ n }}</span>
    </div>
    <div v-for="(w, i) in weeks" :key="i" class="week">
      <template v-for="d in w" :key="d.key"
        ><span v-if="d.out" class="day out" />
        <button
          v-else
          class="day"
          :class="{ on: d.key === sel, idle: !d.minutes }"
          :aria-pressed="d.key === sel"
          :aria-label="`${full(d.date)}: ${d.minutes ? say(d.minutes) : t('no music')}`"
          @click="sel = d.key"
        >
          <Figure :name="d.figure" /><span class="num">{{ d.date.getDate() }}</span>
        </button></template
      >
    </div>
  </div>
</template>
<style scoped>
.names,
.week {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
}
.names {
  text-align: center;
  font-size: 14px;
  color: var(--dim);
  margin-bottom: 2px;
}
.week {
  position: relative;
  margin-bottom: 6px;
}
/* The five lines, from one side to the other, with a line between bars */
.week::before {
  content: '';
  position: absolute;
  inset: 13px 0 auto;
  height: 25px;
  background: repeating-linear-gradient(color-mix(in srgb, var(--ink) 26%, #0000) 0 1px, #0000 1px 6px);
}
.day {
  position: relative;
  display: grid;
  justify-items: center;
  height: 64px;
  align-content: start;
  border-radius: 10px;
}
.day::after {
  content: '';
  position: absolute;
  right: 0;
  top: 13px;
  height: 25px;
  border-right: 1px solid color-mix(in srgb, var(--ink) 26%, #0000);
}
.day .num {
  font-size: 13.5px;
  line-height: 14px;
  color: var(--dim);
}
.day.on {
  background: color-mix(in srgb, var(--amber) 20%, #0000);
}
.day.on .num {
  color: var(--ink);
  font-weight: 700;
}
.idle :deep(svg) {
  opacity: 0.5;
}
</style>
