<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { rhythmLine } from '../../core/doing';
import { soundOf } from '../../core/exam';
import { t } from '../../core/i18n';
import { drawn, length, spans, tappedWell, type How, type Tapped, type Trace } from '../../core/rhythm';
import { settings } from '../../core/state';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import TapPad from '../TapPad.vue';
import TapTrace from '../TapTrace.vue';
import { player } from '../player';
import Todo from './Todo.vue';
/** A rhythm to be tapped, after hearing it. As many times as one likes. */
const p = defineProps<{ of: NonNullable<Page['clap']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const play = player(),
  r = computed(() => rhythmLine(p.of)),
  last = ref<Tapped>(),
  how = ref<How[]>(),
  drew = ref<Trace>(),
  /** seconds of a quarter */ q = computed(() => 60 / (p.of.bpm ?? soundOf(r.value, 1).bpm));
/** What is said, a beat together */
const groups = computed(() => {
  const l: number[][] = [];
  let was = -1;
  if (p.of.words)
    spans(r.value).forEach(([a], i) => {
      const b = Math.floor(a / r.value.beat + 1e-6);
      if (b !== was) l.push([]);
      was = b;
      l[l.length - 1].push(i);
    });
  return l;
});
/** the note that is heard now, in what it is listened to */
const at = ref(-1);
let timers: number[] = [];
const still = () => {
  timers.forEach(clearTimeout);
  timers = [];
  at.value = -1;
};
async function hear() {
  still();
  const x = await play
    .play({ ...soundOf(r.value, 1), count: 0, ...(p.of.bpm && { bpm: p.of.bpm }) })
    .catch(() => null);
  if (!x) return;
  still();
  const wait = (ms: number, f: () => void) =>
    timers.push(window.setTimeout(f, Math.max(0, ms - performance.now())));
  spans(r.value).forEach(([a, d], i) => {
    wait(x.from + a * q.value * 1000, () => (at.value = i));
    wait(x.from + (a + d) * q.value * 1000 - 40, () => at.value === i && (at.value = -1));
  });
}
onMounted(() => timers.push(window.setTimeout(() => last.value || void hear(), 700)));
onBeforeUnmount(still);
function done(x: Tapped, y: Trace) {
  last.value = x;
  drew.value = y;
  how.value = undefined;
  if (tappedWell(x)) {
    emit('say', t('That is it!'), true);
    emit('done');
  } else
    emit(
      'say',
      x.ok >= x.of * 0.6 ? t('Nearly! Once more.') : t('Listen to it first, and count aloud. Once more.'),
    );
}
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        t(
          of.hold || settings.lengths
            ? 'Listen first. Then touch the drum: some ticks count, and after them you touch once for each note, for as long as it lasts.'
            : 'Listen first. Then strike the drum: some ticks count, and after them you strike once for each note, when it begins.',
        )
      "
    />
    <Music :of="drawn(r)" :size="44" :each="how ? undefined : last?.each" :how="how" :at="at" />
    <p v-if="groups.length" class="ws" aria-hidden="true">
      <b v-for="(l, g) in groups" :key="g"
        ><span
          v-for="i in l"
          :key="i"
          :class="{ now: i === at, ok: how?.[i] === 'good' || how?.[i] === 'exact', no: how?.[i] === 'no' }"
          >{{ of.words![i] }}</span
        ></b
      >
    </p>
    <button class="btn soft mid1" @click="hear"><Icon name="volume" />{{ t('Hear how it goes') }}</button>
    <TapPad
      :of="r"
      :grade="1"
      :play="play"
      :bpm="of.bpm"
      :hush="of.hush"
      :hold="of.hold"
      @pointerdown.capture="still"
      @done="done"
      @live="how = $event"
    />
    <TapTrace v-if="drew && !how" :of="drew" :long="length(r) * q" :beat="r.beat * q" />
  </div>
</template>
<style scoped>
.ws b {
  display: flex;
  gap: 2px;
}
.ws b span {
  min-width: 34px;
  padding-inline: 6px;
  border-radius: 4px;
}
.ws b span:first-child {
  border-radius: 13px 4px 4px 13px;
}
.ws b span:last-child {
  border-radius: 4px 13px 13px 4px;
}
.ws b span:only-child {
  border-radius: 13px;
}
.dg :deep(.pad) {
  height: clamp(170px, 30vh, 280px);
}
</style>
