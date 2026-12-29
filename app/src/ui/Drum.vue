<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { settings } from '../core/state';
import { DRUMS, strokes } from './drums';
import { Sparks } from './sparks';
/** The drum: it is struck with a finger, anywhere on its place and not only on its skin, or with the space bar. It says how each note went, and nothing else: who counts and who judges is whoever uses it.
 *  It sounds at once, or not at all: see `strokes`. A light grows on the skin, for as long as the note lasts, also if the finger has gone:
 *  it is only cut short by `freed`, where the length counts. */
const p = defineProps<{
  is: 'ready' | 'count' | 'on';
  /** the beat that is being counted */ n?: number;
  /** no more tries */ over?: boolean;
  /** nothing is said until the end: an exam */ quiet?: boolean;
}>();
const emit = defineEmits<{ press: [at: number]; lift: [at: number] }>();
const pad = ref<HTMLElement>(),
  canvas = ref<HTMLCanvasElement>(),
  down = ref(false),
  streak = ref(0),
  word = ref<{ text: string; how: string; k: number }>(),
  /** the note under the finger */ fill = ref<{ k: number; ms: number; how: string }>();
const look = computed(() => DRUMS[settings.drum] ?? DRUMS.drum),
  /** how wide it is drawn: all of it is seen, in the room that there is */ wide = ref(0),
  /** where it was struck last, on its skin (0–1) */ blow = ref<{ k: number; x: number; y: number }>();
const size = computed(() => ({
  width: `${wide.value}px`,
  height: `${wide.value / look.value.wide}px`,
  fontSize: `${Math.max(15, wide.value / 10)}px`,
  '--x': look.value.skin[0],
  '--y': look.value.skin[1],
  '--rx': look.value.skin[2],
  '--ry': look.value.skin[3],
}));
let room: ResizeObserver | undefined;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const sound = strokes();
let sparks: Sparks | null = null,
  spot: { x: number; y: number } | null = null,
  k = 0;
const say = (text: string, how: string) => {
  if (!p.quiet) word.value = { text, how, k: ++k };
};
const burst = (colour: string, many: number, x?: number, y?: number) => {
  // It may be on its way out of the screen, and a finger still on it
  const box = pad.value?.getBoundingClientRect();
  if (!box) return;
  sparks ??= new Sparks(canvas.value!, calm);
  sparks.burst(x ?? spot?.x ?? box.width / 2, y ?? spot?.y ?? box.height / 2, colour, many);
};
function clear() {
  word.value = fill.value = undefined;
  streak.value = 0;
}
watch(
  () => p.is,
  (x) => x === 'count' && clear(),
);
defineExpose({
  /** How a touch went: null, there was no note. `long`: seconds that it lasts; `row`: how many in a row */
  hit(r: { off: number; exact: boolean; far: boolean; long: number } | null, row: number) {
    if (p.quiet) return burst('#ffffff', 0);
    streak.value = row;
    if (!r) {
      fill.value = undefined;
      say(t('There was none here'), 'no');
      return burst('#ff8a6b', 0);
    }
    const how = r.exact ? 'exact' : r.far ? 'off' : 'good';
    fill.value = { k: ++k, ms: r.long * 1000, how };
    say(
      r.exact
        ? t('Spot on!')
        : r.far
          ? t(r.off < 0 ? 'Too early' : 'Too late')
          : t(r.off < 0 ? 'A little early' : 'A little late'),
      how,
    );
    burst(
      r.exact ? '#ffc247' : r.far ? '#c4b0ff' : '#5fe0c0',
      r.exact ? 16 + Math.min(20, row * 2) : r.far ? 0 : 6,
    );
  },
  /** The finger went up: whether the note had its length; null if it is too short for that */
  freed(r: { well: boolean; short: boolean } | null) {
    fill.value = undefined;
    if (!r || p.quiet) return;
    if (r.well) {
      say(t('Its whole length!'), 'exact');
      const b = pad.value?.getBoundingClientRect();
      if (b) burst('#ffc247', 14, b.width - 26, b.height / 2);
    } else say(r.short ? t('Hold it longer') : t('Let go sooner'), 'good');
  },
  /** A note went by without anybody */
  missed: () => (streak.value = 0),
});
function press(e: PointerEvent) {
  if (!pad.value) return;
  const b = pad.value.getBoundingClientRect();
  pad.value.setPointerCapture(e.pointerId);
  spot = { x: e.clientX - b.left, y: e.clientY - b.top };
  touch(e.timeStamp);
}
function touch(at: number) {
  if (!p.over || p.is !== 'ready') sound.hit();
  down.value = p.is !== 'ready';
  strike();
  emit('press', at);
}
/** The skin gives where the finger falls, or in the middle */
const skin = ref<HTMLElement>();
function strike() {
  if (p.over && p.is === 'ready') return;
  let x = 0.5,
    y = 0.5;
  const b = skin.value?.getBoundingClientRect(),
    o = pad.value?.getBoundingClientRect();
  if (spot && b && o) {
    x = (spot.x + o.left - b.left) / b.width - 0.5;
    y = (spot.y + o.top - b.top) / b.height - 0.5;
    const far = Math.max(1, Math.hypot(x, y) / 0.36);
    x = 0.5 + x / far;
    y = 0.5 + y / far;
  }
  blow.value = { k: ++k, x, y };
  if (settings.buzz) navigator.vibrate?.(8);
}
function lift(at: number) {
  if (!down.value) return;
  down.value = false;
  emit('lift', at);
}
function tap(at: number) {
  spot = null;
  touch(at);
}
function key(e: KeyboardEvent) {
  if (e.code !== 'Space' || (p.over && p.is === 'ready')) return;
  if (e.target instanceof HTMLElement && e.target.closest('button:not(.pad), input')) return;
  e.preventDefault();
  if (e.type === 'keyup') lift(e.timeStamp);
  else if (!e.repeat) tap(e.timeStamp);
}
onMounted(() => {
  const fit = () => {
    const b = pad.value!;
    wide.value = Math.floor(Math.min(b.clientWidth, b.clientHeight * look.value.wide));
  };
  fit();
  room = new ResizeObserver(fit);
  room.observe(pad.value!);
  watch(look, () => {
    fit();
    sound.load();
  });
  window.addEventListener('keydown', key);
  window.addEventListener('keyup', key);
});
onBeforeUnmount(() => {
  sound.leave();
  room?.disconnect();
  window.removeEventListener('keydown', key);
  window.removeEventListener('keyup', key);
  sparks?.end();
});
</script>
<template>
  <button
    ref="pad"
    class="pad"
    :class="[is, { down, warm: streak >= 4, hot: streak >= 8 }]"
    :disabled="over && is === 'ready'"
    @pointerdown="press"
    @pointerup="lift($event.timeStamp)"
    @pointercancel="lift($event.timeStamp)"
    @keydown.enter.prevent="$event.repeat || tap($event.timeStamp)"
    @keyup.enter.prevent="lift($event.timeStamp)"
    @contextmenu.prevent
  >
    <span class="drum" :style="size">
      <span :key="`b${blow?.k ?? 0}`" class="body" :class="{ struck: blow }">
        <img :src="look.src" alt="" draggable="false" />
        <img class="hide" :src="look.src" alt="" draggable="false" />
      </span>
      <span ref="skin" class="skin">
        <i v-if="fill" :key="fill.k" class="fill" :class="fill.how" :style="{ '--ms': `${fill.ms}ms` }" />
        <span
          v-if="blow"
          :key="blow.k"
          class="blow"
          :style="{ left: `${blow.x * 100}%`, top: `${blow.y * 100}%` }"
          ><i /><i
        /></span>
      </span>
    </span>
    <span v-if="streak >= 3" :key="streak" class="sk num">×{{ streak }}</span>
    <canvas ref="canvas" aria-hidden="true" />
    <!-- What it says is over the sparks -->
    <span class="drum over" :style="size">
      <span class="on-it"
        ><b v-if="is === 'ready'"
          >{{ over ? t('Done') : t('Touch to begin')
          }}<small v-if="!over">{{ t('or the space bar') }}</small></b
        ><b v-else-if="is === 'count'" :key="`n${n}`" class="n">{{ n || '…' }}</b
        ><b v-else-if="word" :key="word.k" class="wd" :class="word.how">{{ word.text }}</b
        ><b v-else>{{ t('Strike here') }}</b></span
      >
    </span>
  </button>
</template>
<style scoped>
.pad {
  position: relative;
  display: grid;
  place-items: center;
  width: 100%;
  height: clamp(190px, 34vh, 320px);
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
  -webkit-tap-highlight-color: transparent;
}
.drum {
  position: relative;
  display: block;
  filter: drop-shadow(0 10px 10px #0006);
}
.pad > .drum {
  grid-area: 1 / 1;
}
.pad > .over {
  filter: none;
  pointer-events: none;
}
.pad:disabled .drum {
  opacity: 0.55;
}
.body,
.body img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
/* The skin once more, on its own, for it to move and the drum not */
.hide {
  clip-path: ellipse(
    calc(var(--rx) * 97%) calc(var(--ry) * 97%) at calc(var(--x) * 100%) calc(var(--y) * 100%)
  );
  transform-origin: calc(var(--x) * 100%) calc(var(--y) * 100%);
}
.struck {
  animation: sink 0.24s ease-out;
}
.struck .hide {
  animation: shake 0.34s ease-out;
}
@keyframes sink {
  18% {
    transform: translateY(3.5%) scale(0.985);
  }
  55% {
    transform: translateY(-1%);
  }
}
@keyframes shake {
  14% {
    transform: translateY(2.2%) scale(0.955);
  }
  34% {
    transform: translateY(-0.8%) scale(1.02);
  }
  56% {
    transform: scale(0.988);
  }
  78% {
    transform: scale(1.006);
  }
}
.skin {
  position: absolute;
  left: calc((var(--x) - var(--rx)) * 100%);
  top: calc((var(--y) - var(--ry)) * 100%);
  width: calc(var(--rx) * 200%);
  height: calc(var(--ry) * 200%);
  overflow: hidden;
  border-radius: 50%;
}
/* Where it was struck it goes in, and two waves leave from there */
.blow {
  position: absolute;
  width: 0;
  height: 0;
}
.blow::before,
.blow i {
  content: '';
  position: absolute;
  left: -2.6em;
  top: -2em;
  width: 5.2em;
  height: 4em;
  border-radius: 50%;
}
.blow::before {
  background: radial-gradient(closest-side, #4a2606b0, #4a260655 45%, #4a260600);
  animation: dent 0.3s ease-out both;
}
.blow i {
  border: 0.16em solid #6b3d1266;
  animation: wave 0.42s ease-out both;
}
.blow i + i {
  animation-delay: 0.09s;
}
@keyframes dent {
  from {
    transform: scale(0.55);
  }
  to {
    opacity: 0;
  }
}
@keyframes wave {
  from {
    opacity: 1;
    transform: scale(0.15);
  }
  to {
    opacity: 0;
    transform: scale(1.7);
  }
}
/* The light grows for as long as the note lasts: when it gets to the rim, the note is over, and it goes away by itself */
.fill {
  position: absolute;
  inset: 0;
  border: 0.22em solid #0f8a74;
  border-radius: 50%;
  background: #35c3a455;
  animation:
    grow var(--ms) linear both,
    ebb 0.3s var(--ms) ease-in forwards;
}
.fill.exact {
  border-color: #e08700;
  background: #ffb02e77;
}
.fill.off {
  border-color: #7458c4;
  background: #8d78cf55;
}
@keyframes ebb {
  to {
    opacity: 0;
  }
}
@keyframes grow {
  from {
    transform: scale(0.06);
  }
}
.on-it {
  position: absolute;
  left: 50%;
  top: calc(var(--y) * 100%);
  display: grid;
  place-items: center;
  width: 86%;
  transform: translate(-50%, -50%);
  color: #43240b;
  text-align: center;
  font: 800 1em/1.1 var(--display);
}
small {
  display: block;
  margin-top: 0.3em;
  font: 600 max(13px, 0.52em) / 1.2 var(--body);
}
.n {
  font-size: 3em;
  line-height: 1;
  color: #8f1d1d;
  animation: hit 0.2s var(--ease);
}
.wd {
  font-size: 1.06em;
  animation: hit 0.2s var(--ease);
}
.wd.exact {
  color: #7a3d00;
}
.wd.good {
  color: #0a5145;
}
.wd.off {
  color: #4c338c;
}
.wd.no {
  color: #a02414;
}
.sk {
  position: absolute;
  top: 4px;
  right: 6px;
  font: 800 28px/1 var(--display);
  color: var(--gold);
  animation: hit 0.2s var(--ease);
}
.hot .drum:not(.over) {
  filter: drop-shadow(0 0 16px #ffb02ea0);
}
canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
@keyframes hit {
  from {
    transform: scale(1.3);
  }
}
@media (prefers-reduced-motion: reduce) {
  .n,
  .wd,
  .sk,
  .struck,
  .struck .hide,
  .blow i {
    animation: none;
  }
  .blow i {
    display: none;
  }
}
@media (hover: none) {
  small {
    display: none;
  }
}
</style>
