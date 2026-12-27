<script setup lang="ts">
import { computed, onMounted, ref, shallowRef, watch } from 'vue';
import { engine } from '../../audio/engine';
import { drawnLine, systems } from '../../core/doing';
import { enough, soundOf, type Grade, type Heard } from '../../core/exam';
import { full, mark, partId, tasks, type Done, type Task } from '../../core/exam/course';
import { resultOf } from '../../core/honours';
import { t, tone } from '../../core/i18n';
import { back } from '../../core/nav';
import { drawn, type Beat } from '../../core/rhythm';
import { midiOf, nameOf, parse } from '../../core/snippet';
import { handIn, topOf } from '../../core/theory';
import { warmUp } from '../../score/client';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import Music from '../Music.vue';
import { player } from '../player';
import Teacher from '../Teacher.vue';
import BeatPad from './BeatPad.vue';
import StaffPad from './StaffPad.vue';
/** What is written by hand in the exam of a course: notes on the stave, what a signature changes, and what is heard. Nothing is said until the end. */
const p = defineProps<{ grade: Grade; part: 'writing' | 'dictation' }>();
onMounted(warmUp);
const is = ref<'door' | 'on' | 'end'>('door'),
  list = shallowRef<Task[]>([]),
  done = ref<Done[]>([]),
  at = ref(0),
  over = ref(false),
  top = ref<HTMLElement>(),
  narrow = matchMedia('(max-width: 520px)').matches,
  play = player();
watch([at, is], () => {
  play.stop();
  top.value?.scrollTo(0, 0);
});
const blank = (x: Task): Done =>
  x.is === 'beat' || x.is === 'signed' ? [] : x.notes.map((n, i) => (x.is === 'heard' && !i ? n : null));
function begin() {
  void engine().unlock();
  list.value = tasks(p.part, p.grade, topOf('rhythm', p.grade));
  done.value = list.value.map(blank);
  at.value = 0;
  over.value = false;
  is.value = 'on';
}
const x = computed(() => list.value[at.value]),
  marks = computed(() => list.value.map((y, i) => mark(y, done.value[i]))),
  sum = computed(() =>
    marks.value.reduce((a, m) => ({ ok: a.ok + m.ok, of: a.of + m.of }), { ok: 0, of: 0 }),
  ),
  pass = computed(() => sum.value.ok >= enough(sum.value.of)),
  ready = computed(() => full(x.value, done.value[at.value])),
  old = computed(() => resultOf(partId(p.grade, p.part)));
const set = (y: Done) => (done.value = done.value.map((z, i) => (i === at.value ? y : z)));
const tap = (i: number) => {
  const l = done.value[at.value] as number[];
  set(l.includes(i) ? l.filter((k) => k !== i) : [...l, i]);
};
async function on() {
  if (at.value + 1 < list.value.length) return void at.value++;
  is.value = 'end';
  over.value = await handIn(p.grade, p.part, sum.value.ok, sum.value.of);
}
/* for the automatic checks */
(window as unknown as { __paper: object }).__paper = { task: () => x.value, write: set };
const BPM = 63;
const sound = (y: Task): Heard | null =>
  y.is === 'beat'
    ? soundOf(y.rhythm, p.grade)
    : y.is === 'heard'
      ? {
          bpm: BPM,
          notes: y.notes.map((n, i) => [i, i + 1 < y.notes.length ? 1 : 2, midiOf(parse(n))]),
        }
      : null;
const hear = (y: Task) => {
  const h = sound(y);
  if (h) void play.play(h).catch(() => null);
};
const asks = (y: Task) =>
  ({
    names: t('Write these notes. In any of their places they are right.'),
    signed: t('Touch all the notes that this signature makes sharp or flat.'),
    heard: t('Hear the melody as many times as you like, and write it. The first note is there already.'),
    beat: t('Hear the rhythm, after the ticks, and write it with these figures.'),
  })[y.is];
const names = (y: Task) => (y.is === 'names' ? y.notes.map((n) => tone(nameOf(parse(n)))) : undefined);
const rows = (y: Task) => (y.is === 'signed' ? systems(drawnLine(y.line), narrow ? 1 : 3) : []);
const door = computed(() =>
  p.part === 'writing'
    ? p.grade > 1
      ? t(
          'Some notes have to be written, and in some lines you look for what the signature changes. There is no hurry.',
        )
      : t('I tell you the notes, and you write them. There is no hurry.')
    : t(
        'Three melodies and three rhythms. Hear each one as many times as you like. Sing it first: what is sung is written.',
      ),
);
const verdict = computed(() =>
  over.value
    ? t('And with this one, all of it is done: course {0} is yours. Congratulations!', p.grade)
    : pass.value
      ? t('Passed! This part is kept, and you need not do it again.')
      : t(
          'Not yet, and nothing is lost. Look at what went wrong, and take it again whenever you like: it is never the same.',
        ),
);
const goodCells = (y: Task) => (y.is === 'beat' ? { ...drawn(y.rhythm), end: 'end' as const } : undefined);
</script>
<template>
  <div ref="top" class="screen">
    <div class="mid pr">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="is === 'on' ? (is = 'door') : back()">
          <Icon name="back" />
        </button>
        <h1>{{ part === 'writing' ? t('Writing') : t('Dictation') }} · {{ t('Course {0}', grade) }}</h1>
        <span v-if="is === 'on'" class="num cnt">{{ at + 1 }}/{{ list.length }}</span>
      </header>

      <template v-if="is === 'door'">
        <Teacher :text="door" head="book" :size="128" stage />
        <p v-if="old" class="dim">{{ t('The best so far: {0} of {1}', old.best, old.of) }}</p>
        <button class="btn main big" @click="begin">{{ t('Begin') }}</button>
      </template>

      <template v-else-if="is === 'on'">
        <div class="bar" aria-hidden="true">
          <i v-for="(_, i) in list" :key="i" :class="{ ok: i <= at }" />
        </div>
        <h2>{{ asks(x) }}</h2>
        <button v-if="x.is === 'heard' || x.is === 'beat'" class="btn soft big" @click="hear(x)">
          <Icon name="volume" />{{ t('Hear it') }}
        </button>
        <StaffPad
          v-if="x.is === 'names' || x.is === 'heard'"
          :key="at"
          :model-value="done[at] as (string | null)[]"
          :fifths="x.key"
          :fixed="x.is === 'heard' ? 1 : 0"
          :signs="grade > 1 && x.is === 'names'"
          :over="names(x)"
          @update:model-value="set"
        /><Leaf
          v-else-if="x.is === 'signed'"
          :key="`s${at}`"
          :rows="rows(x)"
          :size="narrow ? 54 : 58"
          :light="done[at] as number[]"
          touch
          @tap="tap"
        /><BeatPad
          v-else
          :key="`b${at}`"
          :model-value="done[at] as Beat[][]"
          :of="x.rhythm"
          :cells="x.cells"
          @update:model-value="set"
        />
        <footer>
          <button v-if="at" class="btn soft big" @click="at--">{{ t('Back') }}</button><button
            class="btn main big"
            :disabled="!ready"
            @click="on"
          >
            {{ at + 1 === list.length ? t('Hand it in') : t('Next') }}</button
          ><button v-if="!ready" class="btn soft big" @click="on">{{ t('I do not know') }}</button>
        </footer>
      </template>

      <template v-else>
        <Teacher :text="verdict" :head="pass ? 'arms' : 'book'" :size="128" stage />
        <p class="tot num" :class="{ pass }">
          {{ sum.ok }}<small>/{{ sum.of }}</small>
        </p>
        <div class="acts">
          <button class="btn big" :class="pass ? 'main' : 'soft'" @click="back()">
            {{ pass ? t('Go on') : t('Back to the exam') }}</button><button
            v-if="!pass"
            class="btn main big"
            @click="begin"
          >
            {{ t('Take it again') }}
          </button>
        </div>
        <template v-for="(y, i) in list" :key="i">
          <section v-if="marks[i].ok < marks[i].of" class="panel">
            <p class="dim">{{ asks(y) }}</p>
            <template v-if="y.is === 'names' || y.is === 'heard'">
              <StaffPad
                :model-value="done[i] as (string | null)[]"
                :fifths="y.key"
                :fixed="y.is === 'heard' ? 1 : 0"
                :over="names(y)"
                :each="marks[i].each"
              />
              <h3>{{ t('As it was') }}</h3>
              <StaffPad :model-value="y.notes" :fifths="y.key" :each="y.notes.map(() => true)" />
            </template>
            <template v-else-if="y.is === 'signed'">
              <Leaf
                :rows="rows(y)"
                :size="narrow ? 50 : 54"
                :how="
                  marks[i].each.map((g, k) => (!g ? 'no' : (done[i] as number[]).includes(k) ? 'good' : ''))
                "
              />
            </template>
            <template v-else>
              <BeatPad :model-value="done[i] as Beat[][]" :of="y.rhythm" :cells="[]" shown />
              <h3>{{ t('As it was') }}</h3>
              <Music :of="goodCells(y)!" :size="40" />
            </template>
            <button v-if="sound(y)" class="btn soft" @click="hear(y)">
              <Icon name="volume" />{{ t('Hear it') }}
            </button>
          </section>
        </template>
      </template>
    </div>
  </div>
</template>
<style scoped>
.pr {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  flex: 1;
  font-size: clamp(22px, 4.5vw, 36px);
}
h2 {
  font-size: 21px;
  line-height: 1.3;
}
h3 {
  font-size: 18px;
}
.cnt {
  font-weight: 700;
  color: var(--gold);
}
.panel {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 12px;
  margin: 0;
}
.tot {
  font: 800 56px/1 var(--display);
  text-align: center;
  color: var(--gold);
}
.tot.pass {
  color: var(--leaf);
}
.tot small {
  font-size: 28px;
  color: var(--dim);
}
.acts,
footer {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn,
footer .btn {
  flex: 1 1 auto;
}
</style>
