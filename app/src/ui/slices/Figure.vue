<script setup lang="ts">
import { computed } from 'vue';
/** The figures of a beat, as they are written, on a card. `how`: what became of each note, this time */
const p = defineProps<{ cuts: number[]; how?: string[] }>();
const TOP = 16,
  LOW = 66,
  heads = computed(() => {
    let x = 16;
    return p.cuts.map((d) => {
      const at = x;
      x += d === 0.75 ? 40 : 29;
      return { x: at, dot: d === 0.75 };
    });
  }),
  wide = computed(
    () => heads.value[heads.value.length - 1].x + (heads.value[heads.value.length - 1].dot ? 32 : 20),
  ),
  /** those that are short enough for a second beam */ short = computed(() =>
    p.cuts.map((d) => Math.abs(d - 0.25) < 1e-6),
  ),
  second = computed(() => {
    const out: [number, number][] = [],
      l = heads.value;
    short.value.forEach((s, i) => {
      if (!s) return;
      if (short.value[i + 1]) out.push([l[i].x, l[i + 1].x]);
      else if (!short.value[i - 1]) out.push(i ? [l[i].x - 13, l[i].x] : [l[i].x, l[i].x + 13]);
    });
    return out;
  }),
  three = computed(() => Math.abs(p.cuts[0] - 1 / 3) < 1e-6);
</script>
<template>
  <svg class="fg" :viewBox="`0 0 ${wide} 82`" aria-hidden="true">
    <text v-if="three" :x="wide / 2 + 5" y="11">3</text>
    <rect
      v-if="cuts.length > 1"
      :x="heads[0].x + 6.2"
      :y="TOP"
      :width="heads[heads.length - 1].x - heads[0].x + 2.6"
      height="8"
    />
    <rect v-for="[a, b] in second" :key="a" :x="a + 6.2" :y="TOP + 12" :width="b - a + 2.6" height="8" />
    <g v-for="(h, i) in heads" :key="i" :class="how?.[i]">
      <rect :x="h.x + 6.2" :y="TOP" width="2.6" :height="LOW - TOP - 1" />
      <ellipse :cx="h.x" :cy="LOW" rx="9.4" ry="6.6" :transform="`rotate(-22 ${h.x} ${LOW})`" />
      <circle v-if="h.dot" :cx="h.x + 16" :cy="LOW - 2" r="3.4" />
    </g>
  </svg>
</template>
<style scoped>
.fg {
  display: block;
  fill: #17130f;
}
text {
  font:
    italic 700 15px Georgia,
    serif;
  text-anchor: middle;
}
.exact {
  fill: #c97700;
}
.good {
  fill: #0f8a74;
}
</style>
