<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { t } from '../core/i18n';
import type { Part } from '../core/teachers';
import { settings } from '../core/state';
import type { Side, stage } from '../solid/stage';
import Icon from './Icon.vue';
/** The instrument in three dimensions: a finger turns it, and touching a key is pressing it. What draws it comes only when somebody asks for it. */
const p = defineProps<{
  model: () => Promise<ArrayBuffer>;
  parts: Part[];
  press: string[];
  half?: string[];
  lit?: string[];
  no?: string[];
  touch?: boolean;
  /** what is written on each key */ names?: Record<string, string>;
}>();
const emit = defineEmits<{ tap: [id: string]; fail: []; here: [] }>();
const box = ref<HTMLElement>(),
  canvas = ref<HTMLCanvasElement>(),
  side = ref<Side | null>('front'),
  near = ref(false),
  here = ref(false),
  held = ref(false);
let it: Awaited<ReturnType<typeof stage>> | undefined,
  eye: ResizeObserver | undefined,
  gone = false;
const right = computed(() => new Set(p.parts.filter((x) => x.hand === 'right').map((x) => x.id)));
const sides = ref<Side[]>([]),
  says = (s: Side) =>
    s === 'front' ? t('From above') : s === 'mine' ? t('As you see it') : t('From behind');
const hold = () =>
  it?.hold({
    on: (id) => p.press.includes(id),
    half: (id) => !!p.half?.includes(id),
    lit: (id) => !!p.lit?.includes(id),
    no: (id) => !!p.no?.includes(id),
    right: (id) => right.value.has(id),
  });
onMounted(async () => {
  try {
    const [data, { stage }] = await Promise.all([p.model(), import('../solid/stage')]);
    if (gone) return;
    const made = await stage(
      canvas.value!,
      data,
      p.parts.map((x) => x.id),
      matchMedia('(prefers-reduced-motion: reduce)').matches,
      () => emit('fail'),
      written,
    );
    if (gone) return made.end();
    it = made;
    eye = new ResizeObserver(([e]) => it?.size(e.contentRect.width, e.contentRect.height));
    eye.observe(box.value!);
    it.size(box.value!.clientWidth, box.value!.clientHeight);
    hold();
    sides.value = made.sides;
    held.value = made.held;
    if (settings.solidHands) void made.grasp(true).catch((e) => console.warn('hands', e));
    here.value = true;
    emit('here');
  } catch (e) {
    console.warn('model', e);
    if (!gone) emit('fail');
  }
});
/* The names go with the keys, if there is room for them */
const marks = ref<HTMLElement[]>([]);
function written() {
  for (const m of marks.value) {
    const f = it?.foot(m.dataset.of!);
    m.hidden = !f || f[2] < 17;
    if (f) m.style.transform = `translate(${f[0].toFixed(1)}px, ${f[1].toFixed(1)}px) translate(-50%, -50%)`;
  }
}
watch(
  () => p.names,
  () => nextTick(written),
);
onBeforeUnmount(() => {
  gone = true;
  eye?.disconnect();
  it?.end();
});
watch(
  () => settings.solidHands,
  (is) => void it?.grasp(is).catch(() => {}),
);
watch(() => [p.press, p.half, p.lit, p.no], hold, { deep: true });
function see(s: Side) {
  side.value = s;
  it?.see(s);
}
function closer() {
  near.value = !near.value;
  if (side.value === 'mine') see('front');
  it?.near(near.value);
}
/* A touch that does not move is a key; one that does turns the instrument */
let id = -1,
  x = 0,
  y = 0,
  far = 0;
function down(e: PointerEvent) {
  if (id >= 0 || e.button) return;
  canvas.value!.setPointerCapture(e.pointerId);
  [id, x, y, far] = [e.pointerId, e.clientX, e.clientY, 0];
}
function move(e: PointerEvent) {
  if (e.pointerId !== id) return;
  const [dx, dy] = [e.clientX - x, e.clientY - y];
  far += Math.hypot(dx, dy);
  if (far < 8) return;
  [x, y] = [e.clientX, e.clientY];
  side.value = null;
  it?.drag(dx, dy);
}
function up(e: PointerEvent) {
  if (e.pointerId !== id) return;
  id = -1;
  if (far >= 8 || !p.touch || e.type !== 'pointerup') return;
  const b = canvas.value!.getBoundingClientRect(),
    key = it?.at(e.clientX - b.left, e.clientY - b.top);
  if (key) emit('tap', key);
}
defineExpose({ at: (a: number, b: number) => it?.at(a, b) });
</script>
<template>
  <div class="so">
    <div ref="box" class="cv" :class="{ here }">
      <canvas
        ref="canvas"
        :aria-label="t('The instrument in 3D')"
        role="img"
        @pointerdown="down"
        @pointermove="move"
        @pointerup="up"
        @pointercancel="up"
      />
      <template v-if="names"
        ><b
          v-for="k in parts.filter((x) => names?.[x.id])"
          :key="k.id"
          ref="marks"
          class="mk"
          :class="k.look"
          :data-of="k.id"
          hidden
          >{{ names[k.id] }}</b
        ></template
      >
      <span v-if="!here" class="wait">{{ t('Bringing it…') }}</span><button
        v-else
        class="btn round soft zoom"
        :aria-label="near ? t('See it whole') : t('See it from near')"
        @click="closer"
      >
        <Icon :name="near ? 'minus' : 'plus'" />
      </button>
    </div>
    <div class="chips" role="group" :aria-label="t('From where it is seen')">
      <button v-for="s in sides" :key="s" class="chip" :aria-pressed="side === s" @click="see(s)">
        {{ says(s) }}</button><button
        v-if="held"
        class="chip"
        :aria-pressed="settings.solidHands"
        @click="settings.solidHands = !settings.solidHands"
      >
        {{ t('With hands') }}</button
      ><slot />
    </div>
  </div>
</template>
<style scoped>
.so {
  display: grid;
  gap: 8px;
  min-width: 0;
}
.cv {
  position: relative;
  height: min(38vh, 340px);
}
canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  touch-action: none;
  cursor: grab;
  opacity: 0;
  transition: opacity 0.3s;
}
canvas:active {
  cursor: grabbing;
}
.here canvas {
  opacity: 1;
}
.mk {
  position: absolute;
  top: 0;
  left: 0;
  font: 700 11px/1 var(--display);
  color: #2b3a3f;
  pointer-events: none;
}
.mk.black {
  font-size: 9px;
  color: #fff;
}
.mk[hidden] {
  display: none;
}
.cv {
  overflow: hidden;
}
.zoom {
  position: absolute;
  right: 0;
  bottom: 0;
}
.wait {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  color: var(--dim);
}
.chips {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
}
</style>
