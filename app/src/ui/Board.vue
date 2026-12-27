<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, useId } from 'vue';
import { cuts } from '../core/fingers';
import { dress, instrument, look, teacher, type Part } from '../core/teachers';
/** The instrument, with the fingers on it. With `touch`, its keys and holes can be pressed. The picture (board.webp) and the places of everything
 *  come from the library of the teacher; without a picture, it is drawn with simple shapes. */
const p = defineProps<{
  press: string[];
  half?: string[];
  touch?: boolean;
  /** what is written on each key */ names?: Record<string, string>;
  /** how each part is called, for whoever does not see it */ call?: (id: string) => string;
}>();
const emit = defineEmits<{ tap: [id: string] }>();
const board = computed(() => instrument.value.board),
  picture = computed(() => (teacher.value ? look(teacher.value.id, 'board') : undefined)),
  /** What some note asks for: the rest is only to be seen */ pressed = computed(
    () => new Set((instrument.value.positions ?? []).flatMap((x) => [...x.press, ...(x.half ?? [])])),
  ),
  parts = computed(() => (board.value?.parts ?? []).filter((x) => pressed.value.has(x.id))),
  bodies = computed(() => (board.value?.parts ?? []).filter((x) => !parts.value.includes(x))),
  keys = computed(() => parts.value.some((x) => x.look === 'white')),
  tall = computed(() => !!board.value && board.value.size[1] > board.value.size[0]);
if (teacher.value) void dress(teacher.value.id);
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
const rows = computed(() => {
  const b = board.value;
  if (!b) return [];
  const [w, h] = b.size;
  if (tall.value || !width.value) return [[0, 0, w, h]];
  // What a key takes: from the middle of one to the middle of its neighbour
  const side = Math.min(...parts.value.filter((x) => x.look !== 'black').map((x) => x.at[2])),
    step = keys.value ? side : side + 14,
    n = p.touch ? Math.max(1, Math.min(3, Math.ceil((FINGER * w) / step / width.value - 0.6))) : 1,
    c = cuts(b.parts, w, n);
  return c.slice(1).map((x, i) => {
    const l = b.parts.filter((q) => q.at[0] + q.at[2] > c[i] && q.at[0] < x),
      top = Math.max(0, Math.min(...l.map((q) => q.at[1])) - 12),
      low = Math.min(h, Math.max(...l.map((q) => q.at[1] + q.at[3])) + 14);
    return [c[i], top, x - c[i], low - top];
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
  <div v-if="board" ref="box" class="bd" :class="{ tall, touch }">
    <svg
      v-for="([x, y, w, h], i) in rows"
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
        :class="[z.look, z.hand, how(z), { drawn: !picture }]"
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
          :fill="`url(#${uid}${z.hand === 'right' ? 'r' : 'l'})`"
        />
        <rect
          v-else-if="how(z) === 'on'"
          class="f"
          :x="z.at[0]"
          :y="z.at[1]"
          :width="z.at[2]"
          :height="z.at[3]"
          :rx="r(z)"
          :fill="`url(#${uid}${z.hand === 'right' ? 'r' : 'l'})`"
        />
        <path
          v-else-if="how(z)"
          class="f"
          :d="lower(z)"
          :fill="`url(#${uid}${z.hand === 'right' ? 'r' : 'l'})`"
        />
        <text
          v-if="names?.[z.id]"
          :x="z.at[0] + z.at[2] / 2"
          :y="z.at[1] + z.at[3] - (z.look === 'black' ? 14 : 16)"
          :font-size="z.look === 'black' ? 11 : 15"
        >
          {{ names[z.id] }}
        </text>
      </g>
    </svg>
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
text {
  fill: #2b3a3f;
  font-family: var(--display);
  font-weight: 700;
  text-anchor: middle;
  pointer-events: none;
}
.black text {
  fill: #fff;
  stroke: #1c2224;
  stroke-width: 3;
  paint-order: stroke;
}
.on text {
  fill: #2a0f07;
  stroke: none;
}
</style>
