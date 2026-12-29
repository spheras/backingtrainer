<script setup lang="ts">
import { computed } from 'vue';
import picture from '../assets/hand/open.webp';
import { numberOf, type Side } from '../core/hands';
import { t } from '../core/i18n';
import { useTool } from './tool';
/** A hand on the table, as one sees one's own, whose fingers can be touched. The picture is of the left one, and the right one is its reflection. */
const p = defineProps<{ side: Side; blank?: boolean; touch?: boolean; wave?: number; no?: number[] }>();
const emit = defineEmits<{ tap: [finger: number] }>();
const W = 1229,
  H = 1873,
  /** where the sleeve ends */ END = 1770,
  /** each finger, from the thumb: the middle of its nail, and where it is born */ FINGERS = [
    [1176, 762, 900, 1080],
    [871, 167, 745, 760],
    [558, 62, 560, 740],
    [301, 177, 400, 780],
    [39, 447, 240, 850],
  ];
const NAMES = ['thumb', 'index finger', 'middle finger', 'ring finger', 'little finger'],
  tool = useTool(),
  x = (n: number) => (p.side === 'left' ? n : W - n),
  fingers = computed(() =>
    FINGERS.map(([a, b, c, d], k) => ({
      x: x(a),
      y: b,
      line: `M${x(a)} ${b}L${x(c)} ${d}`,
      text: numberOf(p.side, k, tool.value.instrument.numbers),
    })),
  ),
  say = (k: number) => [t(NAMES[k]), fingers.value[k].text].join(' ');
</script>
<template>
  <div class="oh">
    <svg
      :viewBox="`-30 -40 ${W + 60} ${END + 40}`"
      :aria-label="side === 'left' ? t('Left hand') : t('Right hand')"
      role="img"
    >
      <g :transform="side === 'left' ? undefined : `translate(${W}) scale(-1 1)`" :class="side">
        <image :href="picture" :width="W" :height="H" />
        <path
          class="cuff"
          d="M236 1552Q480 1626 744 1560Q762 1568 756 1600L728 1900H170L214 1586Q218 1556 236 1552Z"
        />
      </g>
      <g
        v-for="(f, k) in fingers"
        :key="k"
        :class="{ touch, wave: wave === k, no: no?.includes(k) }"
        @pointerdown="touch && emit('tap', k)"
      >
        <path class="zone" :d="f.line" />
        <g class="mv" :style="{ transformOrigin: `${f.x}px ${f.y}px` }">
          <circle class="tip" :cx="f.x" :cy="f.y" r="62" />
          <text v-if="f.text && !blank" :x="f.x" :y="f.y" dy=".35em">{{ f.text }}</text>
        </g>
      </g>
    </svg>
    <!-- The same, for whoever does not use a pointer -->
    <div v-if="touch" class="alt">
      <button v-for="k in 5" :key="k" @click="emit('tap', k - 1)">{{ say(k - 1) }}</button>
    </div>
  </div>
</template>
<style scoped>
.oh {
  position: relative;
}
svg {
  display: block;
  width: 100%;
  height: min(46vh, 420px);
  touch-action: manipulation;
}
.cuff {
  fill: #ffb02e;
  stroke: #4a2c1a;
  stroke-width: 9;
}
.right .cuff {
  fill: #ff7a59;
}
.zone {
  fill: none;
  stroke: transparent;
  stroke-width: 210;
  stroke-linecap: round;
}
.tip {
  fill: #fff;
  stroke: #4a2c1a;
  stroke-width: 8;
  transition: fill 0.15s;
}
.no .tip {
  fill: #cfc8bd;
}
.wave .tip {
  fill: var(--teal);
}
text {
  fill: #2a1c10;
  font: 800 84px var(--display);
  text-anchor: middle;
  pointer-events: none;
}
.touch {
  cursor: pointer;
}
.wave .mv {
  animation: here 0.9s var(--ease);
}
@keyframes here {
  40% {
    transform: scale(1.5);
  }
}
.alt {
  position: absolute;
  inset: auto 0 0;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
  opacity: 0;
  pointer-events: none;
}
.alt:focus-within {
  opacity: 1;
}
.alt button {
  min-height: 40px;
  padding: 4px 12px;
  border-radius: 14px;
  background: var(--card2);
}
@media (prefers-reduced-motion: reduce) {
  .wave .mv {
    animation: none;
  }
}
</style>
