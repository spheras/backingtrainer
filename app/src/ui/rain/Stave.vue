<script setup lang="ts">
import { computed, ref } from 'vue';
import type { Gem, Run } from '../../core/hero';
import { t } from '../../core/i18n';
import { CLEF, FLAT, SHARP } from '../glyphs';
import { heights, type Line } from './line';
import { tint } from './road';
/** A stave under the keys, where nothing ever comes: each note that is hit is written on it, under the finger, in its place and with its colour. One learns where they live without looking for it. */
const p = defineProps<{
  line: Line;
  run: Pick<Run, 'tune' | 'rate'>;
  sec: (q: number) => number;
  /** what is free, in pixels of the page: from the rings to the bottom */ top: number;
  tall: number;
  left: number;
  wide: number;
  /** where each lane is */ at: (lane: number) => number;
  name: (g: Gem) => string;
}>();
/** where each note is, in the units of the engraver, from the first line down */
const where = heights(p.line, p.run.tune, p.sec);
const high = Math.min(0, ...where.values()),
  low = Math.max(720, ...where.values()),
  AIR = 150;
/** pixels of a unit: as large as fits, and no larger than what is read at a glance */
const k = computed(() => Math.min(13 / 180, p.tall / (low - high + 2 * AIR))),
  first = computed(() => (p.tall - (high + low) * k.value) / 2),
  /** if it is too small to be read, it is not there */ fits = computed(() => k.value * 180 >= 5);
interface Mark {
  id: number;
  lane: number;
  x: number;
  y: number;
  tone: string;
  name: string;
  sign: string;
  ledgers: number[];
  long: number;
}
const marks = ref<Mark[]>([]);
let id = 0;
function hit(g: Gem) {
  const y = where.get(g.of ?? g);
  if (y === undefined) return;
  const name = p.name(g),
    ledgers: number[] = [];
  for (let l = -180; l >= y - 1; l -= 180) ledgers.push(l);
  for (let l = 900; l <= y + 1; l += 180) ledgers.push(l);
  marks.value = [
    ...marks.value.filter((m) => m.lane !== g.lane),
    {
      id: ++id,
      lane: g.lane,
      x: p.at(g.lane) - p.left,
      y,
      tone: tint(g.midi),
      name,
      sign: name.includes('♯') ? SHARP : name.includes('♭') ? FLAT : '',
      ledgers,
      long: (g.end - g.at) / p.run.rate,
    },
  ];
}
const gone = (n: number) => (marks.value = marks.value.filter((m) => m.id !== n));
defineExpose({ hit });
</script>
<template>
  <div
    v-if="fits"
    class="stv"
    role="img"
    :aria-label="t('Each note, on the stave')"
    :style="{ left: `${left}px`, top: `${top}px`, width: `${wide}px`, height: `${tall}px` }"
  >
    <svg :width="wide" :height="tall">
      <g :transform="`translate(0 ${first}) scale(${k})`">
        <path v-for="n in 5" :key="n" class="ln" :d="`M0 ${(n - 1) * 180}H${wide / k}`" />
        <path class="cf" :d="CLEF" transform="translate(110 540) scale(.72 -.72)" />
      </g>
    </svg>
    <!-- Each one is a page of its own: what fades inside a drawing is painted again in each picture, with all the rest -->
    <div
      v-for="m in marks"
      :key="m.id"
      class="nt"
      :style="{ left: `${m.x}px`, color: m.tone, animationDuration: `${1.5 + m.long}s` }"
      @animationend.self="gone(m.id)"
    >
      <svg width="1" height="1">
        <g :transform="`translate(0 ${first}) scale(${k})`">
          <path v-for="l in m.ledgers" :key="l" class="ln lg" :d="`M-210 ${l}H210`" />
          <path v-if="m.sign" class="sg" :d="m.sign" :transform="`translate(-370 ${m.y}) scale(.8 -.8)`" />
          <text x="230" :y="m.y + 78">{{ m.name }}</text>
        </g>
      </svg>
      <svg
        class="dr"
        :width="360 * k"
        :height="280 * k"
        viewBox="-180 -140 360 280"
        :style="{ left: `${-180 * k}px`, top: `${first + (m.y - 140) * k}px`, '--from': `${-900 * k}px` }"
      >
        <ellipse cx="0" cy="0" rx="150" ry="100" transform="rotate(-20)" />
      </svg>
    </div>
  </div>
</template>
<style scoped>
.stv {
  position: absolute;
  pointer-events: none;
  background: radial-gradient(closest-side, #04080dcc, #04080d00);
}
svg {
  display: block;
  overflow: visible;
}
.ln {
  stroke: #e8c078;
  stroke-width: 20;
  opacity: 0.6;
}
.lg {
  opacity: 1;
}
.cf {
  fill: #e8c078;
}
.nt {
  position: absolute;
  top: 0;
  fill: currentColor;
  will-change: opacity;
  animation: write 1.5s forwards;
}
ellipse {
  stroke: #fff6;
  stroke-width: 14;
}
/* It falls from the hole */
.dr {
  position: absolute;
  animation: drop 0.24s cubic-bezier(0.5, 0, 0.8, 1.2) backwards;
}
@keyframes drop {
  from {
    transform: translateY(var(--from)) scale(2.6);
  }
}
text {
  font: 800 230px var(--display);
  stroke: #04080d;
  stroke-width: 34;
  paint-order: stroke;
}
@keyframes write {
  from {
    opacity: 0;
  }
  4%,
  72% {
    opacity: 1;
  }
  to {
    opacity: 0;
  }
}
</style>
