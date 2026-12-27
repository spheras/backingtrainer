<script setup lang="ts">
import { computed } from 'vue';
import { NOTES } from '../audio/pitch';
import { CLEF, FLAT, SHARP } from './glyphs';
/** One note on the staff. `midi`: as it is written */
const p = defineProps<{ midi: number }>();
const name = computed(() => NOTES[p.midi % 12]);
/** Lines and spaces down from the top line, which is the high F */
const row = computed(() => {
  const letter = 'CDEFGAB'.indexOf(name.value[0]),
    octave = Math.floor(p.midi / 12) - 1;
  return 38 - (octave * 7 + letter);
});
const y = computed(() => 390 + row.value * 90),
  /** the short lines for what does not fit in the staff */ ledgers = computed(() => {
    const l: number[] = [];
    for (let r = -2; r >= row.value; r -= 2) l.push(r);
    for (let r = 10; r <= row.value; r += 2) l.push(r);
    return l.map((r) => 390 + r * 90);
  }),
  top = computed(() => Math.min(0, y.value - 260)),
  tall = computed(() => Math.max(1500, y.value + 220) - top.value),
  up = computed(() => row.value > 4);
</script>
<template>
  <svg :viewBox="`0 ${top} 1500 ${tall}`" class="sn" aria-hidden="true">
    <path v-for="k in 5" :key="k" class="line" :d="`M0 ${210 + k * 180}H1500`" />
    <path v-for="l in ledgers" :key="l" class="line" :d="`M900 ${l}H1300`" />
    <path :d="CLEF" transform="translate(90 930) scale(.72 -.72)" />
    <path
      v-if="name[1]"
      :d="name[1] === '♯' ? SHARP : FLAT"
      :transform="`translate(${name[1] === '♯' ? 750 : 770} ${y}) scale(.8 -.8)`"
    />
    <g class="nt">
      <path
        v-if="Math.abs(row - 4) < 9"
        class="stem"
        :d="up ? `M1212 ${y - 20}V${y - 600}` : `M988 ${y + 20}V${y + 600}`"
      />
      <ellipse cx="1100" :cy="y" rx="122" ry="88" :transform="`rotate(-20 1100 ${y})`" />
    </g>
  </svg>
</template>
<style scoped>
.sn {
  display: block;
  height: 130px;
  fill: currentColor;
}
.line {
  stroke: currentColor;
  stroke-width: 15;
  opacity: 0.55;
}
.nt {
  fill: var(--amber);
}
.stem {
  stroke: var(--amber);
  stroke-width: 22;
}
</style>
