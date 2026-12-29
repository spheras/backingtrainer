<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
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
import { settings } from '../core/state';
import type { player } from './player';
import Drum from './Drum.vue';
/** Where a rhythm is tapped, with a finger or with the space bar. Only where each note begins counts, unless `hold` or whoever plays wants its length too. The metronome counts first, and goes on under it.
 *  It says how it goes while it goes, but never what comes: that is what has to be read. */
const p = defineProps<{
  of: Rhythm;
  grade: Grade;
  play: ReturnType<typeof player>;
  /** no more tries */ over?: boolean;
  /** quarters a minute, if it is not the pace of the grade */ bpm?: number;
  /** the metronome is not heard from here to here, in quarters */ hush?: [number, number];
  /** nothing is said until the end: an exam */ quiet?: boolean;
  /** each note is held for as long as it lasts: that is what is being learnt */ hold?: boolean;
}>();
const emit = defineEmits<{
  done: [Tapped, Trace];
  /** how each note went, as they go by */ live: [How[]];
}>();
type Is = 'ready' | 'count' | 'on';
const is = ref<Is>('ready'),
  /** the beat that is being counted, and the one that sounds */ n = ref(0),
  beat = ref(-1),
  drum = ref<InstanceType<typeof Drum>>();
const holds = computed(() => p.hold || settings.lengths);
let from = 0,
  taps: [down: number, up: number][] = [],
  timers: number[] = [],
  live: Live | null = null,
  frame = 0;
const h = computed(() => ({ ...soundOf(p.of, p.grade), ...(p.bpm && { bpm: p.bpm }), hush: p.hush })),
  each = computed(() => ((h.value.ticks ?? 1) * 60) / h.value.bpm);
const clear = () => {
  timers.forEach(clearTimeout);
  timers = [];
  cancelAnimationFrame(frame);
};
async function begin() {
  clear();
  taps = [];
  n.value = 0;
  beat.value = -1;
  is.value = 'count';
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
      drawn = trace(want, taps, x, near, holds.value);
    if (x.ok > x.of / 2) usual = x.late;
    emit('done', x, drawn);
  });
}
/** The beat, and the notes that nobody played */
function follow() {
  frame = requestAnimationFrame(follow);
  const now = (performance.now() - from) / 1000,
    // An upbeat begins inside a bar, and perhaps inside a beat
    b = now < 0 ? -1 : Math.floor(now / each.value + ((h.value.count ?? 0) % (h.value.bar ?? 4)) + 1e-6);
  if (b !== beat.value) beat.value = b;
  if (live?.pass(now).length) {
    drum.value?.missed();
    tell();
  }
}
const tell = () => !p.quiet && emit('live', [...live!.how]);
function tap(at: number) {
  if (is.value === 'ready') {
    if (!p.over) void begin();
    return;
  }
  // What comes before the last tick is only a foot that is counting
  if (at < from - each.value * 400 || !live) return;
  const s = (at - from) / 1000;
  taps.push([s, Infinity]);
  drum.value?.hit(live.down(s), live.streak);
  tell();
}
/** The finger goes up: the note is over */
function lift(at: number) {
  const last = taps[taps.length - 1];
  if (!last || last[1] < Infinity) return;
  last[1] = Math.max(last[0] + 0.02, (at - from) / 1000);
  const r = live?.up(last[1]);
  if (holds.value) drum.value?.freed(r ?? null);
}
onBeforeUnmount(clear);
</script>
<script lang="ts">
/** How late the taps come on this device: what has been learnt of it goes on to the next rhythm */
let usual = 0;
</script>
<template>
  <div class="tp">
    <Drum :is="is" ref="drum" :n="n" :over="over" :quiet="quiet" @press="tap" @lift="lift" />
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
</style>
