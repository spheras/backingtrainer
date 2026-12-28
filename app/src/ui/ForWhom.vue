<script setup lang="ts">
import { computed, ref } from 'vue';
import { t } from '../core/i18n';
import { fits, foreign, moved, possible } from '../core/instruments';
import { instrument, teacher, teachers } from '../core/teachers';
import type { PieceCard } from '../core/types';
import Face from './Face.vue';
import Icon from './Icon.vue';
import Instruments from './Instruments.vue';
import Sheet from './Sheet.vue';
import Theirs from './Theirs.vue';
/** For which instrument the pieces are being shown, and a way to change it; and of one of them, how far that takes it from its original */
const p = defineProps<{ card?: PieceCard; /** of a duet, the voice that is played */ part?: 1 | 2 }>(),
  emit = defineEmits<{ changed: [] }>(),
  open = ref(false),
  never = computed(() => !!p.card && !possible(p.card)),
  /** A work of another instrument says first which one it is for, and then the one at hand: the other way round it looked as if it were for this one */
  other = computed(() => p.card && foreign(p.card)),
  of = computed(
    () => other.value ?? (p.card && p.card.library === teacher.value?.id ? teacher.value : undefined),
  ),
  mine = computed(() =>
    teacher.value ? [instrument.value.title.toLowerCase(), teacher.value.name] : ['', ''],
  ),
  notes = computed(() => {
    if (!p.card) return [];
    // What was written for it is where it has to be, even if it sounds an octave from where it is read
    const own = of.value && !other.value,
      { page, sound } = own ? { page: 0, sound: 0 } : moved(p.card, p.part),
      l = other.value ? [t('Your instrument now: {0}, with {1}.', ...mine.value)] : [];
    if (never.value) return [...l, t('It has notes that are impossible on your instrument.')];
    if (page % 12)
      l.push(t('The page is written in another key, so that on your instrument it sounds in its own.'));
    else if (page > 0) l.push(t('The page is written an octave higher than the original, in the same key.'));
    else if (page < 0) l.push(t('The page is written an octave lower than the original, in the same key.'));
    else if (sound > 0)
      l.push(t('The page is the original, and on your instrument it sounds an octave higher.'));
    else if (sound < 0)
      l.push(t('The page is the original, and on your instrument it sounds an octave lower.'));
    if (!fits(p.card, undefined, p.part)) l.push(t('It has very high notes for your instrument.'));
    return l;
  });
</script>
<template>
  <button
    v-if="teacher && (teachers.length > 1 || notes.length)"
    class="w press"
    :class="{ never }"
    @click="open = true"
  >
    <Theirs v-if="card && other" :card="card" :part="part" /><Face v-else :size="48" /><span class="grow"
      ><b>{{
        of
          ? t('Work for {0}, from the library of {1}', of.instrument.title.toLowerCase(), of.name)
          : t('Your instrument: {0}, with {1}', ...mine)
      }}</b
      ><small v-for="n in notes" :key="n">{{ n }}</small></span
    ><span v-if="teachers.length > 1" class="go">{{ t('Change') }}<Icon name="next" :size="18" /></span>
  </button>
  <Sheet v-if="open" :title="t('Your instrument')" @close="open = false"
    ><p class="dim">
      {{
        t(
          'Each instrument reaches some notes. If a piece does not fit in yours it is moved a whole octave, and its tune and its key stay the same.',
        )
      }}
    </p>
    <Instruments
      @chosen="
        open = false;
        emit('changed');
      "
  /></Sheet>
</template>
<style scoped>
.w {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  min-height: 60px;
  margin: 6px 0 10px;
  padding: 6px 16px 6px 10px;
  border-radius: 20px;
  background: var(--card);
  text-align: left;
}
.never {
  background: var(--coral);
  color: var(--on);
}
.never .go,
.never small {
  color: inherit !important;
}
.w b {
  display: block;
  font-weight: 600;
}
.w small {
  display: block;
  color: var(--dim);
  font-size: 15px;
}
.go {
  display: flex;
  align-items: center;
  gap: 4px;
  color: var(--dim);
}
p {
  margin: 0 0 16px;
}
</style>
