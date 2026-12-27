<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import { soundOf, type Grade } from '../core/exam';
import { judge, NEAR, onsets, type Rhythm, type Tapped } from '../core/rhythm';
import type { player } from './player';
/** Where a rhythm is tapped, with a finger or with the space bar. The metronome counts first, and goes on under it. */
const p = defineProps<{
  of: Rhythm;
  grade: Grade;
  play: ReturnType<typeof player>;
  /** no more tries */ over?: boolean;
  /** quarters a minute, if it is not the pace of the grade */ bpm?: number;
}>();
const emit = defineEmits<{ done: [Tapped] }>();
type Is = 'ready' | 'count' | 'on';
const is = ref<Is>('ready'),
  /** the beat that is being counted */ n = ref(0),
  hits = ref(0);
let from = 0,
  taps: number[] = [],
  timers: number[] = [];
const h = computed(() => ({ ...soundOf(p.of, p.grade), ...(p.bpm && { bpm: p.bpm }) })),
  each = computed(() => ((h.value.ticks ?? 1) * 60) / h.value.bpm);
const clear = () => {
  timers.forEach(clearTimeout);
  timers = [];
};
async function begin() {
  clear();
  taps = [];
  hits.value = n.value = 0;
  is.value = 'count';
  const at = await p.play.play(h.value, true).catch(() => null);
  if (!at) return void (is.value = 'ready');
  from = at.from;
  const wait = (ms: number, f: () => void) =>
    timers.push(window.setTimeout(f, Math.max(0, ms - performance.now())));
  const bar = h.value.bar ?? 4;
  for (let k = 0; k < (h.value.count ?? 0); k++)
    wait(at.count + k * each.value * 1000, () => (n.value = (k % bar) + 1));
  wait(from - each.value * 400, () => (is.value = 'on'));
  wait(at.to + 450, () => {
    is.value = 'ready';
    const q = 60 / h.value.bpm;
    emit(
      'done',
      judge(
        onsets(p.of).map((x) => x * q),
        taps.map((x) => (x - from) / 1000),
        NEAR[p.grade],
      ),
    );
  });
}
function tap(at: number) {
  if (is.value === 'ready') {
    if (!p.over) void begin();
    return;
  }
  // What comes before the last tick is only a foot that is counting
  if (at < from - each.value * 400) return;
  taps.push(at);
  hits.value++;
}
function key(e: KeyboardEvent) {
  if (e.code !== 'Space' || e.repeat || p.over) return;
  if (e.target instanceof HTMLElement && e.target.closest('button:not(.pad), input')) return;
  e.preventDefault();
  tap(e.timeStamp);
}
onMounted(() => window.addEventListener('keydown', key));
onBeforeUnmount(() => {
  window.removeEventListener('keydown', key);
  clear();
});
</script>
<template>
  <button
    class="pad"
    :class="is"
    :disabled="over && is === 'ready'"
    @pointerdown="tap($event.timeStamp)"
    @keydown.enter.prevent="$event.repeat || tap($event.timeStamp)"
    @contextmenu.prevent
  >
    <b v-if="is === 'ready'"
      >{{ over ? t('Done') : t('Touch to begin') }}<small v-if="!over">{{ t('or the space bar') }}</small></b
    ><b v-else-if="is === 'count'" class="n">{{ n || '…' }}</b
    ><b v-else :key="hits" class="go">{{ t('Tap here') }}</b>
  </button>
</template>
<style scoped>
.pad {
  display: grid;
  place-items: center;
  width: 100%;
  height: clamp(130px, 24vh, 200px);
  border-radius: 28px;
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--line);
  touch-action: none;
  user-select: none;
  font: 700 24px/1.2 var(--display);
}
small {
  display: block;
  margin-top: 6px;
  font: 500 15px var(--body);
  color: var(--dim);
}
.n {
  font-size: 76px;
  color: var(--amber);
}
.on {
  background: #1f5f55;
  color: #fff;
}
.on:active {
  background: var(--amber);
  color: #2a1c04;
}
.go {
  animation: hit 0.16s var(--ease);
}
@keyframes hit {
  from {
    transform: scale(1.12);
  }
}
@media (hover: none) {
  small {
    display: none;
  }
}
</style>
