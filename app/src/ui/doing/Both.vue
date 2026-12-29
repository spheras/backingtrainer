<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { beatsOf, rhythmLine } from '../../core/doing';
import { soundOf } from '../../core/exam';
import { t } from '../../core/i18n';
import { drawn, judge, length, NEAR, spans, tappedWell } from '../../core/rhythm';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import { player } from '../player';
import Todo from './Todo.vue';
/** The beat with one hand and the rhythm with the other, at once: what the foot does for whoever plays. */
const p = defineProps<{ of: NonNullable<Page['both']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const play = player(),
  r = computed(() => rhythmLine(p.of)),
  h = computed(() => ({ ...soundOf(r.value, 1), ...(p.of.bpm && { bpm: p.of.bpm }) })),
  q = computed(() => 60 / h.value.bpm),
  is = ref<'ready' | 'count' | 'on'>('ready'),
  n = ref(0),
  at = ref(-1),
  beat = ref(-1),
  each = ref<boolean[]>(),
  /** which pad is being pressed */ down = ref<Record<string, boolean>>({});
let taps: { foot: number[]; hand: number[] } = { foot: [], hand: [] },
  timers: number[] = [],
  from = 0;
const after = (ms: number, f: () => void) =>
  timers.push(window.setTimeout(f, Math.max(0, ms - performance.now())));
function still() {
  timers.forEach(clearTimeout);
  timers = [];
  play.stop();
  at.value = beat.value = -1;
  is.value = 'ready';
}
onBeforeUnmount(still);
/** What is heard first: the rhythm, over the beat */
async function hear() {
  still();
  const x = await play.play({ ...h.value, count: 0 }).catch(() => null);
  if (!x) return;
  show(x.from);
  after(x.to, still);
}
function show(from: number) {
  spans(r.value).forEach(([a], i) => after(from + a * q.value * 1000, () => (at.value = i)));
  beatsOf(r.value).forEach((a, i) => after(from + a * q.value * 1000, () => (beat.value = i)));
}
async function begin() {
  still();
  taps = { foot: [], hand: [] };
  each.value = undefined;
  is.value = 'count';
  n.value = 0;
  const x = await play.play(h.value, true).catch(() => null);
  if (!x) return void (is.value = 'ready');
  from = x.from;
  const tick = (h.value.ticks ?? 1) * q.value * 1000,
    want = {
      hand: spans(r.value).map(([a]) => a * q.value),
      foot: beatsOf(r.value).map((a) => a * q.value),
    };
  /* for the automatic checks */ (window as unknown as { __both: object }).__both = { from, want };
  for (let i = 0; i < (h.value.count ?? 0); i++)
    after(x.count + i * tick, () => (n.value = (i % (h.value.bar ?? 4)) + 1));
  after(from - tick * 0.4, () => (is.value = 'on'));
  after(from + length(r.value) * q.value * 1000 + 350, () => {
    is.value = 'ready';
    const hand = judge(want.hand, taps.hand, NEAR[1]),
      foot = judge(want.foot, taps.foot, NEAR[1]),
      [a, b] = [tappedWell(hand), tappedWell(foot)];
    each.value = hand.each;
    if (a && b) {
      emit('say', t('Both at once, and each one in its place!'), true);
      return emit('done');
    }
    emit(
      'say',
      a
        ? t('The rhythm was right. The beat got lost: do the beat alone for a while, and then add the other.')
        : b
          ? t('The beat was steady. Look at the rhythm: where does it go together with the beat?')
          : t(
              'It is hard to do two things at once. First only the beat, then only the rhythm, and then both.',
            ),
    );
  });
}
function press(who: 'foot' | 'hand', e?: PointerEvent) {
  down.value = { ...down.value, [who]: true };
  window.setTimeout(() => (down.value = { ...down.value, [who]: false }), 110);
  if (is.value !== 'on') return;
  taps[who].push(((e?.timeStamp ?? performance.now()) - from) / 1000);
}
function key(e: KeyboardEvent) {
  if (e.repeat || (e.code !== 'KeyF' && e.code !== 'KeyJ')) return;
  press(e.code === 'KeyF' ? 'foot' : 'hand');
}
onMounted(() => window.addEventListener('keydown', key));
onBeforeUnmount(() => window.removeEventListener('keydown', key));
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        t(
          'Begin, and wait for the count. With one hand touch the beat, always equal; with the other, the rhythm that is written.',
        )
      "
    />
    <Music :of="drawn(r)" :size="44" :each="each" :at="at" />
    <div class="acts">
      <button class="btn soft" @click="hear"><Icon name="volume" />{{ t('Hear how it goes') }}</button
      ><button class="btn main" :disabled="is !== 'ready'" @click="begin">
        {{ is === 'count' ? n || '…' : t('Begin') }}
      </button>
    </div>
    <div class="two">
      <button
        v-for="x in ['foot', 'hand'] as const"
        :key="x"
        :class="[x, { down: down[x], now: x === 'foot' && beat >= 0 && !(beat % 2) }]"
        @pointerdown.prevent="press(x, $event)"
        @contextmenu.prevent
      >
        {{ x === 'foot' ? t('The beat') : t('The rhythm') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.two {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.two button {
  height: clamp(104px, 19vh, 210px);
  border-radius: 28px;
  font: 700 20px/1.2 var(--display);
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}
.foot {
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--amber);
}
.hand {
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--teal);
}
.foot.down {
  background: var(--amber);
  color: var(--on);
}
.hand.down {
  background: var(--teal);
  color: #082019;
}
</style>
