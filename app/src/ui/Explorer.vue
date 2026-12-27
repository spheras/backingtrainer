<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue';
import { NOTES } from '../audio/pitch';
import { nearest, single, sounds, touch, type Held } from '../core/fingers';
import { t, tone } from '../core/i18n';
import { finger, kind, known, nameOf, positionsOf, range, taughtIn } from '../core/notes';
import { settings } from '../core/state';
import { instrument } from '../core/teachers';
import Attempt from './Attempt.vue';
import Board from './Board.vue';
import Icon from './Icon.vue';
import StaffNote from './StaffNote.vue';
import type { Hearing } from './hearing';
/** The instrument in one's hands: press its keys and it says which note comes out, or choose a note and see its fingers */
const p = defineProps<{ ear: Hearing }>();
const emit = defineEmits<{ lesson: [id: string] }>();
/** The note on view; null, if nothing comes out of what is pressed */
const midi = defineModel<number | null>({ required: true });
const all = computed(() =>
    (instrument.value.positions ?? []).filter((x) => !x.kind || x.kind === kind.value),
  ),
  keyboard = computed(() => single(all.value)),
  held = ref<Held>({ press: [], half: [] }),
  which = ref(0),
  /** the last note there was: what is being looked for */ was = ref<number>();
const over = (m: number) => m + (instrument.value.transpose ?? 0),
  name = (m: number) => tone(NOTES[over(m) % 12]),
  octave = (m: number) => Math.floor(over(m) / 12) - 1;
const found = computed(() => sounds(all.value, held.value)),
  /** other notes with these same fingers */ twins = computed(() =>
    found.value.filter((x) => x.midi !== midi.value).map((x) => x.midi),
  ),
  ways = computed(() => (midi.value === null ? [] : positionsOf(midi.value))),
  now = computed(() => found.value.find((x) => x.midi === midi.value)?.of);
function show(m: number, i = 0) {
  const x = positionsOf(m)[i];
  if (!x) return;
  which.value = i;
  held.value = { press: [...x.press], half: [...(x.half ?? [])] };
  midi.value = was.value = m;
}
watch(
  () => [midi.value, kind.value] as const,
  ([m], old) => {
    if (
      m !== null &&
      (!sounds(all.value, held.value).some((x) => x.midi === m) || (old && old[1] !== kind.value))
    )
      show(m);
  },
  { immediate: true },
);
let wait = 0;
onBeforeUnmount(() => clearTimeout(wait));
function tap(id: string) {
  held.value = touch(held.value, id, all.value);
  const l = found.value.map((x) => x.midi);
  // Of two notes with the same fingers, the one nearest to the last one
  const to = l.length
    ? l.reduce((a, b) => (Math.abs(b - (was.value ?? a)) < Math.abs(a - (was.value ?? b)) ? b : a))
    : null;
  if (to !== null) {
    was.value = to;
    which.value = Math.max(
      0,
      positionsOf(to).findIndex((x) => found.value.some((y) => y.of === x)),
    );
  }
  midi.value = to;
  clearTimeout(wait);
  // A keyboard answers at once; with several fingers one waits until they have all arrived
  if (to !== null && settings.fingersSound)
    wait = window.setTimeout(() => void hear(to), keyboard.value ? 0 : 420);
}
const hear = (m: number) => p.ear.sound(m).catch(() => {});
function step(by: number) {
  const l = range.value,
    from = midi.value ?? was.value ?? l[0],
    to = by > 0 ? l.find((n) => n > from) : l.findLast((n) => n < from);
  if (to !== undefined) show(to);
}
const first = computed(() => midi.value !== null && midi.value <= range.value[0]),
  last = computed(() => midi.value !== null && midi.value >= range.value[range.value.length - 1]);
/** What to do to get to the nearest note there is */
const help = computed(() => {
  if (found.value.length) return '';
  if (!held.value.press.length && !held.value.half.length) return t('Press the keys, or choose a note.');
  const n = nearest(all.value, held.value, was.value);
  if (!n) return '';
  const list = (f: (x: { from: number; to: number }) => boolean) =>
      n.changes
        .filter(f)
        .map((x) => finger(x.id))
        .join(', '),
    up = list((x) => x.to === 0),
    down = list((x) => x.to === 1),
    some = list((x) => x.to === 0.5);
  const m = n.of.notes.includes(was.value ?? -1) ? was.value! : n.of.notes[0];
  return [
    t('No note has these fingers. The nearest one is {0}.', `${name(m)}${octave(m)}`),
    up && t('Lift: {0}.', up),
    down && t('Press: {0}.', down),
    some && t('Cover only half: {0}.', some),
  ]
    .filter(Boolean)
    .join(' ');
});
/** Its name on each key, where one key is one note */
const names = computed(() =>
  keyboard.value && settings.fingersNames
    ? Object.fromEntries(all.value.map((x) => [x.press[0], name(x.notes[0])]))
    : undefined,
);
const lesson = computed(() =>
  midi.value !== null && !known.value.has(midi.value) ? taughtIn(midi.value) : undefined,
);
</script>
<template>
  <section class="panel ex">
    <div class="hd">
      <button class="btn round soft" :aria-label="t('The note below')" :disabled="first" @click="step(-1)">
        <Icon name="back" />
      </button>
      <div class="nt" aria-live="polite">
        <template v-if="midi !== null"
          ><StaffNote :midi="over(midi)" />
          <h2>
            {{ name(midi) }}<sub>{{ octave(midi) }}</sub>
          </h2></template
        ><b v-else class="no">?</b>
      </div>
      <button class="btn round soft" :aria-label="t('The note above')" :disabled="last" @click="step(1)">
        <Icon name="next" />
      </button>
    </div>
    <div v-if="ways.length > 1" class="chips" role="group" :aria-label="t('Fingerings')">
      <button v-for="(x, i) in ways" :key="i" class="chip" :aria-pressed="now === x" @click="show(midi!, i)">
        {{ nameOf(x) || t('Usual') }}
      </button>
    </div>
    <Board :press="held.press" :half="held.half" touch :names="names" :call="finger" @tap="tap" />
    <p v-if="help" class="tip" role="status">{{ help }}</p>
    <p v-else-if="now?.says" class="tip">{{ now.says }}</p>
    <div v-if="twins.length" class="chips">
      <span>{{ t('The same fingers also give') }}</span><button
        v-for="m in twins"
        :key="m"
        class="chip"
        @click="midi = was = m"
      >
        {{ name(m) }}<sub>{{ octave(m) }}</sub>
      </button>
    </div>
    <Attempt v-if="midi !== null" :midi="midi" :ear="ear"
      ><button v-if="lesson" class="btn soft" @click="emit('lesson', lesson.id)">
        {{ t('Lesson: {0}', lesson.title) }}
      </button></Attempt
    >
    <div class="chips">
      <button
        class="chip"
        :aria-pressed="settings.fingersSound"
        @click="settings.fingersSound = !settings.fingersSound"
      >
        {{ t('It sounds on pressing') }}</button><button
        v-if="keyboard"
        class="chip"
        :aria-pressed="settings.fingersNames"
        @click="settings.fingersNames = !settings.fingersNames"
      >
        {{ t('Names on the keys') }}
      </button>
    </div>
  </section>
</template>
<style scoped>
.ex {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
}
.hd {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.nt {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: clamp(4px, 2.4vw, 30px);
  min-height: 118px;
}
.nt :deep(svg) {
  height: clamp(72px, 21vw, 112px);
  width: auto;
}
h2 {
  font: 800 clamp(38px, 11vmin, 72px)/1 var(--display);
}
sub {
  font-size: 0.45em;
  opacity: 0.7;
}
.no {
  font: 800 84px/1 var(--display);
  color: var(--dim);
}
.chips {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 10px;
}
.tip {
  text-align: center;
  font-size: 17px;
  line-height: 1.45;
  text-wrap: balance;
}
.ex :deep(.tall > svg) {
  width: auto;
  height: 580px;
  max-width: 100%;
  margin-inline: auto;
}
:disabled {
  opacity: 0.35;
}
</style>
