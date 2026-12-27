<script setup lang="ts">
import { computed } from 'vue';
import { FINGERS, numberOf, type Side } from '../core/hands';
import { t } from '../core/i18n';
import { useTool } from './tool';
/** Real hands holding the instrument, with a mark on the tip of each finger: full, the one that goes down; a ring, the one that waits. The picture
 *  and the places come from the library of the teacher (`instrument.grip`). */
const p = defineProps<{
  press: string[];
  half?: string[];
  /** the ones to be touched now */ lit?: string[];
}>();
const tool = useTool(),
  grip = computed(() => tool.value.instrument.grip!),
  view = computed(() => grip.value.view ?? [0, 0, ...grip.value.size]),
  r = computed(() => Math.max(view.value[2], view.value[3]) * 0.037);
const tips = computed(() =>
  (['left', 'right'] as Side[]).flatMap((side) =>
    FINGERS.flatMap((finger, k) => {
      const at = grip.value.tips[side]?.[finger],
        mine = (tool.value.instrument.board?.parts ?? []).filter(
          (x) => x.hand === side && x.finger === finger,
        ),
        is = (l?: string[]) => mine.some((x) => l?.includes(x.id));
      if (!at || !mine.length) return [];
      return {
        id: side + finger,
        side,
        at,
        on: is(p.press),
        half: is(p.half),
        lit: is(p.lit),
        behind: finger === 'thumb' && !!grip.value.behind?.includes(side),
        text: numberOf(side, k, tool.value.instrument.numbers),
      };
    }),
  ),
);
/** Which hand is which, in the order in which they are seen: from the front, the left one is not always at the left */
const sides = computed(() => {
  const mid = (s: Side) => {
    const l = tips.value.filter((x) => x.side === s);
    return l.reduce((a, x) => a + x.at[0], 0) / l.length;
  };
  return (['left', 'right'] as Side[])
    .filter((s) => tips.value.some((x) => x.side === s))
    .sort((a, b) => mid(a) - mid(b));
});
</script>
<template>
  <div v-if="tool.grip" class="gr" :style="{ '--of': view[2] / view[3] }">
    <p>
      <span v-for="s in sides" :key="s" :class="s">{{
        s === 'left' ? t('Left hand') : t('Right hand')
      }}</span>
    </p>
    <svg class="gp" :viewBox="view.join(' ')" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <image :href="tool.grip" :width="grip.size[0]" :height="grip.size[1]" />
      <g
        v-for="f in tips"
        :key="f.id"
        :class="[f.side, { on: f.on, half: f.half, lit: f.lit, behind: f.behind }]"
        :transform="`translate(${f.at[0]} ${f.at[1]})`"
      >
        <circle :r="f.on || f.half ? r : r * 0.8" :stroke-width="r * 0.17" />
        <text v-if="f.text" :font-size="r * 1.15" :y="r * 0.41">{{ f.text }}</text>
      </g>
    </svg>
  </div>
</template>
<style scoped>
.gr {
  display: grid;
  justify-items: center;
  gap: 6px;
  min-width: 0;
}
.gp {
  display: block;
  width: min(100%, calc(var(--h) * var(--of)));
  aspect-ratio: var(--of);
  border-radius: 14px;
}
p {
  display: flex;
  justify-content: space-around;
  width: min(100%, calc(var(--h) * var(--of)));
  color: var(--dim);
  font-size: 15px;
  font-weight: 600;
}
span::before {
  content: '';
  display: inline-block;
  width: 0.75em;
  height: 0.75em;
  margin-right: 7px;
  border-radius: 50%;
  background: var(--c);
}
g,
span {
  --c: #ffb02e;
  --h2: #a37026;
}
.right {
  --c: #ff7a59;
  --h2: #9b5042;
}
circle {
  fill: #0c202766;
  stroke: #fffc;
  transition: r 0.16s var(--ease);
}
.on circle {
  fill: var(--c);
  stroke: #fff;
}
.half circle {
  fill: var(--h2);
  stroke: var(--c);
}
/* It is on the other side of the tube */
.behind circle {
  stroke-dasharray: 9 6;
}
text {
  fill: #fff;
  font-family: var(--display);
  font-weight: 700;
  text-anchor: middle;
}
.on text {
  fill: #2a0f07;
}
.lit circle {
  stroke: var(--c);
  stroke-width: 9;
  animation: lit 1.5s ease-in-out infinite;
}
@keyframes lit {
  50% {
    stroke-opacity: 0.45;
  }
}
@media (prefers-reduced-motion: reduce) {
  .lit circle {
    animation: none;
  }
}
</style>
