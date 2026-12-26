<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
import { LEVELS } from '../../core/practice';
import type { Past } from '../../core/tutor';
import { picker } from './pick';
/** The level along the time, as steps: it stays until something moves it. The dots are works learnt. */
const p = defineProps<{ steps: Past['steps']; label: string }>();
const sel = defineModel<number>({ required: true });
const from = computed(() => p.steps[0].at),
  /** some air after the last step, so that it can be seen */ long = computed(
    () => Math.max(864e5, Date.now() - from.value) * 1.02,
  ),
  lo = computed(() => Math.max(1, Math.floor(Math.min(...p.steps.map((s) => s.v)) - 0.15))),
  hi = computed(() =>
    Math.min(6, Math.max(lo.value + 2, Math.ceil(Math.max(...p.steps.map((s) => s.v)) + 0.15))),
  ),
  x = (at: number) => ((at - from.value) / long.value) * 100,
  y = (v: number) => 100 - ((v - lo.value) / (hi.value - lo.value)) * 100;
const path = computed(
  () =>
    `M0 ${y(p.steps[0].v)}` +
    p.steps
      .slice(1)
      .map((s) => `H${x(s.at).toFixed(2)}V${y(s.v).toFixed(2)}`)
      .join('') +
    'H100',
);
/** Steps are not evenly spread: what is chosen is the nearest one */
const fine = 200,
  on = picker(
    () => fine,
    () => 0,
    (i) => {
      const at = ((i + 0.5) / fine) * 100;
      let b = 0;
      p.steps.forEach((s, k) => {
        if (Math.abs(x(s.at) - at) < Math.abs(x(p.steps[b].at) - at)) b = k;
      });
      sel.value = b;
    },
  );
function key(e: KeyboardEvent) {
  const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
  if (!d) return;
  e.preventDefault();
  sel.value = Math.min(p.steps.length - 1, Math.max(0, sel.value + d));
}
</script>
<template>
  <div
    class="st"
    role="slider"
    tabindex="0"
    :aria-label="label"
    :aria-valuenow="sel"
    :aria-valuetext="t(LEVELS[Math.min(5, Math.floor(steps[sel]?.v ?? 1))])"
    @pointerdown="on.pointerdown"
    @pointermove="on.pointermove"
    @keydown="key"
  >
    <div
      v-for="k in hi - lo"
      :key="k"
      class="lv"
      :style="{ top: y(lo + k) + '%', height: 100 / (hi - lo) + '%' }"
    >
      <span>{{ t(LEVELS[lo + k - 1]) }}</span>
    </div>
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
      <path :d="path" fill="none" vector-effect="non-scaling-stroke" />
    </svg>
    <template v-for="(s, i) in steps" :key="s.at"
      ><i
        v-if="s.learnt.length || i === sel"
        :class="{ on: i === sel, plain: !s.learnt.length }"
        :style="{ left: x(s.at) + '%', top: y(s.v) + '%' }"
    /></template>
  </div>
</template>
<style scoped>
.st {
  position: relative;
  height: 150px;
  touch-action: pan-y;
  cursor: pointer;
  border-bottom: 1px solid color-mix(in srgb, var(--ink) 25%, #0000);
}
.lv {
  position: absolute;
  inset-inline: 0;
  border-top: 1px solid var(--line);
}
.lv span {
  position: absolute;
  left: 0;
  bottom: 3px;
  font-size: 13.5px;
  color: var(--dim);
}
svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: visible;
}
path {
  stroke: var(--amber);
  stroke-width: 2px;
}
i {
  position: absolute;
  width: 12px;
  height: 12px;
  margin: -6px;
  border-radius: 50%;
  background: var(--amber);
  box-shadow: 0 0 0 2px var(--card);
}
i.plain {
  background: var(--ink);
}
i.on {
  outline: 3px solid var(--ink);
  outline-offset: 2px;
}
</style>
