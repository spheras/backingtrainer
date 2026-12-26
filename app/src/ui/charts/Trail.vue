<script setup lang="ts">
import { computed } from 'vue';
import type { Dot } from '../../core/stats';
import { picker } from './pick';
/** The speed of a work, day by day. A full dot was clean; a hollow one, not yet. `small`: without words, for a list. */
const p = defineProps<{ dots: Dot[]; label: string; small?: boolean }>();
const sel = defineModel<number>({ default: -1 });
const lo = computed(() => Math.min(0.5, ...p.dots.map((d) => d.rate)) - 0.08),
  hi = computed(() => Math.max(1.06, ...p.dots.map((d) => d.rate + 0.06))),
  y = (r: number) => 100 - ((r - lo.value) / (hi.value - lo.value)) * 100,
  x = (i: number) => ((i + 0.5) / p.dots.length) * 100,
  path = computed(() =>
    p.dots.map((d, i) => `${i ? 'L' : 'M'}${x(i).toFixed(2)} ${y(d.rate).toFixed(2)}`).join(''),
  ),
  on = picker(
    () => p.dots.length,
    () => sel.value,
    (i) => (sel.value = i),
  );
</script>
<template>
  <div
    class="tr"
    :class="{ small }"
    :role="small ? 'img' : 'slider'"
    :tabindex="small ? undefined : 0"
    :aria-label="label"
    :aria-valuenow="small ? undefined : sel"
    :aria-valuetext="small || !dots[sel] ? undefined : Math.round(dots[sel].rate * 100) + ' %'"
    v-on="small ? {} : on"
  >
    <div class="full" :style="{ top: y(1) + '%' }"><span v-if="!small" class="num">100 %</span></div>
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      <path :d="path" fill="none" vector-effect="non-scaling-stroke" />
    </svg>
    <i
      v-for="(d, i) in dots"
      :key="d.key"
      :class="{ clean: d.clean, on: !small && i === sel }"
      :style="{ left: x(i) + '%', top: y(d.rate) + '%' }"
    />
  </div>
</template>
<style scoped>
.tr {
  position: relative;
  height: 150px;
  touch-action: pan-y;
  cursor: pointer;
  border-radius: 10px;
}
.small {
  height: 34px;
  pointer-events: none;
}
.full {
  position: absolute;
  inset-inline: 0;
  border-top: 1.5px dashed color-mix(in srgb, var(--ink) 34%, #0000);
}
.full span {
  position: absolute;
  left: 0;
  bottom: 2px;
  font-size: 13.5px;
  color: var(--dim);
}
svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
path {
  stroke: var(--amber);
  stroke-width: 2px;
  stroke-linejoin: round;
  opacity: 0.55;
}
i {
  position: absolute;
  width: 12px;
  height: 12px;
  margin: -6px;
  border-radius: 50%;
  background: var(--card);
  border: 2.5px solid var(--amber);
}
i.clean {
  background: var(--amber);
}
.small i {
  width: 8px;
  height: 8px;
  margin: -4px;
  border-width: 2px;
}
i.on {
  outline: 3px solid var(--ink);
  outline-offset: 2px;
}
</style>
