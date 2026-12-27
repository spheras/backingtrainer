<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import { soundOf, type Grade } from '../core/exam';
import {
  judge,
  length,
  Live,
  NEAR,
  spans,
  trace,
  type How,
  type Rhythm,
  type Tapped,
  type Trace,
} from '../core/rhythm';
import { settings, speaker } from '../core/state';
import type { player } from './player';
import { Sparks } from './sparks';
import { tones } from './tones';
/** Where a rhythm is tapped, with a finger or with the space bar, each note for as long as it lasts. The metronome counts first, and goes on under it.
 *  It says how it goes while it goes, but never what comes: that is what has to be read. */
const p = defineProps<{
  of: Rhythm;
  grade: Grade;
  play: ReturnType<typeof player>;
  /** no more tries */ over?: boolean;
  /** quarters a minute, if it is not the pace of the grade */ bpm?: number;
  /** nothing is said until the end: an exam */ quiet?: boolean;
}>();
const emit = defineEmits<{
  done: [Tapped, Trace];
  /** how each note went, as they go by */ live: [How[]];
}>();
type Is = 'ready' | 'count' | 'on';
const is = ref<Is>('ready'),
  /** the beat that is being counted, and the one that sounds */ n = ref(0),
  beat = ref(-1),
  hits = ref(0),
  down = ref(false),
  streak = ref(0),
  word = ref<{ text: string; how: string; k: number }>(),
  /** the note under the finger: it fills the pad in what it lasts */ fill = ref<{
    k: number;
    ms: number;
    how: How;
  }>(),
  canvas = ref<HTMLCanvasElement>(),
  pad = ref<HTMLElement>();
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches,
  sound = tones(6),
  NOTE = 71;
let from = 0,
  taps: [down: number, up: number][] = [],
  timers: number[] = [],
  live: Live | null = null,
  sparks: Sparks | null = null,
  frame = 0,
  k = 0;
const h = computed(() => ({ ...soundOf(p.of, p.grade), ...(p.bpm && { bpm: p.bpm }) })),
  each = computed(() => ((h.value.ticks ?? 1) * 60) / h.value.bpm),
  /** under the finger, if it can be on time: a wireless loudspeaker cannot */ sings = computed(
    () => !p.quiet && settings.tapSound && (speaker.value.delay ?? 0) < 0.08,
  );
const clear = () => {
  timers.forEach(clearTimeout);
  timers = [];
  cancelAnimationFrame(frame);
};
const say = (text: string, how: string) => {
  if (!p.quiet) word.value = { text, how, k: ++k };
};
async function begin() {
  clear();
  taps = [];
  hits.value = n.value = streak.value = 0;
  beat.value = -1;
  word.value = fill.value = undefined;
  is.value = 'count';
  if (sings.value) sound.ready([NOTE]);
  const at = await p.play.play(h.value, true).catch(() => null);
  if (!at) return void (is.value = 'ready');
  from = at.from;
  const q = 60 / h.value.bpm,
    want = spans(p.of).map(([a, d]): [number, number] => [a * q, d * q]),
    near = NEAR[p.grade];
  live = new Live(want, near, usual);
  /* for the automatic checks */ (window as unknown as { __tap: object }).__tap = { from, want };
  const wait = (ms: number, f: () => void) =>
    timers.push(window.setTimeout(f, Math.max(0, ms - performance.now())));
  const bar = h.value.bar ?? 4;
  for (let i = 0; i < (h.value.count ?? 0); i++)
    wait(at.count + i * each.value * 1000, () => (n.value = (i % bar) + 1));
  wait(from - each.value * 400, () => {
    is.value = 'on';
    frame = requestAnimationFrame(follow);
  });
  wait(from + length(p.of) * q * 1000 + 450, () => {
    lift(performance.now());
    cancelAnimationFrame(frame);
    is.value = 'ready';
    const x = judge(
        want.map((w) => w[0]),
        taps.map((y) => y[0]),
        near,
      ),
      drawn = trace(want, taps, x, near);
    if (x.ok > x.of / 2) usual = x.late;
    emit('done', x, drawn);
  });
}
/** The beat, and the notes that nobody played */
function follow() {
  frame = requestAnimationFrame(follow);
  const now = (performance.now() - from) / 1000,
    b = Math.floor(now / each.value);
  if (b !== beat.value) beat.value = b;
  if (live?.pass(now).length) {
    streak.value = 0;
    tell();
  }
}
const tell = () => !p.quiet && emit('live', [...live!.how]);
function tap(at: number, x?: number, y?: number) {
  if (is.value === 'ready') {
    if (!p.over) void begin();
    return;
  }
  down.value = true;
  // What comes before the last tick is only a foot that is counting
  if (at < from - each.value * 400 || !live) return;
  const s = (at - from) / 1000;
  taps.push([s, Infinity]);
  hits.value++;
  if (sings.value) void sound.touch(NOTE);
  const r = live.down(s),
    box = pad.value!.getBoundingClientRect(),
    [cx, cy] = [
      x === undefined ? box.width / 2 : x - box.left,
      y === undefined ? box.height / 2 : y - box.top,
    ];
  streak.value = p.quiet ? 0 : live.streak;
  sparks ??= new Sparks(canvas.value!, calm);
  if (p.quiet) return sparks.burst(cx, cy, '#ffffff', 0);
  if (!r) {
    fill.value = undefined;
    say(t('There was none here'), 'no');
    return sparks.burst(cx, cy, '#ff8a6b', 0);
  }
  fill.value = { k: ++k, ms: r.long * 1000, how: r.exact ? 'exact' : 'good' };
  say(
    r.exact ? t('Spot on!') : r.off < 0 ? t('A little early') : t('A little late'),
    r.exact ? 'exact' : 'good',
  );
  sparks.burst(cx, cy, r.exact ? '#ffc247' : '#5fe0c0', r.exact ? 16 + Math.min(20, live.streak * 2) : 6);
  tell();
}
/** The finger goes up: the note is over */
function lift(at: number) {
  down.value = false;
  const last = taps[taps.length - 1];
  if (!last || last[1] < Infinity) return;
  last[1] = Math.max(last[0] + 0.02, (at - from) / 1000);
  sound.hush();
  const r = live?.up(last[1]);
  fill.value = undefined;
  if (!r || p.quiet) return;
  if (r.well) {
    say(t('Its whole length!'), 'exact');
    const b = pad.value!.getBoundingClientRect();
    sparks?.burst(b.width - 26, b.height / 2, '#ffc247', 14);
  } else say(r.short ? t('Hold it longer') : t('Let go sooner'), 'good');
}
function key(e: KeyboardEvent) {
  if (e.code !== 'Space' || p.over) return;
  if (e.target instanceof HTMLElement && e.target.closest('button:not(.pad), input')) return;
  e.preventDefault();
  if (e.type === 'keyup') lift(e.timeStamp);
  else if (!e.repeat) tap(e.timeStamp);
}
function press(e: PointerEvent) {
  pad.value!.setPointerCapture(e.pointerId);
  tap(e.timeStamp, e.clientX, e.clientY);
}
onMounted(() => {
  window.addEventListener('keydown', key);
  window.addEventListener('keyup', key);
});
onBeforeUnmount(() => {
  window.removeEventListener('keydown', key);
  window.removeEventListener('keyup', key);
  sparks?.end();
  clear();
});
</script>
<script lang="ts">
/** How late the taps come on this device: what has been learnt of it goes on to the next rhythm */
let usual = 0;
</script>
<template>
  <div class="tp">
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
      <i
        v-if="fill"
        :key="fill.k"
        class="fill"
        :class="fill.how"
        :style="{ animationDuration: `${fill.ms}ms` }"
      />
      <b v-if="is === 'ready'"
        >{{ over ? t('Done') : t('Touch to begin')
        }}<small v-if="!over">{{ t('or the space bar') }}</small></b
      ><b v-else-if="is === 'count'" class="n">{{ n || '…' }}</b
      ><b v-else-if="word" :key="word.k" class="wd" :class="word.how">{{ word.text }}</b
      ><b v-else>{{ t('Tap here') }}</b>
      <span v-if="streak >= 3" :key="streak" class="sk num">×{{ streak }}</span>
      <canvas ref="canvas" aria-hidden="true" />
    </button>
    <p class="bt" aria-hidden="true">
      <i
        v-for="i in Math.round(h.bar ?? 4)"
        :key="i"
        :class="{ now: is === 'on' ? beat >= 0 && beat % Math.round(h.bar ?? 4) === i - 1 : n === i }"
      />
    </p>
  </div>
</template>
<style scoped>
.tp {
  display: grid;
  gap: 12px;
}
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
/* The note grows for as long as it lasts: at the other side, it is time to let go */
.fill {
  position: absolute;
  inset: 0;
  transform-origin: left;
  background: linear-gradient(90deg, #2f8f7c, #43c2a4);
  animation: grow linear both;
}
.fill.exact {
  background: linear-gradient(90deg, #c67a0b, #f7a824);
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
.bt {
  display: flex;
  justify-content: center;
  gap: 14px;
  height: 14px;
}
.bt i {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: var(--line);
}
.bt i:first-child {
  width: 14px;
  height: 14px;
  margin-top: -1.5px;
}
.bt .now {
  background: var(--amber);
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
