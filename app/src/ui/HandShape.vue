<script setup lang="ts">
import type { Hand } from '../core/hands';
/** A drawn hand, inside another drawing. The fingers that press are coloured, amber the left hand and coral the right one, as on the instrument; the
 *  others wait, lifted a little. */
defineProps<{
  of: Hand;
  /** only what goes behind the instrument, or what goes before it */ layer?: 'under' | 'over';
  /** nothing is written on them */ blank?: boolean;
  /** the one that waves */ wave?: number;
  /** those that can be touched */ touch?: boolean;
  /** the ones that are said to be wrong */ no?: number[];
  /** open on the table: nothing is lifted */ flat?: boolean;
}>();
defineEmits<{ tap: [finger: number] }>();
</script>
<template>
  <g class="hd" :class="of.side">
    <template v-if="layer !== 'under'">
      <path class="cuff" :d="of.sleeve" />
      <path class="palm" :d="of.palm" :stroke-width="of.unit * 0.11" />
    </template>
    <template v-for="(f, k) in of.fingers" :key="k">
      <g
        v-if="!layer || (layer === 'under') === f.under"
        :transform="`translate(${f.x} ${f.y}) rotate(${f.turn})`"
        :class="{ on: f.on, wave: wave === k, no: no?.includes(k), touch }"
        @pointerdown="touch && $emit('tap', k)"
      >
        <g class="mv" :style="{ '--off': f.on || flat ? '0px' : `${of.unit * 0.34}px` }">
          <rect
            class="skin"
            :x="-f.wide / 2"
            :y="-f.long - f.wide * 0.42"
            :width="f.wide"
            :height="f.long + f.wide * (k ? 0.9 : 0.6)"
            :rx="f.wide / 2"
            :stroke-width="of.unit * 0.055"
          />
          <circle class="tip" :cy="-f.long" :r="f.wide * 0.4" :stroke-width="of.unit * 0.04" />
          <text
            v-if="f.text && !blank"
            :transform="`translate(0 ${-f.long}) rotate(${-f.turn})`"
            :font-size="f.wide * 0.62"
            dy=".35em"
          >
            {{ f.text }}
          </text>
        </g>
      </g>
    </template>
    <!-- once more, over the roots of the fingers: that way they grow out of it -->
    <path v-if="layer !== 'under'" class="flesh" :d="of.palm" />
  </g>
</template>
<style scoped>
.flesh {
  fill: #fff1dc;
}
.skin,
.palm {
  fill: #fff1dc;
  stroke: #6b4a2f;
}
.palm {
  stroke-linejoin: round;
}
.cuff {
  fill: #ffb02e;
}
.right .cuff {
  fill: #ff7a59;
}
.tip {
  fill: #fff;
  stroke: #d9b48c;
}
.on .tip {
  fill: #ffb02e;
  stroke: #8a4f04;
}
.right .on .tip {
  fill: #ff7a59;
  stroke: #8a2a12;
}
.no .tip {
  fill: #d9d2c6;
}
text {
  fill: #2a1c10;
  font-family: var(--display);
  font-weight: 800;
  text-anchor: middle;
  pointer-events: none;
}
.mv {
  transform: translateY(var(--off));
  transition: transform 0.16s var(--ease);
}
.touch {
  cursor: pointer;
}
.wave .mv {
  animation: wv 0.9s ease-in-out;
}
@keyframes wv {
  25%,
  75% {
    transform: rotate(-9deg);
  }
  50% {
    transform: rotate(9deg);
  }
}
@media (prefers-reduced-motion: reduce) {
  .mv {
    transition: none;
  }
  .wave .mv {
    animation: none;
  }
}
</style>
