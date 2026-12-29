<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { Sparks } from './sparks';
/** The drum: a large pad that is touched, or the space bar. It says how each note went, and nothing else: who counts and who judges is whoever uses it.
 *  Nothing sounds under the finger: a tablet always takes some thousandths of a second, and a note that comes after the finger that made it puts one off
 *  the beat. The pad fills instead, for as long as the note lasts. */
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
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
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
  down.value = p.is !== 'ready';
  emit('press', at);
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
  window.addEventListener('keydown', key);
  window.addEventListener('keyup', key);
});
onBeforeUnmount(() => {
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
    <i v-if="fill" :key="fill.k" class="fill" :class="fill.how" :style="{ '--ms': `${fill.ms}ms` }" />
    <b v-if="is === 'ready'"
      >{{ over ? t('Done') : t('Touch to begin') }}<small v-if="!over">{{ t('or the space bar') }}</small></b
    ><b v-else-if="is === 'count'" class="n">{{ n || '…' }}</b
    ><b v-else-if="word" :key="word.k" class="wd" :class="word.how">{{ word.text }}</b
    ><b v-else>{{ t('Tap here') }}</b>
    <span v-if="streak >= 3" :key="streak" class="sk num">×{{ streak }}</span>
    <canvas ref="canvas" aria-hidden="true" />
  </button>
</template>
<style scoped>
.pad {
  position: relative;
  display: grid;
  place-items: center;
  width: 100%;
  height: clamp(150px, 27vh, 230px);
  overflow: hidden;
  border-radius: 28px;
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--line);
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
  font: 700 24px/1.2 var(--display);
  transition: box-shadow 0.35s;
}
.pad > b {
  position: relative;
  text-align: center;
}
small {
  display: block;
  margin-top: 6px;
  font: 500 15px var(--body);
  color: var(--dim);
}
.n {
  font-size: 76px;
  color: var(--gold);
}
.on {
  background: #1d3f46;
  color: #fff;
  box-shadow: inset 0 0 0 3px #ffffff30;
}
.warm {
  box-shadow: inset 0 0 0 4px #ffb02e80;
}
.hot {
  box-shadow:
    inset 0 0 0 5px #ffb02e,
    inset 0 0 46px #ffb02e55;
}
.on.down {
  background: #245159;
}
/* The note grows for as long as it lasts. At the other side it is time to let go, and it goes away by itself */
.fill {
  position: absolute;
  inset: 0;
  transform-origin: left;
  background: linear-gradient(90deg, #2f8f7c, #43c2a4);
  animation:
    grow var(--ms) linear both,
    ebb 0.35s var(--ms) ease-in forwards;
}
.fill.exact {
  background: linear-gradient(90deg, #c67a0b, #f7a824);
}
.fill.off {
  background: linear-gradient(90deg, #5a4793, #8d78cf);
}
@keyframes ebb {
  to {
    opacity: 0;
  }
}
@keyframes grow {
  from {
    transform: scaleX(0.02);
  }
}
.wd {
  font-size: clamp(26px, 7vw, 38px);
  text-shadow: 0 2px 10px #0008;
  animation: hit 0.2s var(--ease);
}
.wd.exact {
  color: #ffe3a6;
}
.wd.off {
  color: #d9cdff;
}
.wd.no {
  color: #ffb39c;
}
.sk {
  position: absolute;
  top: 12px;
  right: 18px;
  font: 800 26px/1 var(--display);
  color: #ffd98a;
  text-shadow: 0 2px 8px #0008;
  animation: hit 0.2s var(--ease);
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
  .wd,
  .sk {
    animation: none;
  }
}
@media (hover: none) {
  small {
    display: none;
  }
}
</style>
