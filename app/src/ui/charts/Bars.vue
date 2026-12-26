<script setup lang="ts">
import { computed } from 'vue';
import { guide } from '../../core/stats';
import { picker } from './pick';
/** Time, in up to a dozen bars. The chosen one is explained below by whoever puts the chart, always in the same place. */
const p = defineProps<{
  items: { key: string; value: number; name: string; short: string }[];
  say: (v: number) => string;
  /** a line to reach, with its name */ goal?: number;
  goalName?: string;
  label: string;
}>();
const sel = defineModel<number>({ required: true });
const top = computed(() => Math.max(5, p.goal ?? 0, ...p.items.map((x) => x.value))),
  line = computed(() => p.goal || guide(top.value)),
  scale = computed(() => top.value * 1.16),
  on = picker(
    () => p.items.length,
    () => sel.value,
    (i) => (sel.value = i),
  );
</script>
<template>
  <div
    class="bars"
    tabindex="0"
    role="slider"
    :aria-label="label"
    :aria-valuemin="0"
    :aria-valuemax="items.length - 1"
    :aria-valuenow="sel"
    :aria-valuetext="items[sel] && `${items[sel].name}: ${say(items[sel].value)}`"
    @pointerdown="on.pointerdown"
    @pointermove="on.pointermove"
    @keydown="on.keydown"
  >
    <p class="to num" :class="{ goal }"><i />{{ goal ? `${goalName} · ${say(goal)}` : say(line) }}</p>
    <div class="plot">
      <div class="ref" :class="{ goal }" :style="{ bottom: (line / scale) * 100 + '%' }" />
      <div v-for="(x, i) in items" :key="x.key" class="col" :class="{ on: i === sel }">
        <i :style="{ height: x.value ? Math.max(1.5, (x.value / scale) * 100) + '%' : '0' }" />
      </div>
    </div>
    <div class="ax">
      <span v-for="(x, i) in items" :key="x.key" class="num" :class="{ on: i === sel }">{{ x.short }}</span>
    </div>
  </div>
</template>
<style scoped>
.bars {
  touch-action: pan-y;
  cursor: pointer;
  border-radius: 10px;
}
.plot {
  position: relative;
  display: flex;
  height: 150px;
  border-bottom: 1px solid color-mix(in srgb, var(--ink) 25%, #0000);
}
.col {
  flex: 1;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  border-radius: 8px 8px 0 0;
}
.col.on {
  background: color-mix(in srgb, var(--ink) 6%, #0000);
}
.col i {
  width: min(24px, calc(100% - 4px));
  border-radius: 4px 4px 0 0;
  background: var(--teal);
  opacity: 0.5;
  transition:
    height 0.35s var(--ease),
    opacity 0.15s;
}
.col.on i {
  opacity: 1;
}
.ref {
  position: absolute;
  inset-inline: 0;
  border-top: 1px solid color-mix(in srgb, var(--ink) 30%, #0000);
  pointer-events: none;
}
.ref.goal {
  border-top: 1.5px dashed var(--dim);
  z-index: 1;
}
/* What the line is, over the chart, where no bar can cover it */
.to {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  font-size: 14px;
  color: var(--dim);
}
.to i {
  width: 22px;
  border-top: 1px solid var(--dim);
}
.to.goal i {
  border-top: 1.5px dashed var(--dim);
}
.ax {
  display: flex;
  margin-top: 6px;
}
.ax span {
  flex: 1;
  text-align: center;
  font-size: 14px;
  color: var(--dim);
  white-space: nowrap;
}
.ax .on {
  color: var(--ink);
  font-weight: 600;
}
</style>
