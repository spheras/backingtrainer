<script setup lang="ts">
import { computed, ref } from 'vue';
import { t, tone } from '../../core/i18n';
import { nameOf, parse } from '../../core/snippet';
import StaffPad from '../exam/StaffPad.vue';
import Icon from '../Icon.vue';
import Todo from './Todo.vue';
/** Notes with their sharps and flats, written by the student: the name of each one is over its place, or only its number, if
 *  the page asks which ones they are. In any octave. */
const p = defineProps<{ names: string[]; fifths?: number; secret?: boolean; exact?: boolean }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const mine = ref<(string | null)[]>(p.names.map(() => null)),
  each = ref<boolean[]>(),
  over = p.names.map((n, i) => (p.secret ? `${i + 1}` : tone(nameOf(parse(n))))),
  full = computed(() => mine.value.every((x) => x));
function hand() {
  if (each.value) {
    // What was right stays
    mine.value = mine.value.map((n, i) => (each.value![i] ? n : null));
    each.value = undefined;
    return;
  }
  each.value = p.names.map((n, i) => {
    const a = parse(n),
      b = parse(mine.value[i]!);
    return a.step === b.step && a.alter === b.alter && (!p.exact || a.octave === b.octave);
  });
  const i = each.value.indexOf(false);
  if (i < 0) {
    emit('say', t('All of them are in their place, with their signs. Bravo!'), true);
    return emit('done');
  }
  if (p.secret)
    return emit(
      'say',
      t(
        'Number {0} is not it yet: there is {1}. Think it out again.',
        i + 1,
        tone(nameOf(parse(mine.value[i]!))),
      ),
    );
  const a = parse(p.names[i]),
    b = parse(mine.value[i]!);
  if (p.exact && a.step === b.step && a.alter === b.alter)
    return emit(
      'say',
      b.octave < a.octave
        ? t('That is its name, but this one is higher: look for it further up.')
        : t('That is its name, but this one is lower: look for it further down.'),
    );
  emit(
    'say',
    a.step !== b.step
      ? t(
          'Where I asked for {0}, there is {1}. Count from the line of the clef, which is G.',
          over[i],
          tone(nameOf(b)),
        )
      : t(
          '{0} is on its line or in its space, but its sign is not right: look at what its name says.',
          over[i],
        ),
  );
}
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        secret
          ? t('Think which notes they are, and put each one in its place, with its sign if it has one.')
          : t('Put each note in its place, and the sign that its name says in front of it.')
      "
    />
    <StaffPad v-model="mine" :fifths="fifths ?? 0" signs :over="over" :each="each" />
    <div class="acts">
      <button v-if="!each || each.includes(false)" class="btn main" :disabled="!full && !each" @click="hand">
        <Icon :name="each ? 'undo' : 'check'" />{{ each ? t('Mend the wrong ones') : t('Hand it in') }}
      </button>
    </div>
  </div>
</template>
