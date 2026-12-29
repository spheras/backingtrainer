<script setup lang="ts">
import { computed, ref } from 'vue';
import { barred, drawnLine, exact, lightsOf, lineOf, refused, systems } from '../../core/doing';
import { t, tone } from '../../core/i18n';
import { bars } from '../../core/music';
import { midiOf, nameOf, parse } from '../../core/snippet';
import type { Hands, Line, Page } from '../../core/teachers';
import type { Hearing } from '../hearing';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import NoteSign from '../NoteSign.vue';
import { useTool } from '../tool';
import { tones } from '../tones';
import Fill from './Fill.vue';
import Lights from './Lights.vue';
import { sounding } from './sounding';
import Todo from './Todo.vue';
import Tune from './Tune.vue';
/** Music of one's own: first its bars are filled with figures, and what does not fit is told why; then each note is given its place; and it is heard, and played */
const p = defineProps<{ of: NonNullable<Page['write']>; hands?: Hands; ear: Hearing }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  s = sounding(),
  key = tones(),
  tool = useTool(),
  meter = computed(() => p.of.meter),
  lights = computed(() =>
    lightsOf(
      meter.value,
      p.of.figures.some((d) => Math.abs(d) < 1),
    ),
  ),
  bar = computed(() => lights.value.n * lights.value.unit),
  given = p.of.given?.length ?? 0,
  /** whether some note of what sounds goes over a beat */ across = computed(
    () =>
      p.of.across ||
      barred(
        meter.value,
        asked.map((x) => x.d),
      ).some((b) => {
        let a = 0;
        return b.some((d) => {
          const over = refused(meter.value, a, Math.abs(d)) === 'beat';
          a += Math.abs(d);
          return over;
        });
      }),
  ),
  l = ref<number[]>((p.of.given ?? []).map(exact)),
  /** a dictation: what is heard, and has to be written */ sung = computed<Line | null>(() =>
    p.of.like ? { ...line.value, music: p.of.like } : null,
  ),
  /** the figures and the notes that it has */ asked = p.of.like
    ? bars(p.of.like)
        .flat()
        .map((x) => ({ d: x.n === null ? -x.d : x.d, n: x.n as string | null }))
    : [],
  /** how many times it was handed in, and the notes that are not right */ handed = ref(0),
  wrong = ref<number[]>([]),
  /** what each note is, for those that have been given one */ names = ref<string[]>([]),
  stage = ref<'figures' | 'notes' | 'play'>('figures'),
  /** the note that is being given its place */ at = ref(0);
const all = computed(() => barred(meter.value, l.value)),
  filled = computed(() => l.value.reduce((a, d) => a + Math.abs(d), 0)),
  full = computed(() => filled.value > bar.value * p.of.bars - 1e-6),
  /** where in its bar goes the next figure */ into = computed(() =>
    full.value ? bar.value : filled.value % bar.value,
  ),
  /** the bar that is being filled, or the last one */ now = computed(() =>
    Math.min(p.of.bars - 1, Math.floor(filled.value / bar.value + 1e-6)),
  ),
  tray = computed(() => all.value[now.value] ?? []),
  many = computed(() => l.value.filter((d) => d > 0).length),
  /** all of them in the same place, until they are given another one */ rest = computed(
    () => p.of.notes?.[Math.floor(p.of.notes.length / 2)] ?? 'B4',
  ),
  line = computed<Line>(() => ({
    music: lineOf(
      meter.value,
      l.value,
      Array.from({ length: many.value }, (_, i) => names.value[i] ?? rest.value),
    ),
    meter: p.of.meter,
    key: p.of.key,
    clef: p.of.clef,
    bpm: p.of.bpm ?? 90,
  })),
  rows = computed(() => (l.value.length ? systems(drawnLine(line.value), narrow ? 2 : 4) : [])),
  row = computed(() => {
    const i = s.note.value >= 0 ? s.note.value : stage.value === 'notes' ? at.value : many.value - 1;
    return rows.value.findIndex((x) => i < x.to);
  });
const figures = computed(() =>
  p.of.figures.map(exact).map((d) => ({
    d,
    n: Math.round((Math.abs(d) / lights.value.unit) * 100) / 100,
  })),
);
/** “1½” */
const part = (n: number) => {
  const x = { 0.25: '¼', 0.33: '⅓', 0.5: '½', 0.67: '⅔', 0.75: '¾' }[Math.round((n % 1) * 100) / 100];
  return x ? `${Math.floor(n) || ''}${x}` : String(n);
};
/** In so many quavers, or crotchets: that is what the lower number says */
const units = (n: number) =>
  lights.value.unit === 0.5
    ? n === 1
      ? t('one quaver')
      : t('{0} quavers', n)
    : n === 1
      ? t('one crotchet')
      : t('{0} crotchets', n);
function put(d: number) {
  s.still();
  const why = refused(meter.value, into.value, Math.abs(d), across.value),
    n = Math.round((Math.abs(d) / lights.value.unit) * 100) / 100,
    free = Math.round(((bar.value - into.value) / lights.value.unit) * 100) / 100;
  if (why === 'room')
    return emit(
      'say',
      t(
        'It does not fit: in this bar there is only room for {0}, and that one lasts {1}.',
        units(free),
        units(n),
      ),
    );
  if (why === 'beat')
    return emit(
      'say',
      t(
        'There would be room, but it would begin in one beat and end in another, and nobody could see where the foot falls. Fill the beat you are in first.',
      ),
    );
  const was = now.value;
  l.value = [...l.value, d];
  if (d > 0) void key.touch(sounds(rest.value));
  if (full.value && p.of.like)
    emit('say', t('All the bars are full. Hear yours, and if it sounds the same, hand it in.'));
  else if (full.value)
    emit('say', t('All of them are full, and nothing is left over: it is well written. Hear it!'), true);
  else if (now.value !== was) emit('say', t('That bar is full. On to the next one.'), true);
}
/** What was written against what was heard: a bar, or a note, at a time */
function hand() {
  s.still();
  handed.value++;
  if (stage.value === 'figures') {
    const mine = barred(meter.value, l.value),
      theirs = barred(
        meter.value,
        asked.map((x) => x.d),
      ),
      off = theirs.findIndex((b, i) => String(b) !== String(mine[i]));
    if (off < 0) {
      if (!p.of.notes) {
        emit('say', t('That is exactly what sounded. Well heard!'), true);
        return emit('done');
      }
      return begin();
    }
    const before = asked.length && theirs.slice(0, off).flat().length;
    // What is right stays, and one goes on from there
    l.value = l.value.slice(0, Math.max(given, Number(before)));
    return emit(
      'say',
      handed.value > 2
        ? t(
            'Bar {0} is not what sounds. Tap it with your finger while you hear it: it has {1} notes. I have rubbed out from there on.',
            off + 1,
            theirs[off].filter((d) => d > 0).length,
          )
        : off
          ? t(
              'Up to bar {0} it is right. Bar {1} is not what sounds: hear it again, and look only at that one.',
              off,
              off + 1,
            )
          : t('The first bar is not what sounds. Hear it again, and count the notes of that bar alone.'),
    );
  }
  const want = asked.flatMap((x) => x.n ?? []);
  wrong.value = want.flatMap((n, i) => (n === chosen(i) ? [] : [i]));
  if (!wrong.value.length) {
    emit('say', t('That is exactly what sounded. Well heard!'), true);
    return emit('done');
  }
  at.value = wrong.value[0];
  emit(
    'say',
    t(
      '{0} of {1} are right. Those that are not are marked: hear it again, and listen whether it goes up or down there.',
      want.length - wrong.value.length,
      want.length,
    ),
  );
}
const dictate = () => (s.on.value ? s.still() : void s.line(sung.value!, true, 'sung'));
function rub() {
  s.still();
  if (l.value.length <= given) return;
  l.value = l.value.slice(0, -1);
  names.value = names.value.slice(0, many.value);
}
const sounds = (n: string) => midiOf(parse(n)) - (tool.value.instrument.transpose ?? 0);
async function hear() {
  if (s.on.value) return s.still();
  const done = await s.line(line.value, true);
  if (done && full.value && !p.of.like && (!p.of.notes || stage.value === 'notes')) {
    heard.value = true;
    emit('done');
  }
}
const heard = ref(false);
/* ── Each note, its place ── */
function begin() {
  s.still();
  stage.value = 'notes';
  at.value = 0;
  if (p.of.like) {
    handed.value = 0;
    names.value = Array.from({ length: many.value }, (_, i) => (i ? rest.value : asked.find((x) => x.n)!.n!));
    at.value = Math.min(1, many.value - 1);
    return emit('say', t('The rhythm is right. Now its notes: the first one is given.'), true);
  }
  emit(
    'say',
    t(
      'Your rhythm is ready, but it all sounds on the same note. Give it a tune: choose where each note goes.',
    ),
  );
}
function give(n: string) {
  s.still();
  if (p.of.like && !at.value) return;
  wrong.value = wrong.value.filter((i) => i !== at.value);
  const x = Array.from({ length: many.value }, (_, i) => names.value[i] ?? rest.value);
  x[at.value] = n;
  names.value = x;
  void key.touch(sounds(n));
  if (at.value < many.value - 1) at.value++;
  else if (!p.of.like)
    emit(
      'say',
      t('That was the last one. Hear your tune, and change whatever you like by touching its note.'),
      true,
    );
}
const chosen = (i: number) => names.value[i] ?? rest.value;
const todo = computed(() =>
  p.of.like && stage.value === 'figures' && !full.value
    ? t(
        'Hear the dictation as many times as you like, and write what sounds: bar {0} of {1}. Touch the figures, and they go into it one after another.',
        now.value + 1,
        p.of.bars,
      )
    : stage.value === 'figures'
      ? full.value
        ? p.of.notes
          ? t('The rhythm is ready. Hear it, and then give it a tune.')
          : t('It is finished. Hear it, or rub something out and write it in another way.')
        : t(
            'Bar {0} of {1}. Touch the figures, and they go into it one after another. The number says how many places each one takes.',
            now.value + 1,
            p.of.bars,
          )
      : t(
          'The note in colour is the one that you are placing: touch its name below. To go back to a note, touch it on the stave.',
        ),
);
</script>
<template>
  <Tune
    v-if="stage === 'play'"
    :of="{ ...line, ways: ['listen', 'play'] }"
    :hands="hands"
    :ear="ear"
    @done="emit('done')"
    @say="(x, y) => emit('say', x, y)"
  />
  <div v-else class="dg">
    <Todo :text="todo" />
    <Leaf
      v-if="rows.length"
      :rows="rows"
      :size="narrow ? 46 : 52"
      :room="narrow ? 2 : 3"
      :row="row"
      :at="s.on.value === 'sung' ? -1 : s.note.value"
      :light="stage === 'notes' && !s.on.value ? [at] : undefined"
      :how="
        wrong.length ? Array.from({ length: many }, (_, i) => (wrong.includes(i) ? 'no' : '')) : undefined
      "
      :touch="stage === 'notes'"
      @tap="at = $event"
    />
    <p v-else class="empty">{{ t('Your bars are empty') }}</p>
    <Lights v-if="s.on.value" :of="lights" :at="s.light.value" />
    <Fill v-else-if="stage === 'figures'" :of="tray" v-bind="lights" />
    <div v-if="stage === 'figures'" class="cells">
      <button
        v-for="f in figures"
        :key="f.d"
        class="press"
        :class="{ off: full }"
        :disabled="full"
        :aria-label="`${f.d < 0 ? t('Rest') : t('Note')}: ${units(f.n)}`"
        @click="put(f.d)"
      >
        <NoteSign :of="Math.abs(f.d)" :rest="f.d < 0" /><b>{{ part(f.n) }}</b>
      </button>
    </div>
    <div v-else class="names">
      <button
        v-for="n in [...of.notes!].reverse()"
        :key="n"
        class="press"
        :class="{ is: chosen(at) === n }"
        @click="give(n)"
      >
        {{ tone(nameOf(parse(n))) }}
      </button>
    </div>
    <div class="acts">
      <button v-if="sung" class="btn main" @click="dictate">
        <Icon :name="s.on.value === 'sung' ? 'pause' : 'ear'" />{{
          s.on.value === 'sung' ? t('Stop') : t('Hear the dictation')
        }}</button
      ><button v-if="stage === 'figures'" class="btn soft" :disabled="l.length <= given" @click="rub">
        <Icon name="undo" />{{ t('Rub out the last one') }}</button
      ><button v-else class="btn soft" @click="((stage = 'figures'), s.still())">
        <Icon name="back" />{{ t('Back to the rhythm') }}</button
      ><button v-if="l.length" class="btn" :class="full && !heard && !sung ? 'main' : 'soft'" @click="hear">
        <Icon :name="s.on.value && s.on.value !== 'sung' ? 'pause' : 'volume'" />{{
          s.on.value && s.on.value !== 'sung' ? t('Stop') : sung ? t('Hear mine') : t('Hear it')
        }}</button
      ><button v-if="sung && full" class="btn main" @click="hand">
        <Icon name="check" />{{ t('Hand it in') }}</button
      ><button v-if="full && of.notes && !sung && stage === 'figures'" class="btn soft" @click="begin">
        <Icon name="music" />{{ t('Give it a tune') }}</button
      ><button v-if="stage === 'notes' && heard" class="btn main" @click="stage = 'play'">
        <Icon name="music" />{{ t('Play it myself') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.empty {
  display: grid;
  place-items: center;
  min-height: 92px;
  border-radius: 18px;
  box-shadow: inset 0 0 0 2px var(--line);
  color: var(--dim);
}
.cells,
.names {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(58px, 1fr));
  gap: 8px;
}
.cells button {
  display: grid;
  grid-template-rows: 1fr auto;
  place-items: center;
  min-height: 90px;
  padding: 6px;
  overflow: hidden;
  border-radius: 16px;
  background: #fbf5e6;
  color: #241c12;
}
.cells .ns {
  height: 46px;
}
.cells b {
  display: grid;
  place-items: center;
  min-width: 34px;
  padding: 2px 8px;
  border-radius: 9px;
  background: #1d9c86;
  color: #fff;
  font: 800 16px/1.2 var(--display);
}
.off {
  opacity: 0.4;
}
.names button {
  min-height: 60px;
  border-radius: 18px;
  background: var(--card2);
  font: 700 22px/1 var(--display);
}
.names .is {
  background: var(--amber);
  color: var(--on);
}
</style>
