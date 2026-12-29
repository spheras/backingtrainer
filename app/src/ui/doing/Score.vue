<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { drawnLine, headsOf, lineNames, namesOf, rhythmLine, soundLine, systems } from '../../core/doing';
import { t, tone } from '../../core/i18n';
import { finger } from '../../core/notes';
import { tappedWell, type How, type Tapped } from '../../core/rhythm';
import { nameOf, signature } from '../../core/snippet';
import { rungs, written, type Ladder } from '../../core/ladder';
import type { Hands, Line, Page } from '../../core/teachers';
import Board from '../Board.vue';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import TapPad from '../TapPad.vue';
import { player } from '../player';
import { noteOf, placesOf, useTool } from '../tool';
import { tones } from '../tones';
import { nearHands } from './near';
/** A whole page of music, and not a bar: its rhythm on a drum, with the beat, and its notes on the drawn instrument, which waits. What goes wrong is
 *  answered with its reason, and at the end one is told how the reading went, not how fast. */
const p = defineProps<{ of: NonNullable<Page['score']>; hands?: Hands }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
type Way = 'drum' | 'names' | 'keys';
/** What is read: what the lesson brings, or a page that is written now, with what is new in a step of the training */
const [ladder, step] = (p.of.rung ?? 'rhythm.1').split('.') as [Ladder, string],
  page: Line & { title?: string; by?: string; alone?: boolean } = p.of.music
    ? (p.of as Line)
    : {
        ...p.of,
        title: p.of.title ?? t(rungs(ladder)[+step - 1].title),
        ...written(ladder, +step, Math.random, p.of.bars ?? 8),
      };
const LETTERS = ['C', 'D', 'E', 'F', 'G', 'A', 'B'];
const narrow = matchMedia('(max-width: 520px)').matches,
  tool = useTool(),
  play = player(),
  key = tones(),
  ways = p.of.ways ?? (p.of.music ? ['drum', 'keys'] : ladder === 'rhythm' ? ['drum'] : ['names']),
  way = ref<Way>(ways[0]),
  past = ref<Way[]>([]),
  next = computed(() => ways[ways.indexOf(way.value) + 1]),
  /** each written note, and which one is struck there */ heads = headsOf(page),
  struck = <X,>(l: X[]) => l.filter((_, i) => heads.indexOf(heads[i]) === i),
  names = struck(namesOf(page)),
  said = struck(lineNames(page)),
  rows = systems({ ...drawnLine(page), end: 'end' }, narrow ? 2 : 4),
  heard = computed(() => soundLine(page, tool.value.instrument.transpose ?? 0)),
  notes = computed(() => heard.value.notes.map((n) => n[2])),
  places = computed(() => notes.value.map((n) => placesOf(tool.value, n)[0])),
  near = computed(() =>
    nearHands(
      p.hands,
      places.value.flatMap((x) => x?.press ?? []),
    ),
  ),
  /** those that the signature changes */ marked = names.map((x) => !!signature(page.key ?? 0, x.step));
/* ── On the instrument: it waits ── */
const at = ref(0),
  /** the notes that did not come out the first time */ slips = ref<number[]>([]),
  no = ref<string[]>([]),
  /** wrong ones on this note */ tries = ref(0),
  over = computed(() => at.value >= notes.value.length),
  first = computed(() => notes.value.length - slips.value.length),
  clean = computed(() => marked.filter((m, i) => m && !slips.value.includes(i)).length),
  many = marked.filter(Boolean).length;
/* ── Heard, or on the drum: it goes on by itself ── */
const sounding = ref(-1),
  how = ref<How[]>([]),
  drum = ref<Tapped>(),
  r = rhythmLine(page);
let timers: number[] = [];
const still = () => {
  timers.forEach(clearTimeout);
  timers = [];
  play.stop();
  sounding.value = -1;
};
const after = (ms: number, f: () => void) => timers.push(window.setTimeout(f, Math.max(0, ms)));
async function hear() {
  still();
  const x = await play.play(heard.value).catch(() => null);
  if (!x) return;
  heard.value.notes.forEach(([a], i) =>
    after(x.from + (a * 60000) / heard.value.bpm - performance.now(), () => (sounding.value = i)),
  );
  after(x.to - performance.now(), () => (sounding.value = -1));
}
function go(w: Way) {
  still();
  way.value = w;
  at.value = tries.value = 0;
  slips.value = [];
  no.value = [];
  how.value = [];
  drum.value = undefined;
  emit(
    'say',
    w === 'drum'
      ? t('First only its rhythm, from beginning to end. Touch the drum, count, and go in.')
      : w === 'names'
        ? t('Say each note aloud, and touch its name. There is no hurry: the music waits for you.')
        : t('Now its notes. There is no hurry: the music waits for you.'),
  );
}
function well(w: Way) {
  if (!past.value.includes(w)) past.value = [...past.value, w];
  if (ways.every((x) => past.value.includes(x))) emit('done');
}
function tap(id: string) {
  const n = noteOf(tool.value, id);
  if (n !== undefined) answer(n === notes.value[at.value], n, id);
}
/** Its name is said: which octave it is in, the page says it */
function call(k: number) {
  const ok = names[at.value]?.step === k;
  answer(ok, ok ? notes.value[at.value] : undefined);
}
function answer(ok: boolean, n?: number, id?: string) {
  if (sounding.value >= 0) still();
  if (n !== undefined) void key.touch(n);
  if (over.value) return;
  const i = at.value,
    want = names[i];
  if (ok) {
    if (tries.value) emit('say', t('That is it!'), true);
    no.value = [];
    tries.value = 0;
    at.value++;
    if (over.value) end();
    return;
  }
  tries.value++;
  no.value = id ? [id] : [];
  if (!slips.value.includes(i)) slips.value = [...slips.value, i];
  const plain = { ...want, alter: 0 };
  if (marked[i] && want.alter && n === notes.value[i] - want.alter)
    emit(
      'say',
      t('That was {0}. Look at the signature: here it is {1}.', tone(nameOf(plain)), tone(said[i])),
    );
  else if (tries.value < 2) emit('say', t('Not that one. Look: in which line is it, or in which space?'));
  else emit('say', t('It is {0}.', tone(said[i])));
}
function end() {
  const all = first.value === notes.value.length;
  emit(
    'say',
    all
      ? t('The whole page, and not a single slip. Bravo!')
      : t('You have read the whole page. {0} of {1} at the first touch.', first.value, notes.value.length),
    true,
  );
  well(way.value);
}
function tapped(x: Tapped) {
  drum.value = x;
  if (tappedWell(x)) {
    emit('say', t('The whole page in its place! You could play in a band.'), true);
    well('drum');
  } else emit('say', t('{0} of {1} in their place. Once more, and count aloud.', x.ok, x.of));
}
/** Where the eyes are */
const eye = computed(() =>
    sounding.value >= 0
      ? sounding.value
      : way.value !== 'drum'
        ? at.value
        : how.value.reduce((a, x, i) => (x ? i + 1 : a), 0),
  ),
  row = computed(() =>
    Math.max(
      0,
      rows.findIndex((s) => heads.indexOf(Math.min(eye.value, heads.at(-1)!)) < s.to),
    ),
  );
onBeforeUnmount(still);
</script>
<template>
  <div class="dg sc">
    <p class="hd">
      <b>{{ page.title }}</b><span v-if="page.by">{{ page.by }}</span>
    </p>
    <div v-if="ways.length > 1" class="seg" role="group">
      <button v-for="w in ways" :key="w" :aria-pressed="way === w" @click="go(w)">
        <Icon :name="past.includes(w) ? 'check' : w === 'drum' ? 'metronome' : 'music'" :size="20" />{{
          w === 'drum' ? t('Its rhythm') : w === 'names' ? t('Its names') : t('Its notes')
        }}
      </button>
    </div>
    <Leaf
      :rows="rows"
      :size="narrow ? 48 : 42"
      :room="narrow ? 2 : 4"
      :row="row"
      :at="sounding >= 0 ? heads.indexOf(sounding) : way !== 'drum' && !over ? heads.indexOf(at) : -1"
      :got="way === 'drum' ? 0 : over ? heads.length : heads.indexOf(at)"
      :how="heads.map((k) => (way === 'drum' ? (how[k] ?? '') : slips.includes(k) && k < at ? 'exact' : ''))"
    />
    <template v-if="way === 'drum'">
      <TapPad
        :of="r"
        :grade="1"
        :play="play"
        :bpm="page.bpm"
        @pointerdown.capture="sounding >= 0 && still()"
        @done="tapped"
        @live="how = $event"
      />
    </template>
    <template v-else>
      <p v-if="over" class="res" role="status">
        <b class="num">{{ first }}/{{ notes.length }}</b
        ><span>{{ t('at the first touch') }}</span
        ><template v-if="many"
          ><b class="num">{{ clean }}/{{ many }}</b
          ><span>{{ t('of those that the signature changes') }}</span></template
        >
      </p>
      <div v-else-if="way === 'names'" class="names">
        <button
          v-for="(l, k) in LETTERS"
          :key="l"
          class="press"
          :class="{ lit: tries > 1 && !page.alone && names[at]?.step === k }"
          @click="call(k)"
        >
          {{ tone(l) }}
        </button>
      </div>
      <Board
        v-else
        :press="[]"
        :lit="tries > 1 && !page.alone ? places[at]?.press : undefined"
        :no="no"
        :near="near"
        :call="finger"
        touch
        @tap="tap"
      />
    </template>
    <div class="acts">
      <button class="btn soft" @click="sounding >= 0 ? still() : hear()">
        <Icon :name="sounding >= 0 ? 'pause' : 'volume'" />{{
          sounding >= 0 ? t('Stop') : t('Hear it')
        }}</button
      ><button v-if="way !== 'drum' && at" class="btn soft" @click="go(way)">
        {{ t('From the beginning') }}</button
      ><button
        v-if="next && (way === 'drum' ? drum : over)"
        class="btn"
        :class="past.includes(way) ? 'main' : 'soft'"
        @click="go(next)"
      >
        {{ next === 'names' ? t('Now its names') : t('Now its notes') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.hd {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: center;
  gap: 2px 12px;
}
.hd b {
  font: 700 22px/1.2 var(--display);
}
.hd span {
  color: var(--dim);
}
.seg button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 46px;
}
.res {
  display: grid;
  grid-template-columns: auto 1fr;
  align-items: baseline;
  justify-content: center;
  gap: 4px 14px;
  padding: 16px 20px;
  border-radius: 20px;
  background: var(--card2);
}
.res b {
  font: 800 34px/1 var(--display);
  color: var(--gold);
}
.names {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 6px;
}
.names button {
  min-height: 72px;
  border-radius: 16px;
  background: var(--card2);
  font: 700 clamp(18px, 4.6vw, 26px)/1 var(--display);
}
.names .lit {
  background: var(--amber);
  color: var(--on);
}
.sc :deep(.pad) {
  height: clamp(160px, 27vh, 260px);
}
</style>
