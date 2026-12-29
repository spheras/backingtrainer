<script setup lang="ts">
import { computed, useId } from 'vue';
import sheet from '../assets/hand/key-hand.json';
import type { Hand } from '../core/hands';
import { NAMES, PIECES, PIVOT, type OnKeys } from '../core/keyhand';
import picture from '../assets/hand/key-hand.webp';
import alone from '../assets/hand/fingers.json';
import fingers from '../assets/hand/fingers.webp';
/** A hand on a keyboard, as a photograph: its back and each one of its fingers are pictures of the 3D hand of the app (tools/blender/pose.py --keys),
 *  and each finger turns about its knuckle, and is a little longer or shorter, until it is on its key. The left one is its reflection. */
const p = defineProps<{ of: Hand; on: OnKeys }>();
const HIGH = sheet.low,
  /** a finger that waits, up in the air, is seen so much further back */ WAITS = 8;
/** The fingers one by one, as the owner drew them, so thin that two fit where a black key and a white one meet */
const ALONE = alone.fingers as Record<string, { cut: number[]; tip: number }>,
  THIN = 0.29;
const fade = useId();
const way = computed(() => (p.of.side === 'left' ? -1 : 1)),
  /** from below to above: the back, which brings the thumb, and the fingers */ layers = computed(() =>
    ['back', ...NAMES.slice(1)].map((name) => {
      if (name === 'back') return { name, ...PIECES[p.on.back], laid: null, up: 0 };
      const k = NAMES.indexOf(name),
        laid = p.on.fingers[k];
      return { name, ...PIECES[laid.piece], laid, up: p.of.fingers[k].on ? 0 : WAITS };
    }),
  ),
  /** the numbers, which are never seen in the mirror */ tips = computed(() =>
    p.on.fingers.flatMap((f, k) => {
      if (!p.on.back && !p.of.fingers[k].part) return [];
      const back = p.of.fingers[k].on || (!k && p.on.back) ? 0 : WAITS,
        a = ((f.turn + p.on.turn) * Math.PI) / 180,
        t = (p.on.turn * Math.PI) / 180,
        dx = f.to[0] - PIVOT[0],
        dy = f.to[1] - PIVOT[1];
      return {
        ...p.of.fingers[k],
        /** without a hand, the finger by itself */ alone: p.on.back ? null : ALONE[NAMES[k]],
        x: p.on.x + way.value * (PIVOT[0] + dx * Math.cos(t) - dy * Math.sin(t)) * p.on.size,
        y: p.on.y + (PIVOT[1] + dx * Math.sin(t) + dy * Math.cos(t)) * p.on.size,
        move: `translate(${-way.value * Math.sin(a) * back * p.on.size}px, ${Math.cos(a) * back * p.on.size}px)`,
      };
    }),
  );
</script>
<template>
  <g :class="['kh', of.side]">
    <defs>
      <!-- the arm does not end at once -->
      <linearGradient :id="`${fade}g`" x2="0" y2="1">
        <stop :offset="1 - 34 / HIGH" stop-color="#fff" />
        <stop :offset="1 - 6 / HIGH" stop-color="#000" />
      </linearGradient>
      <mask :id="fade" maskUnits="userSpaceOnUse" x="-200" y="0" width="400" :height="HIGH">
        <rect x="-200" width="400" :height="HIGH" :fill="`url(#${fade}g)`" />
      </mask>
    </defs>
    <g
      v-if="on.back"
      :transform="`translate(${on.x} ${on.y}) scale(${way * on.size} ${on.size}) rotate(${on.turn} ${PIVOT.join(' ')})`"
      :mask="`url(#${fade})`"
    >
      <g
        v-for="l in layers"
        :key="l.name"
        :transform="
          l.laid ? `translate(${l.laid.from[0]} ${l.laid.from[1]}) rotate(${l.laid.turn})` : undefined
        "
      >
        <g class="mv" :style="{ transform: `translateY(${l.up}px)` }">
          <g
            :transform="
              l.laid
                ? `scale(1 ${l.laid.long}) rotate(${-l.laid.was}) translate(${-l.laid.born[0]} ${-l.laid.born[1]})`
                : `translate(${PIVOT[0]} 0) scale(${on.wide} 1) translate(${-PIVOT[0]} 0)`
            "
          >
            <svg
              :x="l.at[0]"
              :y="l.at[1]"
              :width="l.at[2]"
              :height="l.at[3]"
              :viewBox="l.cut.join(' ')"
              preserveAspectRatio="none"
            >
              <image :href="picture" :width="sheet.size[0]" :height="sheet.size[1]" />
            </svg>
          </g> </g
      ></g>
    </g>
    <g v-for="(f, k) in tips" :key="k" :transform="`translate(${f.x} ${f.y})`" :class="{ on: f.on }">
      <g class="mv" :style="{ transform: f.move }">
        <g v-if="f.alone" :transform="`scale(${way * on.size * THIN} ${on.size * THIN})`">
          <svg
            :x="-f.alone.tip"
            :y="-13 / THIN"
            :width="f.alone.cut[2]"
            :height="f.alone.cut[3]"
            :viewBox="f.alone.cut.join(' ')"
          >
            <image :href="fingers" :width="alone.size[0]" :height="alone.size[1]" />
          </svg>
        </g>
        <circle class="tip" :r="(on.back ? 12.5 : 10) * on.size" :stroke-width="1.6 * on.size" />
        <text v-if="f.text" :font-size="(on.back ? 18 : 15) * on.size" dy=".35em">{{ f.text }}</text>
      </g>
    </g>
  </g>
</template>
<style scoped>
.tip {
  fill: #fffaf2;
  stroke: #8a5a3c;
}
.on .tip {
  fill: #ffb02e;
  stroke: #6b3a04;
}
.right .on .tip {
  fill: #ff7a59;
  stroke: #7a2410;
}
text {
  fill: #2a1c10;
  font-family: var(--display);
  font-weight: 800;
  text-anchor: middle;
  pointer-events: none;
}
.mv {
  transition: transform 0.16s var(--ease);
}
@media (prefers-reduced-motion: reduce) {
  .mv {
    transition: none;
  }
}
</style>
