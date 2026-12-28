<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref } from 'vue';
import { t, tone } from '../core/i18n';
import { Sparks } from './sparks';
/** Seven white keys and five black ones, as wide as the screen: what is asked is which note it is, and in which octave does not matter.
 *  It shows how each touch went, on the key itself; what is right is decided by whoever uses it. */
defineProps<{
  /** the one that it is, when it has to be told */ lit?: number;
  /** how much has been read, from 0 to 1 */ done?: number;
}>();
const emit = defineEmits<{ tap: [pc: number] }>();
type How = 'yes' | 'off' | 'no';
const WHITE = [0, 2, 4, 5, 7, 9, 11],
  NAMES = 'CDEFGAB',
  /** each black one, over the line after this white one */ BLACK: [pc: number, after: number][] = [
    [1, 1],
    [3, 2],
    [6, 4],
    [8, 5],
    [10, 6],
  ],
  BLACKS = ['C♯/D♭', 'D♯/E♭', 'F♯/G♭', 'G♯/A♭', 'A♯/B♭'],
  /** the keys of a computer, as they lie on it */ CODES =
    'KeyA KeyW KeyS KeyE KeyD KeyF KeyT KeyG KeyY KeyH KeyU KeyJ'.split(' '),
  /** every so many in a row, the whole keyboard goes down in a wave */ WAVE = 10;
const said = (x: string) => x.split('/').map(tone).join(' / ');
/** Where the middle of a key is, in hundredths of the width */
const middle = (pc: number) => {
  const b = BLACK.find((x) => x[0] === pc);
  return ((b ? b[1] : WHITE.indexOf(pc) + 0.5) * 100) / 7;
};
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches,
  canvas = ref<HTMLCanvasElement>(),
  /** how the last touch of each key went, while it is seen */ marks = reactive<
    Record<number, { how: How; k: number } | undefined>
  >({}),
  down = reactive(new Set<number>()),
  /** the names that go up from their key */ names = ref<{ k: number; x: number; text: string; how: How }[]>(
    [],
  ),
  row = ref(0),
  wave = ref(0);
let sparks: Sparks | null = null,
  k = 0,
  timers: number[] = [];
const later = (ms: number, f: () => void) => timers.push(window.setTimeout(f, ms));
function show(pc: number, how: How, ms: number) {
  const mine = ++k;
  marks[pc] = { how, k: mine };
  later(ms, () => marks[pc]?.k === mine && (marks[pc] = undefined));
}
const burst = (pc: number, colour: string, many: number) => {
  const c = canvas.value;
  if (!c) return;
  sparks ??= new Sparks(c, calm);
  sparks.burst(
    (c.clientWidth * middle(pc)) / 100,
    c.clientHeight * (BLACK.some((x) => x[0] === pc) ? 0.5 : 0.72),
    colour,
    many,
  );
};
defineExpose({
  /** It was that one: what it is called there, and how many go in a row. `off`: in time with the music, but too soon or too late */
  right(pc: number, name: string, many: number, off = false) {
    const how = off ? 'off' : 'yes';
    show(pc, how, 620);
    row.value = many;
    const mine = k;
    names.value = [...names.value.slice(-3), { k: mine, x: middle(pc), text: name, how }];
    later(800, () => (names.value = names.value.filter((x) => x.k !== mine)));
    burst(pc, off ? '#c4b0ff' : many >= WAVE ? '#ffc247' : '#5fe0a0', off ? 0 : 8 + Math.min(16, many));
    if (many && many % WAVE === 0) wave.value++;
  },
  wrong(pc: number) {
    show(pc, 'no', 900);
    row.value = 0;
  },
  /** One went by without anybody */
  missed: () => (row.value = 0),
});
function tap(pc: number) {
  down.add(pc);
  later(130, () => down.delete(pc));
  emit('tap', pc);
}
function key(e: KeyboardEvent) {
  const pc = CODES.indexOf(e.code);
  if (pc < 0 || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  e.preventDefault();
  tap(pc);
}
onMounted(() => window.addEventListener('keydown', key));
onBeforeUnmount(() => {
  window.removeEventListener('keydown', key);
  timers.forEach(clearTimeout);
  sparks?.end();
});
</script>
<template>
  <div class="ok" role="group" :aria-label="t('Keyboard')" @contextmenu.prevent>
    <!-- The board over the keys, as in a piano of a hundred years ago: who made it, and how it is going -->
    <div class="fall" aria-hidden="true">
      <span class="gilt">Tutti</span
      ><b v-if="row > 1" :key="row" class="row num" :class="{ hot: row >= WAVE }">×{{ row }}</b>
      <i v-if="done !== undefined" class="inlay" :style="{ transform: `scaleX(${done})` }" />
    </div>
    <div :key="wave" class="keys" :class="{ wave }">
      <button
        v-for="(pc, i) in WHITE"
        :key="pc"
        class="w"
        :class="[marks[pc]?.how, { lit: lit === pc, down: down.has(pc) }]"
        :style="{ '--i': pc }"
        @pointerdown.prevent="tap(pc)"
        @keydown.enter.prevent="tap(pc)"
      >
        <span>{{ tone(NAMES[i]) }}</span><svg
          v-if="marks[pc]?.how === 'no'"
          :key="marks[pc]!.k"
          class="x"
          viewBox="0 0 40 40"
          aria-hidden="true"
        >
          <path d="M8 7C15 15 25 25 33 34" />
          <path d="M33 6C25 14 15 26 7 34" />
        </svg></button
      ><button
        v-for="([pc, n], i) in BLACK"
        :key="pc"
        class="b"
        :class="[marks[pc]?.how, { lit: lit === pc, down: down.has(pc) }]"
        :style="{ left: `${(n * 100) / 7}%`, '--i': pc }"
        :aria-label="said(BLACKS[i])"
        @pointerdown.prevent="tap(pc)"
        @keydown.enter.prevent="tap(pc)"
      >
        <!-- Its two names: whoever does not know the piano has to find it too -->
        <small v-for="x in BLACKS[i].split('/')" :key="x" aria-hidden="true">{{ tone(x) }}</small>
        <svg
          v-if="marks[pc]?.how === 'no'"
          :key="marks[pc]!.k"
          class="x"
          viewBox="0 0 40 40"
          aria-hidden="true"
        >
          <path d="M8 7C15 15 25 25 33 34" />
          <path d="M33 6C25 14 15 26 7 34" />
        </svg>
      </button>
      <b
        v-for="x in names"
        :key="x.k"
        class="up"
        :class="x.how"
        :style="{ left: `${x.x}%` }"
        aria-hidden="true"
        >{{ x.text }}</b
      >
      <canvas ref="canvas" aria-hidden="true" />
    </div>
  </div>
</template>
<style scoped>
.ok {
  display: flex;
  flex-direction: column;
  height: clamp(150px, 25vh, 230px);
  padding: 0 7px 7px;
  border-radius: 10px 10px 16px 16px;
  /* black lacquer, with the light of the room on its edge */
  background: linear-gradient(#3a3036, #17131a 10px, #0d0b10);
  box-shadow:
    inset 0 1px 0 #ffffff40,
    inset 0 0 0 1px #00000080,
    0 6px 18px #0006;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}
.fall {
  position: relative;
  display: flex;
  flex: none;
  align-items: center;
  justify-content: center;
  height: 27px;
  /* and the red felt where the keys go in */
  border-bottom: 4px solid #7d1f2b;
}
.gilt {
  font:
    italic 700 15px/1 Georgia,
    'Times New Roman',
    serif;
  letter-spacing: 0.06em;
  color: #d9b36a;
}
.row {
  position: absolute;
  right: 8px;
  font: 800 18px/1 var(--display);
  color: #8ff0c0;
  animation: hit 0.22s var(--ease);
}
.row.hot {
  color: #ffcf70;
}
.inlay {
  position: absolute;
  inset: auto 0 -4px;
  height: 4px;
  transform-origin: left;
  background: #e2b65f;
  transition: transform 0.25s;
}
.keys {
  position: relative;
  display: flex;
  flex: 1;
  min-height: 0;
  gap: 2px;
}
button {
  position: relative;
  padding: 0;
}
.w {
  display: flex;
  flex: 1;
  min-width: 0;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 11px;
  border-radius: 1px 1px 8px 8px;
  background:
    linear-gradient(#0000 calc(100% - 9px), #c9bda5 calc(100% - 8px), #b5a88e),
    linear-gradient(#6b6257, #ddd5c6 9%, #f7f2e6 34%, #fffdf6);
  box-shadow:
    inset 1px 0 0 #fff,
    inset -1px 0 0 #0000001f;
  color: #4a4136;
  font: 700 18px/1 var(--display);
  transform-origin: 50% 0;
}
.b {
  position: absolute;
  top: 0;
  z-index: 1;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding-bottom: 19px;
  width: 10.4%;
  min-width: 40px;
  height: 59%;
  margin-left: calc(max(10.4%, 40px) / -2);
  border-radius: 0 0 6px 6px;
  background:
    linear-gradient(#0000 calc(100% - 15px), #3c3a44 calc(100% - 14px), #17161b),
    linear-gradient(90deg, #0a090c, #4a4853 14%, #26252c 30%, #1c1b21 78%, #050506);
  box-shadow:
    0 6px 7px #0009,
    3px 3px 5px #0006;
  transform-origin: 50% 0;
}
.b small {
  display: block;
  color: #d9d2e4;
  font: 700 12.5px/1.25 var(--display);
  text-align: center;
}
/* A key that goes down: its front edge is hidden, and its shadow gets shorter */
.w.down,
.w:active {
  background:
    linear-gradient(#0000 calc(100% - 3px), #b5a88e calc(100% - 2px)),
    linear-gradient(#4e473e, #cfc6b5 12%, #ece5d6 40%, #f3eddf);
  box-shadow:
    inset 0 7px 9px #0004,
    inset 2px 0 3px #0002;
}
.w.down span,
.w:active span {
  transform: translateY(4px);
}
.b.down,
.b:active {
  height: 57.5%;
  box-shadow: 0 2px 3px #0009;
}
.w.lit {
  background: linear-gradient(#b98a2b, #ffe3a6 14%, #ffc247);
}
.b.lit {
  background: linear-gradient(#ffc247, #c67a0b);
}
.w.yes {
  background: linear-gradient(#2c8a5d, #a9efcb 14%, #4fd39a);
  color: #0c3b26;
}
.b.yes {
  background: linear-gradient(#1f7a50, #45d194);
}
.w.off {
  background: linear-gradient(#5a4793, #ddd2ff 14%, #a992ee);
}
.b.off {
  background: linear-gradient(#5a4793, #a992ee);
}
.w.no {
  background: linear-gradient(#8f3a28, #ffd9cd 14%, #ffb09b);
  animation: shake 0.32s;
}
.b.no {
  background: linear-gradient(#6e2415, #c4553a);
  animation: shake 0.32s;
}
/* A cross made with two strokes of a pencil, one after the other */
.x {
  position: absolute;
  left: 50%;
  bottom: 34px;
  width: min(46px, 92%);
  transform: translateX(-50%);
  overflow: visible;
  pointer-events: none;
  animation: gone 0.9s forwards;
}
.b .x {
  bottom: 52px;
}
.x path {
  fill: none;
  stroke: #c22d12;
  stroke-width: 6;
  stroke-linecap: round;
  stroke-dasharray: 42;
  stroke-dashoffset: 42;
  animation: draw 0.13s ease-out forwards;
}
.b .x path {
  stroke: #ffe7df;
}
.x path + path {
  animation-delay: 0.12s;
}
/* The name of what was right goes up from its key */
.up {
  position: absolute;
  top: 34%;
  z-index: 2;
  padding: 3px 9px 5px;
  border-radius: 9px;
  background: #0f5236;
  color: #d8ffea;
  font: 800 21px/1 var(--display);
  pointer-events: none;
  animation: up 0.8s ease-out forwards;
}
.up.off {
  background: #46357c;
  color: #ece5ff;
}
canvas {
  position: absolute;
  inset: 0;
  z-index: 2;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
/* Ten in a row: the keys go down one after another, from one end to the other */
.wave button {
  animation: dip 0.26s calc(var(--i) * 34ms) ease-in-out;
}
@keyframes dip {
  50% {
    filter: brightness(1.04) sepia(0.7) saturate(2.4) hue-rotate(-8deg);
    transform: scaleY(0.955);
  }
}
@keyframes up {
  from {
    transform: translate(-50%, 26px) scale(0.6);
    opacity: 0;
  }
  22% {
    transform: translate(-50%, 0) scale(1.08);
    opacity: 1;
  }
  65% {
    opacity: 1;
  }
  to {
    transform: translate(-50%, -26px);
    opacity: 0;
  }
}
@keyframes draw {
  to {
    stroke-dashoffset: 0;
  }
}
@keyframes gone {
  70% {
    opacity: 1;
  }
  to {
    opacity: 0;
  }
}
@keyframes shake {
  20%,
  60% {
    transform: translateX(-3px);
  }
  40%,
  80% {
    transform: translateX(3px);
  }
}
@keyframes hit {
  from {
    transform: scale(1.5);
  }
}
@media (prefers-reduced-motion: reduce) {
  .wave button,
  .w.no,
  .b.no,
  .row {
    animation: none;
  }
  .up {
    animation-name: gone;
    transform: translateX(-50%);
  }
}
</style>
