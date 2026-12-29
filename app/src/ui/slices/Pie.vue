<script setup lang="ts">
import { computed } from 'vue';
import type { Figure } from '../../core/slices';
/** A beat as a circle: it begins at the top and goes round as a clock does, and each note has a slice as large as it is long */
const p = defineProps<{
  of: Figure;
  /** what became of each note, this time */ how?: string[];
  plain?: boolean;
}>();
const R = 94,
  at = (b: number) => {
    const a = (b - 0.25) * 2 * Math.PI;
    return `${(100 + R * Math.cos(a)).toFixed(2)} ${(100 + R * Math.sin(a)).toFixed(2)}`;
  },
  slices = computed(() => {
    let from = 0;
    return p.of.cuts.map((d) => {
      const a = from;
      from += d;
      return d === 1
        ? `M100 6 A${R} ${R} 0 1 1 99.99 6Z`
        : `M100 100 L${at(a)} A${R} ${R} 0 ${d > 0.5 ? 1 : 0} 1 ${at(from)}Z`;
    });
  });
</script>
<template>
  <svg class="pie" viewBox="0 0 200 200" aria-hidden="true" :style="{ '--c': of.colour }">
    <circle class="edge" cx="100" cy="104" r="96" />
    <circle class="base" cx="100" cy="100" r="96" />
    <template v-if="!plain">
      <path v-for="(d, i) in slices" :key="i" :d="d" class="sl" :class="how?.[i]" />
    </template>
    <circle v-else cx="100" cy="100" :r="R" class="sl" />
    <path class="shine" d="M22 82 A81 81 0 0 1 150 38 A104 104 0 0 0 22 82Z" />
  </svg>
</template>
<style scoped>
.pie {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}
.edge {
  fill: #0007;
}
.base {
  fill: #10131c;
}
.sl {
  fill: var(--c);
  stroke: #10131c;
  stroke-width: 5;
  stroke-linejoin: round;
  transform-origin: 100px 100px;
}
/* One that was struck is lit, and gives a little; it comes back with the next beat */
.sl.exact,
.sl.good {
  fill: #fff6dc;
  animation: give 0.2s ease-out;
}
.sl.good {
  fill: #c9f5e8;
}
.sl.no {
  opacity: 0.35;
}
.shine {
  fill: #ffffff30;
  pointer-events: none;
}
@keyframes give {
  40% {
    transform: scale(0.93);
  }
}
</style>
