<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { NOTES } from '../audio/pitch';
import { t, tone } from '../core/i18n';
import { known, positionsOf } from '../core/notes';
import { instrument, phrase } from '../core/teachers';
import Board from './Board.vue';
import Icon from './Icon.vue';
import StaffNote from './StaffNote.vue';
import Teacher from './Teacher.vue';
/** Which note is this, and where are its fingers: a star for each one, as many tries as it takes, and no marks. For children. */
const emit = defineEmits<{ done: []; close: [] }>();
const GOAL = 5,
  shuffled = <T,>(l: T[]) =>
    l
      .map((x) => [Math.random(), x] as const)
      .sort((a, b) => a[0] - b[0])
      .map(([, x]) => x);
const all = [...known.value].filter((n) => positionsOf(n).length),
  up = instrument.value.transpose ?? 0,
  /** drawn lying down: one under another */ wide =
    (instrument.value.board?.size[0] ?? 0) > (instrument.value.board?.size[1] ?? 0),
  name = (n: number) => tone(NOTES[(n + up) % 12]);
interface Q {
  midi: number;
  /** its name, or its fingers */ of: 'name' | 'fingers';
  from: number[];
}
function ask(before?: number): Q {
  const midi = shuffled(all.filter((n) => n !== before))[0],
    // Two notes with the same name are the same answer
    rest = shuffled(all.filter((n) => name(n) !== name(midi))),
    from = rest.filter((n, i) => rest.findIndex((m) => name(m) === name(n)) === i).slice(0, 2);
  return {
    midi,
    of: instrument.value.board && stars.value % 2 ? 'fingers' : 'name',
    from: shuffled([midi, ...from]),
  };
}
const stars = ref(0),
  q = ref(ask()),
  /** what was touched and was not it */ no = ref<number[]>([]),
  yes = ref(false),
  says = computed(() =>
    stars.value >= GOAL
      ? phrase('kidBravo')
      : yes.value
        ? t('That is it!')
        : no.value.length
          ? t('Nearly! Look again.')
          : q.value.of === 'name'
            ? t('Which note is this?')
            : t('Where do the fingers go for {0}?', name(q.value.midi)),
  );
let wait = 0;
function answer(n: number) {
  if (yes.value) return;
  if (n !== q.value.midi) {
    if (!no.value.includes(n)) no.value = [...no.value, n];
    return;
  }
  yes.value = true;
  stars.value++;
  if (stars.value < GOAL)
    wait = window.setTimeout(() => {
      q.value = ask(q.value.midi);
      no.value = [];
      yes.value = false;
    }, 1300);
}
onBeforeUnmount(() => clearTimeout(wait));
</script>
<template>
  <div class="kq">
    <header>
      <button class="btn round soft" :aria-label="t('Back')" @click="emit('close')">
        <Icon name="back" />
      </button>
      <span class="row5" role="img" :aria-label="t('{0} of {1}', stars, GOAL)"
        ><i v-for="k in GOAL" :key="k" :class="{ on: k <= stars }">★</i></span
      >
    </header>
    <Teacher :text="says" :size="120" :pose="yes || stars >= GOAL ? 'clap' : undefined" mute />
    <template v-if="stars < GOAL">
      <div class="big"><StaffNote :midi="q.midi + up" /></div>
      <div class="as" :class="[q.of, { wide }]">
        <button
          v-for="n in q.from"
          :key="n"
          class="press"
          :class="{ no: no.includes(n), yes: yes && n === q.midi }"
          :aria-label="name(n)"
          @click="answer(n)"
        >
          <Board v-if="q.of === 'fingers'" :press="positionsOf(n)[0].press" :half="positionsOf(n)[0].half" />
          <template v-else>{{ name(n) }}</template>
        </button>
      </div>
    </template>
    <button v-else class="btn main big" @click="emit('done')">{{ t('Go on') }}</button>
  </div>
</template>
<style scoped>
.kq {
  display: grid;
  gap: 18px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.row5 i {
  font: normal 34px/1 var(--display);
  color: #17324d2e;
}
.row5 .on {
  color: #ffb000;
}
.big {
  display: grid;
  place-items: center;
}
.as {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}
.as button {
  min-height: 84px;
  padding: 8px;
  border-radius: 26px;
  background: #fff;
  color: #17324d;
  font: 800 clamp(26px, 8vw, 40px)/1 var(--display);
  box-shadow: 0 6px 0 #17324d24;
}
.as .no {
  opacity: 0.35;
}
.as .yes {
  background: #5cc46a;
  color: #fff;
}
.as.fingers.wide {
  grid-template-columns: 1fr;
}
</style>
