<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { barsOf, drawnLine, fraction } from '../../core/doing';
import { bars } from '../../core/exam';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import { sounding } from './sounding';
import Todo from './Todo.vue';
/** Music without its bar lines. A note is touched, and a line is put before it; again, and it goes. */
const p = defineProps<{ of: NonNullable<Page['lines']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  s = sounding(),
  whole = bars(p.of.music),
  all = whole.flat(),
  /** the first figure of each bar, but the first */ right = whole
    .slice(0, -1)
    .reduce<number[]>((l, b) => [...l, (l[l.length - 1] ?? 0) + b.length], []),
  cuts = ref<number[]>([]),
  bad = ref(-1),
  over = ref(false),
  /** beats of a bar */ unit = 4 / p.of.meter[1],
  drawn = computed(() => ({ ...drawnLine(p.of), bars: barsOf(all, cuts.value), end: 'plain' as const }));
function tap(i: number) {
  if (over.value || !i) return;
  s.still();
  bad.value = -1;
  cuts.value = cuts.value.includes(i)
    ? cuts.value.filter((x) => x !== i)
    : [...cuts.value, i].sort((a, b) => a - b);
}
function check() {
  if (cuts.value.join() === right.join()) {
    over.value = true;
    emit('say', t('That is it! Each bar has what it should.'), true);
    emit('done');
    return void s.line({ bpm: 84, ...p.of }, true);
  }
  const l = barsOf(all, cuts.value),
    long = (b: { d: number }[]) => b.reduce((a, x) => a + x.d, 0),
    i = l.findIndex((b, k) => b.length !== whole[k]?.length);
  bad.value = i;
  emit(
    'say',
    t(
      'Look at bar {0}, counting from the beginning of the line: its beats add up to {1}, and they should be {2}.',
      i + 1,
      fraction(long(l[i]) / unit),
      fraction(long(whole[i] ?? whole[0]) / unit),
    ),
  );
}
onBeforeUnmount(s.still);
</script>
<template>
  <div class="dg">
    <Todo
      :text="t('Touch a note to put a bar line before it. Touch it again to take it away. Count the beats!')"
    />
    <div class="sc">
      <Music
        :of="drawn"
        :size="narrow && all.length > 7 ? 40 : 54"
        :touch="over ? undefined : 'any'"
        :bars="bad < 0 ? {} : { [bad]: 'no' }"
        :at="s.note.value"
        @tap="tap"
      />
    </div>
    <div class="acts">
      <button
        v-if="over"
        class="btn soft"
        @click="s.on.value ? s.still() : void s.line({ bpm: 84, ...of }, true)"
      >
        <Icon :name="s.on.value ? 'pause' : 'volume'" />{{ s.on.value ? t('Stop') : t('Hear it') }}</button
      ><button v-else class="btn main" :disabled="!cuts.length" @click="check">
        {{ t('Is it right?') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.sc {
  overflow-x: auto;
  border-radius: 18px;
  background: #fbf5e6;
}
.sc :deep(svg) {
  min-width: min(100%, 460px);
}
</style>
