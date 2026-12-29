<script setup lang="ts">
import { computed, defineAsyncComponent, nextTick, onBeforeUnmount, onMounted, ref, useId } from 'vue';
import { cuts } from '../core/fingers';
import { t } from '../core/i18n';
import { settings } from '../core/state';
import { hands as handsOn, isKeyboard, type Hand } from '../core/hands';
import { dress, teacher, type Hands, type Part } from '../core/teachers';
import HandShape from './HandShape.vue';
import { onKeys } from '../core/keyhand';
import KeyHand from './KeyHand.vue';
import Grip from './Grip.vue';
import { useTool } from './tool';
/** The instrument, with the fingers on it. With `touch`, its keys and holes can be pressed. The picture (board.webp) and the places of everything
 *  come from the library of the teacher; without a picture, it is drawn with simple shapes. */
const p = defineProps<{
  press: string[];
  half?: string[];
  touch?: boolean;
  /** what is written on each key */ names?: Record<string, string>;
  /** how each part is called, for whoever does not see it */ call?: (id: string) => string;
  /** with the hands drawn over it; on a keyboard, where they rest */ hands?: Hands | true;
  /** it sounds when touched, and nothing is asked for: it may be small */ still?: boolean;
  /** the ones to be touched now */ lit?: string[];
  /** what was touched and was not it */ no?: string[];
  /** on a keyboard, only what is round these ones, and larger */ near?: string[];
}>();
const emit = defineEmits<{ tap: [id: string] }>();
const tool = useTool(),
  board = computed(() => tool.value.instrument.board),
  picture = computed(() => tool.value.picture),
  /** What some note asks for: the rest is only to be seen */ pressed = computed(
    () => new Set((tool.value.instrument.positions ?? []).flatMap((x) => [...x.press, ...(x.half ?? [])])),
  ),
  parts = computed(() =>
    (board.value?.parts ?? []).filter((x) => pressed.value.has(x.id) || p.lit?.includes(x.id)),
  ),
  bodies = computed(() => (board.value?.parts ?? []).filter((x) => !parts.value.includes(x))),
  keys = computed(() => isKeyboard(parts.value)),
  tall = computed(() => !!board.value && board.value.size[1] > board.value.size[0]);
if (teacher.value) void dress(teacher.value.id);
/** It can be turned with a finger, if there is a model of it and this device can draw it */
const Solid = defineAsyncComponent(() => import('./Solid.vue')),
  failed = ref(false),
  turns = computed(() => !!tool.value.solid && !failed.value && !!(p.touch || p.hands)),
  solid = computed(() => turns.value && settings.solid);
/** One is not as tall as the other: what has just been asked for is not to be left out of the screen */
let asked = false;
const seen = () => asked && box.value?.scrollIntoView({ block: 'nearest' });
async function show(is: boolean) {
  settings.solid = asked = is;
  await nextTick();
  if (!is) box.value?.scrollIntoView({ block: 'nearest' });
}
const uid = useId();
const r = (x: Part) => ((x.round ?? 0) * Math.min(x.at[2], x.at[3])) / 2,
  how = (x: Part) => (p.press.includes(x.id) ? 'on' : p.half?.includes(x.id) ? 'half' : ''),
  /** The part that is pressed, of one that is not wholly so: one side of a wide one, and the lower half of the others */
  lower = ({ at: [l, t, w, h] }: Part) =>
    w > h * 1.3
      ? `M${l + w / 2} ${t}H${l + h / 2}a${h / 2} ${h / 2} 0 0 0 0 ${h}H${l + w / 2}Z`
      : `M${l} ${t + h / 2}h${w}a${w / 2} ${h / 2} 0 0 1 ${-w} 0Z`;

/* ── In a narrow place, a wide instrument goes in rows, so that a finger finds each key ── */
const box = ref<HTMLElement>(),
  width = ref(0);
let eye: ResizeObserver | undefined;
onMounted(() => {
  eye = new ResizeObserver(([e]) => (width.value = e.contentRect.width));
  eye.observe(box.value!);
});
onBeforeUnmount(() => eye?.disconnect());
const FINGER = 42;
/** From where to where a keyboard is seen: with a key more at each side, and never fewer than eight */
const shown = computed(() => {
  const b = board.value!,
    l = p.near?.flatMap((id) => b.parts.find((x) => x.id === id) ?? []) ?? [],
    white = b.parts.filter((x) => x.look === 'white').sort((x, y) => x.at[0] - y.at[0]);
  // To be played on, only as far as the fingers go: the ends of a tube are nothing but tube
  if (!keys.value && p.touch && !p.still) {
    const at = parts.value.map((x) => x.at);
    return [
      Math.max(0, Math.min(...at.map((x) => x[0])) - 24),
      Math.min(b.size[0], Math.max(...at.map((x) => x[0] + x[2])) + 24),
    ];
  }
  if (!keys.value || !l.length) return [0, b.size[0]];
  const under = (x: number) => white.findIndex((k) => k.at[0] + k.at[2] > x + 1);
  let a = under(Math.min(...l.map((x) => x.at[0]))) - 1,
    z = under(Math.max(...l.map((x) => x.at[0] + x.at[2])) - 2) + 1;
  while (z - a < 7 && (a > 0 || z < white.length - 1)) {
    if (z < white.length - 1) z++;
    if (z - a < 7 && a > 0) a--;
  }
  const first = white[Math.max(0, a)],
    last = white[Math.min(white.length - 1, z)];
  return [first.at[0], last.at[0] + last.at[2]];
});
/** Hands as they are, if the teacher has brought them. The drawn ones are for a keyboard, on which they lie flat. */
const real = computed(() => !!p.hands && !keys.value && !!tool.value.instrument.grip);
const drawn = computed<Hand[]>(() =>
  board.value && p.hands && !real.value
    ? handsOn(
        board.value.size,
        board.value.parts,
        p.hands === true ? undefined : p.hands,
        [...p.press, ...(p.half ?? [])],
        tool.value.instrument.numbers,
      )
    : [],
);
/** On a keyboard, a photographed hand where it can be; where it cannot, the drawn one */
const photo = computed(
  () => new Map(drawn.value.map((h) => [h, keys.value ? onKeys(h, board.value!.parts) : null])),
);
const boxOf = (h: Hand) => photo.value.get(h)?.box ?? h.box;
/** Which hand presses it: on a keyboard, the one that is there */
const side = (x: Part) =>
  x.hand ?? drawn.value.find((h) => h.fingers.some((f) => f.part === x.id))?.side ?? 'left';
/** Those of a row: the ones that touch something in it */
const over = (x: number, w: number) =>
  drawn.value.filter((h) =>
    h.fingers.some((f) => {
      const q = f.part && board.value!.parts.find((z) => z.id === f.part);
      return q && q.at[0] + q.at[2] > x + 2 && q.at[0] < x + w - 2;
    }),
  );
const rows = computed(() => {
  const b = board.value;
  if (!b) return [];
  const [w, h] = b.size;
  if (tall.value) {
    const l = drawn.value.map((x) => x.box),
      left = Math.min(0, ...l.map((x) => x[0])),
      right = Math.max(w, ...l.map((x) => x[2])),
      // On a phone, what the fingers do has to be large, and the head of a recorder can wait outside
      top =
        (p.touch || p.hands) && width.value && width.value < 480
          ? Math.max(0, Math.min(...parts.value.map((x) => x.at[1]), ...l.map((x) => x[1])) - 24)
          : 0;
    return [[left, top, right - left, h - top]];
  }
  const [from, to] = shown.value;
  let edges = [from, to];
  // What a key takes: from the middle of one to the middle of its neighbour
  const side = Math.min(...parts.value.filter((x) => x.look !== 'black').map((x) => x.at[2])),
    /** what is near is so much that no finger would find its key in one row */
    small = !!p.touch && (side * width.value) / (to - from) < 34;
  if (width.value && (!p.near || small)) {
    const step = keys.value ? side : side + 14,
      n =
        p.touch && !p.still
          ? Math.max(
              1,
              Math.min(
                keys.value ? 3 : 2,
                Math.ceil((FINGER * (keys.value ? w : to - from)) / step / width.value - 0.6),
              ),
            )
          : 1;
    edges = keys.value ? cuts(b.parts, w, n) : cuts(b.parts, to, n, from);
  }
  return edges.slice(1).map((x, i) => {
    const l = b.parts.filter((q) => q.at[0] + q.at[2] > edges[i] && q.at[0] < x),
      on = over(edges[i], x - edges[i]).map(boxOf),
      top = Math.min(Math.max(0, Math.min(...l.map((q) => q.at[1])) - 12), ...on.map((q) => q[1])),
      low = Math.max(Math.min(h, Math.max(...l.map((q) => q.at[1] + q.at[3])) + 14), ...on.map((q) => q[3]));
    return [edges[i], top, x - edges[i], low - top];
  });
});
/** All the rows at the same scale, or the keys would change their size */
const widest = computed(() => Math.max(...rows.value.map((x) => x[2])));

/* ── The finger: whatever is nearest to it ── */
const NEAR = 26;
function tap(e: PointerEvent) {
  if (!p.touch || e.button) return;
  const svg = e.currentTarget as SVGSVGElement,
    m = svg.getScreenCTM();
  if (!m) return;
  const at = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
  let best: Part | null = null,
    far = NEAR / m.a;
  for (const x of parts.value) {
    const [l, t, w, h] = x.at,
      d = Math.hypot(Math.max(l - at.x, 0, at.x - l - w), Math.max(t - at.y, 0, at.y - t - h));
    // The last one drawn is on top: a black key over a white one
    if (d < far || (best && d <= far && !d)) [best, far] = [x, d];
  }
  if (best) emit('tap', best.id);
}
/** What is seen of a white key: the black ones are on top of it */
function white({ at: [l, t, w, h] }: Part) {
  const over = parts.value.filter((x) => x.look === 'black' && x.at[0] < l + w && x.at[0] + x.at[2] > l),
    a = Math.max(l, ...over.filter((x) => x.at[0] < l).map((x) => x.at[0] + x.at[2] + 1)),
    b = Math.min(l + w, ...over.filter((x) => x.at[0] >= l).map((x) => x.at[0] - 1)),
    y = Math.max(t, ...over.map((x) => x.at[1] + x.at[3] + 2));
  return `M${a} ${t}H${b}V${y}H${l + w}V${t + h}H${l}V${y}H${a}Z`;
}
const label = (x: Part) => p.call?.(x.id) ?? x.says ?? x.id;
</script>
<template>
  <div v-if="board" ref="box" class="bd" :class="{ tall, touch, real }">
    <Solid
      v-if="solid"
      :model="tool.solid!"
      :parts="parts"
      :press="press"
      :half="half"
      :lit="lit"
      :no="no"
      :touch="touch"
      :names="names"
      @tap="emit('tap', $event)"
      @fail="failed = true"
      @here="seen"
      ><button class="chip" @click="show(false)">{{ t('As a drawing') }}</button></Solid
    >
    <svg
      v-for="([x, y, w, h], i) in solid ? [] : rows"
      :key="i"
      :viewBox="`${x} ${y} ${w} ${h}`"
      :style="tall ? {} : { width: `${(100 * w) / widest}%` }"
      :aria-hidden="!touch"
      @pointerdown="tap"
    >
      <defs>
        <linearGradient :id="`${uid}b`" x2="0" y2="1">
          <stop offset="0" stop-color="#dfe7e6" />
          <stop offset=".45" stop-color="#9fb1b1" />
          <stop offset="1" stop-color="#5b7072" />
        </linearGradient>
        <radialGradient v-for="c in ['l', 'r']" :id="uid + c" :key="c" cx=".38" cy=".3" r=".9">
          <stop offset="0" :stop-color="c === 'l' ? '#ffe2b0' : '#ffc3b0'" />
          <stop offset=".45" :stop-color="c === 'l' ? '#ffb02e' : '#ff7a59'" />
          <stop offset="1" :stop-color="c === 'l' ? '#d97e06' : '#cf4522'" />
        </radialGradient>
      </defs>
      <HandShape v-for="q in over(x, w)" :key="q.side" :of="q" layer="under" />
      <image v-if="picture" :href="picture" :width="board.size[0]" :height="board.size[1]" />
      <rect
        v-for="z in picture ? [] : bodies"
        :key="z.id"
        :x="z.at[0]"
        :y="z.at[1]"
        :width="z.at[2]"
        :height="z.at[3]"
        :rx="r(z)"
        :fill="z.look === 'body' ? `url(#${uid}b)` : '#1c2224'"
      />
      <g
        v-for="z in parts.filter((q) => q.at[0] + q.at[2] > x && q.at[0] < x + w)"
        :key="z.id"
        :class="[
          z.look,
          side(z),
          how(z),
          { drawn: !picture, lit: lit?.includes(z.id), no: no?.includes(z.id) },
        ]"
        :role="touch ? 'button' : undefined"
        :tabindex="touch ? 0 : undefined"
        :aria-pressed="touch ? (how(z) === 'on' ? 'true' : how(z) ? 'mixed' : 'false') : undefined"
        :aria-label="touch ? label(z) : undefined"
        :data-part="z.id"
        @keydown.enter.prevent="touch && emit('tap', z.id)"
        @keydown.space.prevent="touch && emit('tap', z.id)"
      >
        <rect class="s" :x="z.at[0]" :y="z.at[1]" :width="z.at[2]" :height="z.at[3]" :rx="r(z)" />
        <path
          v-if="how(z) === 'on' && z.look === 'white'"
          class="f"
          :d="white(z)"
          :fill="`url(#${uid}${side(z) === 'right' ? 'r' : 'l'})`"
        />
        <rect
          v-else-if="how(z) === 'on'"
          class="f"
          :x="z.at[0]"
          :y="z.at[1]"
          :width="z.at[2]"
          :height="z.at[3]"
          :rx="r(z)"
          :fill="`url(#${uid}${side(z) === 'right' ? 'r' : 'l'})`"
        />
        <path
          v-else-if="how(z)"
          class="f"
          :d="lower(z)"
          :fill="`url(#${uid}${side(z) === 'right' ? 'r' : 'l'})`"
        />
        <text
          v-if="names?.[z.id]"
          :x="z.at[0] + z.at[2] / 2"
          :class="{ up: drawn.length && keys }"
          :y="drawn.length && keys ? z.at[1] - 9 : z.at[1] + z.at[3] - (z.look === 'black' ? 14 : 16)"
          :font-size="z.look === 'black' ? 11 : 15"
        >
          {{ names[z.id] }}
        </text>
      </g>
      <g class="hs" :class="{ keys: over(x, w).some((q) => !photo.get(q)) }">
        <template v-for="q in over(x, w)" :key="q.side">
          <KeyHand v-if="photo.get(q)" :of="q" :on="photo.get(q)!" />
          <HandShape v-else :of="q" layer="over" />
        </template>
      </g></svg
    ><button v-if="turns && !solid" class="chip td" @click="show(true)">
      {{ t('See it in 3D') }}</button
    ><Grip v-if="real && !(solid && settings.solidHands)" :press="press" :half="half" :lit="lit" />
  </div>
</template>
<style scoped>
.bd {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
}
svg {
  display: block;
  width: 100%;
  overflow: hidden;
}
.td {
  justify-self: center;
}
/* The hands go under what is wide, and beside what is tall, which is cut at the sides if there is no room: what matters is the fingertips */
.real {
  --h: min(36vh, 330px);
}
.tall.real {
  --h: min(48vh, 480px);
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
}
/* What is not the drawing nor the hands has the whole row, under them */
.tall.real > .td {
  grid-column: 1 / -1;
  order: 1;
}
.tall.real > :deep(.so) {
  grid-column: 1 / -1;
}
.tall.real :deep(.gp) {
  height: var(--h);
  aspect-ratio: auto;
}
.tall.real :deep(.gr p) {
  flex-wrap: wrap;
  gap: 0 12px;
}
.touch svg {
  touch-action: manipulation;
  cursor: pointer;
}
.s {
  fill: #0000;
  stroke: #0000;
  stroke-width: 3;
}
.drawn .s {
  fill: #17333a;
  stroke: #e8eeec;
}
.drawn.white .s {
  fill: #f7f1e3;
  stroke: #8d8877;
  stroke-width: 2;
}
.drawn.black .s {
  fill: #1c2224;
}
.f {
  stroke: #fff;
  stroke-width: 2.5;
  animation: dn 0.14s var(--ease);
}
.white .f,
.black .f {
  stroke-width: 1.5;
}
@keyframes dn {
  from {
    opacity: 0;
  }
}
g:focus {
  outline: none;
}
g:focus-visible .s {
  stroke: var(--teal);
  stroke-width: 5;
}
.hs {
  pointer-events: none;
}
.hs.keys {
  opacity: 0.93;
}
/* What has to be touched now breathes, slowly: it does not flash */
.lit .s {
  stroke: #ffb02e;
  stroke-width: 6;
  animation: lit 1.5s ease-in-out infinite;
}
.lit.right .s {
  stroke: #ff7a59;
}
.white.lit .s,
.white.no .s {
  fill: #ffb02e66;
}
.black.lit .s {
  fill: #a9680a;
}
.no .s {
  stroke: #8d9aa0;
  stroke-width: 5;
}
.white.no .s {
  fill: #8d9aa055;
}
@keyframes lit {
  50% {
    stroke-opacity: 0.45;
  }
}
@media (prefers-reduced-motion: reduce) {
  .lit .s {
    animation: none;
  }
}
text {
  fill: #2b3a3f;
  font-family: var(--display);
  font-weight: 700;
  text-anchor: middle;
  pointer-events: none;
}
text.up {
  fill: #fff;
  stroke: #17333a;
  stroke-width: 4;
  paint-order: stroke;
}
.black text {
  fill: #fff;
  stroke: #1c2224;
  stroke-width: 3;
  paint-order: stroke;
}
.on text:not(.up) {
  fill: #2a0f07;
  stroke: none;
}
</style>
