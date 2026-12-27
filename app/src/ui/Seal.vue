<script setup lang="ts">
/** The seal of an exam: hollow until it is passed, and with a wreath if nothing was wrong */
defineProps<{ grade: number | ''; state: 'none' | 'tried' | 'passed' | 'honours' }>();
const edge = Array.from({ length: 97 }, (_, i) => {
    const a = (i / 96) * 2 * Math.PI,
      r = 25 + 1.3 * Math.cos(a * 16);
    return `${(32 + r * Math.sin(a)).toFixed(2)} ${(32 - r * Math.cos(a)).toFixed(2)}`;
  }).join('L'),
  leaves = [-1, 1].flatMap((s) =>
    Array.from({ length: 6 }, (_, i) => {
      const a = Math.PI - 0.3 - i * 0.36;
      return {
        x: 32 + s * 28.5 * Math.sin(a),
        y: 32 - 28.5 * Math.cos(a),
        r: (s * (a + 0.6) * 180) / Math.PI,
      };
    }),
  );
</script>
<template>
  <svg viewBox="0 0 64 64" class="se" :class="state" aria-hidden="true">
    <path :d="`M${edge}Z`" />
    <circle v-if="state === 'passed' || state === 'honours'" cx="32" cy="32" r="20.5" />
    <g v-if="state === 'honours'">
      <ellipse
        v-for="(l, i) in leaves"
        :key="i"
        :cx="l.x"
        :cy="l.y"
        rx="2.4"
        ry="5.6"
        :transform="`rotate(${l.r} ${l.x} ${l.y})`"
      />
    </g>
    <text x="32" y="41">{{ grade }}</text>
  </svg>
</template>
<style scoped>
.se {
  display: block;
  width: 56px;
  height: 56px;
  overflow: visible;
}
path {
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  opacity: 0.45;
}
text {
  fill: currentColor;
  font: 800 26px var(--display);
  text-anchor: middle;
}
.tried path {
  stroke: var(--amber);
  opacity: 1;
  stroke-dasharray: 5 4;
}
.passed path,
.honours path {
  fill: #e0ad45;
  stroke: none;
  opacity: 1;
}
circle {
  fill: none;
  stroke: #fff4cf;
  stroke-width: 1.4;
}
.passed text,
.honours text {
  fill: #3d2706;
}
ellipse {
  fill: var(--teal);
  stroke: var(--bg);
  stroke-width: 1;
}
</style>
