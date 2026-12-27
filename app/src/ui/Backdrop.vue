<script setup lang="ts">
/** What is behind a conversation: a light, and a stave that crosses it with its notes. All of it moves slowly, and only by transforms. */
const W = 1200,
  wave = (x: number) => 230 + 70 * Math.sin((x / W) * Math.PI * 2);
const lines = [-2, -1, 0, 1, 2].map((k) => {
  let d = '';
  for (let x = 0; x <= W * 2; x += 20) d += `${d ? 'L' : 'M'}${x} ${(wave(x) + k * 15).toFixed(1)}`;
  return d;
});
/** Twice the same, so that going back to the beginning is not seen */
const notes = [0, 1].flatMap((turn) =>
  (
    [
      [90, 1],
      [260, -1],
      [395, 0],
      [560, 2],
      [720, -0.5],
      [905, 1.5],
      [1090, 0.5],
    ] as const
  ).map(([x, k]) => ({ x: x + turn * W, y: wave(x) + k * 15, big: x % 4 === 0 })),
);
</script>
<template>
  <div class="bk" aria-hidden="true">
    <svg :viewBox="`0 0 ${W * 2} 460`" preserveAspectRatio="xMinYMid slice">
      <path v-for="(d, i) in lines" :key="i" :d="d" />
      <g v-for="(n, i) in notes" :key="i" :transform="`translate(${n.x} ${n.y})`" :class="{ big: n.big }">
        <ellipse rx="11" ry="8" transform="rotate(-20)" />
        <rect x="7.600" y="-52" width="3" height="50" />
      </g>
    </svg>
  </div>
</template>
<style scoped>
.bk {
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
  background: radial-gradient(80vmax 58vmax at 50% 22%, var(--glow) 0%, var(--dusk) 40%, var(--bg-0) 80%);
}
svg {
  position: absolute;
  left: 0;
  top: -4vh;
  width: max(200%, 1500px);
  height: 62vh;
}
path {
  fill: none;
  stroke: var(--ink);
  stroke-opacity: 0.13;
  stroke-width: 1.6;
}
g {
  fill: var(--ink);
  opacity: 0.2;
}
g.big {
  fill: var(--amber);
  opacity: 0.42;
}
@media (prefers-reduced-motion: no-preference) {
  svg {
    animation: go 90s linear infinite;
  }
}
@keyframes go {
  to {
    transform: translateX(-50%);
  }
}
</style>
