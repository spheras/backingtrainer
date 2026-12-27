<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { days, weekday } from '../core/teacher';
import { dayNo } from '../core/tutor';
/** The week written on a stave: a bar for each day, a note where there is a class and a rest where there is none. It climbs as the week goes on. */
const now = dayNo(Date.now());
const list = computed(() => {
  let n = 0;
  return days.value.map((d) => {
    const y = d.is === 'rest' ? 0 : 69 - Math.min(5, n++) * 7.6;
    return { ...d, y, up: y > 45, name: weekday(d.day, 'short').replace('.', ''), today: d.day === now };
  });
});
const says = (d: (typeof list.value)[number]) =>
  `${weekday(d.day)}: ${d.is === 'held' ? t('class given') : d.is === 'class' ? t('class') : t('day off')}`;
</script>
<template>
  <div class="wk">
    <svg class="ln" viewBox="0 0 100 92" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 15.5H100M0 30.7H100M0 46H100M0 61.2H100M0 76.500H100" vector-effect="non-scaling-stroke" />
    </svg>
    <div
      v-for="d in list"
      :key="d.day"
      class="d"
      :class="{ ok: d.is === 'held', td: d.today, off: d.is === 'rest' }"
      :aria-label="says(d)"
      role="img"
    >
      <svg viewBox="0 0 60 92" aria-hidden="true">
        <rect v-if="d.is === 'rest'" x="21" y="30.700" width="18" height="8" />
        <template v-else>
          <path :d="d.up ? `M37 ${d.y}V${d.y - 32}` : `M23 ${d.y}V${d.y + 32}`" />
          <ellipse cx="30" :cy="d.y" rx="8.500" ry="6.200" :transform="`rotate(-20 30 ${d.y})`" />
        </template>
      </svg>
      <span>{{ d.name }}</span>
    </div>
  </div>
</template>
<style scoped>
.wk {
  position: relative;
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  height: 124px;
}
svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 92px;
}
.ln path {
  stroke: rgb(var(--ink-rgb) / 26%);
  stroke-width: 1.4;
}
.d {
  position: relative;
  height: 62px;
  margin-top: 15px;
  border-right: 1.5px solid rgb(var(--ink-rgb) / 28%);
  color: rgb(var(--ink-rgb) / 82%);
  text-align: center;
}
.d:first-of-type {
  border-left: 1.5px solid rgb(var(--ink-rgb) / 28%);
}
.d:last-child {
  border-right: 4px double rgb(var(--ink-rgb) / 45%);
}
.d svg {
  top: -15px;
}
.d path {
  stroke: currentColor;
  stroke-width: 3;
}
ellipse,
rect {
  fill: currentColor;
}
span {
  position: absolute;
  inset: 80px 0 auto;
  font-size: 15px;
  font-weight: 600;
}
.off {
  color: rgb(var(--ink-rgb) / 48%);
}
.ok {
  color: var(--leaf);
}
.td {
  background: rgb(var(--coral-rgb) / 15%);
  box-shadow: 0 0 0 2.5px var(--coral);
  border-radius: 4px;
  border-color: #0000;
}
.td:not(.ok) {
  color: var(--flame);
}
</style>
