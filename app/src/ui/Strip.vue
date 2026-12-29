<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import type { Kind, Step } from '../core/lesson';
import { labelOf } from '../core/teacher';
/** The class of today written on a stave: a note for each step, wider the longer it takes. Touching one, it is seen below. */
const p = defineProps<{ steps: Step[]; done: boolean[]; at: number }>();
const emit = defineEmits<{ pick: [i: number] }>();
const HIGH: Record<Kind, number> = { sound: 4, technique: 2, recall: 1, study: 3, work: 0, friend: 2 },
  W = 100;
const notes = computed(() =>
  p.steps.map((s, i) => {
    // The strands of a teacher go up and down, one after another
    const high = s.strand ? 4 - (i % 3) : HIGH[s.kind];
    return { s, x: (i + 0.5) * W, y: 20 + high * 7, up: high > 1 };
  }),
);
const line = computed(() => notes.value.map((n, i) => `${i ? 'L' : 'M'}${n.x} ${n.y}`).join(''));
</script>
<template>
  <div class="strip" :class="{ many: steps.length > 5 }" :style="{ '--n': steps.length }">
    <svg :viewBox="`0 0 ${W * steps.length} 74`" preserveAspectRatio="none" aria-hidden="true">
      <path
        v-for="i in 5"
        :key="i"
        :d="`M0 ${6 + i * 11}H${W * steps.length}`"
        class="l"
        vector-effect="non-scaling-stroke"
      />
      <path :d="line" class="w" vector-effect="non-scaling-stroke" />
    </svg>
    <button
      v-for="(n, i) in notes"
      :key="n.s.kind + (n.s.strand ?? '')"
      :class="{ ok: done[i], on: i === at }"
      :aria-pressed="i === at"
      :aria-label="`${labelOf(n.s)}, ${n.s.minutes} min${done[i] ? ', ' + t('done') : ''}`"
      @click="emit('pick', i)"
    >
      <svg viewBox="0 0 60 74" aria-hidden="true">
        <g class="n" :style="{ transformOrigin: `30px ${n.y}px` }">
          <path :d="n.up ? `M37 ${n.y}V${n.y - 30}` : `M23 ${n.y}V${n.y + 34}`" class="s" />
          <ellipse cx="30" :cy="n.y" rx="9" ry="6.500" :transform="`rotate(-20 30 ${n.y})`" />
        </g>
      </svg>
      <b>{{ labelOf(n.s) }}</b><small class="num">{{ done[i] ? '✓' : `${n.s.minutes} min` }}</small>
    </button>
  </div>
</template>
<style scoped>
.strip {
  position: relative;
  display: grid;
  grid-template-columns: repeat(var(--n), minmax(0, 1fr));
}
.strip > svg {
  position: absolute;
  inset: 0 0 auto;
  width: 100%;
  height: 74px;
}
.l {
  stroke: rgb(var(--ink-rgb) / 24%);
  stroke-width: 1.3;
}
.w {
  stroke: rgb(var(--amber-rgb) / 34%);
  stroke-width: 2;
  stroke-dasharray: 1 7;
  stroke-linecap: round;
  fill: none;
}
button {
  position: relative;
  display: grid;
  justify-items: center;
  min-width: 0;
  padding-bottom: 8px;
  color: var(--dim);
}
button svg {
  width: 60px;
  height: 74px;
}
ellipse {
  fill: var(--bg2);
  stroke: currentcolor;
  stroke-width: 3;
}
.s {
  stroke: currentcolor;
  stroke-width: 3;
  stroke-linecap: round;
}
.n {
  transition: transform 0.35s var(--ease);
}
b {
  font-size: 15px;
  font-weight: 600;
}
small {
  font-size: 14px;
}
.ok {
  color: var(--leaf);
}
.ok ellipse {
  fill: currentcolor;
}
.on {
  color: var(--ink);
}
.on .n {
  color: var(--flame);
  transform: scale(1.4);
}
.on.ok .n {
  color: var(--leaf);
}
.on ellipse {
  fill: currentcolor;
}
@media (max-width: 380px) {
  b {
    font-size: 14px;
  }
}
@media (max-width: 460px) {
  .many b {
    font-size: 12px;
  }
}
</style>
