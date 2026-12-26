<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import { LEVELS } from '../core/practice';
import type { Unit } from '../core/course';
import { before, course, over, progressOf, unit } from '../core/teacher';
import Level from './Level.vue';
/** The whole course as a stave that winds down the page: a note for each unit, and where one is */
const emit = defineEmits<{ pick: [u: Unit] }>();
const STEP = 96,
  HEAD = 74,
  W = 340,
  el = ref<HTMLElement>();
const sway = (y: number) => 78 + 40 * Math.sin(y / 118);
const all = computed(() => {
  let y = 10,
    level = 0;
  const heads: { level: number; y: number }[] = [];
  const units = course.value.map((u) => {
    if (u.level !== level) {
      level = u.level;
      heads.push({ level, y });
      y += HEAD;
    }
    const at = y + STEP / 2;
    y += STEP;
    return { u, y: at, x: sway(at), done: over(u), now: unit.value?.id === u.id, known: before(u) };
  });
  return { heads, units, tall: y + 10 };
});
/** Five lines that go together, drawn with a point every few pixels */
const lines = computed(() =>
  [-2, -1, 0, 1, 2].map((k) => {
    let d = '';
    for (let y = 0; y <= all.value.tall; y += 12) {
      const lean = (40 / 118) * Math.cos(y / 118),
        n = Math.hypot(1, lean);
      d += `${d ? 'L' : 'M'}${(sway(y) + (k * 9) / n).toFixed(1)} ${(y - (k * 9 * lean) / n).toFixed(1)}`;
    }
    return d;
  }),
);
onMounted(() => el.value?.querySelector('.now')?.scrollIntoView({ block: 'center' }));
</script>
<template>
  <div ref="el" class="road" :style="{ height: all.tall + 'px' }">
    <svg :width="W" :height="all.tall" aria-hidden="true">
      <path v-for="(d, i) in lines" :key="i" :d="d" />
    </svg>
    <h3 v-for="h in all.heads" :key="h.level" :style="{ top: h.y + 16 + 'px' }">
      <Level :n="h.level" />{{ t(LEVELS[h.level]) }}
    </h3>
    <button
      v-for="x in all.units"
      :key="x.u.id"
      :class="{ ok: x.done || x.known, now: x.now }"
      :aria-current="x.now ? 'step' : undefined"
      :style="{ top: x.y - 40 + 'px', paddingLeft: x.x + 40 + 'px' }"
      @click="emit('pick', x.u)"
    >
      <svg class="n" width="64" height="80" :style="{ left: x.x - 32 + 'px' }" aria-hidden="true">
        <path d="M43 40V6" />
        <ellipse cx="32" cy="42" rx="13" ry="9.500" transform="rotate(-20 32 42)" />
        <path v-if="x.done" class="ck" d="M26.500 42l4 4 7-8" /></svg
      ><b>{{ t(x.u.title) }}</b
      ><small v-if="x.now">{{ t('You are here') }} · {{ Math.round(progressOf(x.u).part * 100) }} %</small>
    </button>
  </div>
</template>
<style scoped>
.road {
  position: relative;
  overflow: hidden;
}
.road > svg {
  position: absolute;
  inset: 0;
}
.road > svg path {
  fill: none;
  stroke: rgb(var(--ink-rgb) / 22%);
  stroke-width: 1.4;
}
h3 {
  position: absolute;
  right: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 17px;
  color: var(--amber);
  background: var(--bg2);
  padding: 8px 4px 8px 14px;
  border-radius: 12px;
}
button {
  position: absolute;
  left: 0;
  width: 100%;
  height: 80px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  text-align: left;
  color: var(--dim);
}
b {
  font: 600 18px/1.15 var(--display);
}
small {
  color: var(--coral);
  font-size: 15px;
  font-weight: 600;
}
.n {
  position: absolute;
  top: 0;
}
.n path {
  stroke: currentcolor;
  stroke-width: 4;
  stroke-linecap: round;
  fill: none;
}
.n ellipse {
  fill: var(--bg2);
  stroke: currentcolor;
  stroke-width: 4;
}
.ok .n {
  color: var(--teal);
}
.ok ellipse {
  fill: currentcolor;
}
.n .ck {
  stroke: var(--bg2);
  stroke-width: 3;
}
.now {
  color: var(--ink);
}
.now .n {
  color: var(--coral);
}
.now ellipse {
  fill: currentcolor;
}
</style>
