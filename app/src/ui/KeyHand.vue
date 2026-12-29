<script lang="ts">
import type { Hand } from '../core/hands';
import type { Part } from '../core/teachers';
import sheet from '../assets/hand/key-hand.json';

/** One of the pictures of the sheet: where it goes over the keys, where it is cut from, where the finger is born and where its tip is. All of a right
 *  hand on five white keys in a row, from the middle of the key of the middle finger and from the top of the keys. */
interface Piece {
  at: number[];
  cut: number[];
  born?: number[];
  tip?: number[];
}
const PIECES = sheet.pieces as Record<string, Piece>,
  NAMES = ['thumb', 'index', 'middle', 'ring', 'little'],
  /** how far down a white key and a black one each fingertip lies, from 0 to 1 */ WHITE = NAMES.map(
    (f) => PIECES[f].tip![1] / 170,
  ),
  BLACK = PIECES['middle-in'].tip![1] / 104,
  /** a finger that waits, up in the air, is seen so much further back */ WAITS = 8;

export interface Laid {
  piece: string;
  /** where it is born and where its tip goes, in the units of the pictures */ from: number[];
  to: number[];
  /** degrees from straight up, in the picture and here, and how much longer it is here */ was: number;
  turn: number;
  long: number;
}
export interface OnKeys {
  /** the middle of the hand, the top of the keys, and the size of it */ x: number;
  y: number;
  size: number;
  /** the thumb has gone under the others */ under: boolean;
  fingers: Laid[];
  /** left, top, right, bottom, as in Hand */ box: [number, number, number, number];
}

/** How the photographed hand goes over those keys, or null if it cannot (then, ui/HandShape.vue) */
export function onKeys(hand: Hand, parts: Part[]): OnKeys | null {
  const white = parts.filter((p) => p.look === 'white');
  if (!white.length) return null;
  const size = Math.min(...white.map((p) => p.at[2])) / sheet.key,
    top = Math.min(...white.map((p) => p.at[1])),
    way = hand.side === 'left' ? -1 : 1,
    /** where the tip goes: along, and down */ goal = hand.fingers.map((f, k) => {
      const p = parts.find((q) => q.id === f.part);
      if (!p) return null;
      const [l, t, w, h] = p.at,
        down = p.look === 'black' ? BLACK : WHITE[k];
      return { x: (way * (l + w / 2)) / size, y: (t + h * down - top) / size, dark: p.look === 'black' };
    }),
    /** how far each one is from where it would be on five keys in a row */ off = goal.map((g, k) =>
      g ? g.x - (k - 2) * sheet.key : null,
    ),
    rest = off.slice(1).filter((v) => v !== null),
    middle = (l: number[]) => (Math.min(...l) + Math.max(...l)) / 2;
  if (!rest.length && off[0] === null) return null;
  // The thumb goes under the others when its key is beyond that of the index finger
  const under = !!rest.length && off[0] !== null && off[0] - middle(rest) > sheet.key * 1.2,
    x = middle(under || off[0] === null ? rest : [off[0], ...rest]);
  const fingers = goal.map((g, k): Laid => {
    const piece = !k ? (under ? 'thumb-under' : 'thumb') : g?.dark ? `${NAMES[k]}-in` : NAMES[k],
      { born, tip } = PIECES[piece] as Required<Piece>,
      to = g ? [g.x - x, g.y] : tip,
      angle = (p: number[]) => (Math.atan2(p[0] - born[0], born[1] - p[1]) * 180) / Math.PI,
      far = (p: number[]) => Math.hypot(p[0] - born[0], p[1] - born[1]);
    return { piece, from: born, to, was: angle(tip), turn: angle(to), long: far(to) / far(tip) };
  });
  // More than this, it would no longer be a hand
  if (
    fingers.some(
      (f) =>
        Math.abs(f.turn - f.was) > (f.piece === 'thumb-under' ? 36 : 27) || f.long < 0.72 || f.long > 1.32,
    )
  )
    return null;
  const at = PIECES.back.at,
    ends = [
      at[0],
      at[0] + at[2],
      ...fingers.flatMap((f) => [f.to[0] - 22, f.to[0] + 22]),
      PIECES.thumb.at[0],
    ].map((v) => way * (v + x) * size);
  return {
    x: way * x * size,
    y: top,
    size,
    under,
    fingers,
    box: [
      Math.min(...ends),
      top + Math.min(...fingers.map((f) => f.to[1] - 18)) * size,
      Math.max(...ends),
      top + (sheet.low - 6) * size,
    ],
  };
}
</script>
<script setup lang="ts">
import { computed, useId } from 'vue';
import picture from '../assets/hand/key-hand.webp';
/** A hand on a keyboard, as a photograph: its back and each one of its fingers are pictures of the 3D hand of the app (tools/blender/pose.py --keys),
 *  and each finger turns about its knuckle, and is a little longer or shorter, until it is on its key. The left one is its reflection. */
const p = defineProps<{ of: Hand; on: OnKeys }>();
const HIGH = sheet.low;
const fade = useId();
const way = computed(() => (p.of.side === 'left' ? -1 : 1)),
  /** the thumb goes under the hand, and the others over it */ order = [
    'thumb',
    'back',
    'index',
    'middle',
    'ring',
    'little',
  ],
  layers = computed(() =>
    order.map((name) => {
      if (name === 'back') return { name, ...PIECES.back, laid: null, up: 0, air: false };
      const k = NAMES.indexOf(name),
        laid = p.on.fingers[k];
      return {
        name,
        ...PIECES[laid.piece],
        laid,
        up: p.of.fingers[k].on ? 0 : WAITS,
        /** it has no key, and it would hide the thumb that is under it */ air:
          p.on.under && !p.of.fingers[k].part,
      };
    }),
  ),
  /** the numbers, which are never seen in the mirror */ tips = computed(() =>
    p.on.fingers.map((f, k) => {
      const back = p.of.fingers[k].on ? 0 : WAITS,
        a = (f.turn * Math.PI) / 180;
      return {
        ...p.of.fingers[k],
        x: p.on.x + way.value * f.to[0] * p.on.size,
        y: p.on.y + f.to[1] * p.on.size,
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
    <g :transform="`translate(${on.x} ${on.y}) scale(${way * on.size} ${on.size})`" :mask="`url(#${fade})`">
      <g
        v-for="l in layers"
        :key="l.name"
        :transform="
          l.laid ? `translate(${l.laid.from[0]} ${l.laid.from[1]}) rotate(${l.laid.turn})` : undefined
        "
      >
        <g class="mv" :class="{ air: l.air }" :style="{ transform: `translateY(${l.up}px)` }">
          <g
            :transform="
              l.laid
                ? `scale(1 ${l.laid.long}) rotate(${-l.laid.was}) translate(${-l.laid.from[0]} ${-l.laid.from[1]})`
                : undefined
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
          </g>
        </g>
      </g>
    </g>
    <g v-for="(f, k) in tips" :key="k" :transform="`translate(${f.x} ${f.y})`" :class="{ on: f.on }">
      <g class="mv" :class="{ air: on.under && !f.part }" :style="{ transform: f.move }">
        <circle class="tip" :r="12.5 * on.size" :stroke-width="1.6 * on.size" />
        <text v-if="f.text" :font-size="18 * on.size" dy=".35em">{{ f.text }}</text>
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
.air {
  opacity: 0.45;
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
