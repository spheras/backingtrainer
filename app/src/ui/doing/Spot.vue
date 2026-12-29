<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { differing, drawnLine, systems } from '../../core/doing';
import { t } from '../../core/i18n';
import type { Line, Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import Count from './Count.vue';
import { sounding } from './sounding';
import Todo from './Todo.vue';
/** One bar is not as it sounds, or is badly written: which one? It is touched, and then it is said why. */
const p = defineProps<{ of: NonNullable<Page['spot']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  s = sounding(),
  i = ref(0),
  over = ref(false),
  got = ref<number[]>([]),
  no = ref(-1),
  now = computed(() => p.of.of[i.value]),
  /** those that have to be found, from 0 */ wrong = computed(() => differing(now.value)),
  told = computed(() => got.value.length === wrong.value.length),
  each = computed(() => ({
    ...(no.value >= 0 && { [no.value]: 'no' as const }),
    ...Object.fromEntries(got.value.map((b) => [b, 'ok' as const])),
  })),
  rows = computed(() => systems(drawnLine(now.value), narrow ? 2 : 4));
const line = (music = now.value.music): Line => ({ bpm: 84, ...now.value, music });
const hear = (written = false) =>
  s.on.value
    ? s.still()
    : void s.line(line(written ? undefined : now.value.heard), !!now.value.meter, written ? 'as' : 'it');
let first = 0;
const begin = () => {
  if (now.value.heard) first = window.setTimeout(() => hear(), 1200);
};
onMounted(begin);
onBeforeUnmount(() => clearTimeout(first));
function tap(b: number) {
  if (told.value || got.value.includes(b)) return;
  clearTimeout(first);
  if (!wrong.value.includes(b)) {
    no.value = b;
    return emit(
      'say',
      now.value.heard
        ? t('That bar sounds as it is written. Listen again, and follow it with your finger.')
        : t('There is nothing wrong in that bar. Look at the others.'),
    );
  }
  no.value = -1;
  got.value = [...got.value, b];
  emit('say', told.value ? now.value.why : t('That is one of them. There is another.'), true);
}
function next() {
  s.still();
  if (i.value === p.of.of.length - 1) {
    over.value = true;
    emit('say', t('That is all of them. Well done!'), true);
    return emit('done');
  }
  i.value++;
  got.value = [];
  no.value = -1;
  emit('say', '');
  begin();
}
</script>
<template>
  <div class="dg">
    <Count v-if="of.of.length > 1" :at="over ? of.of.length : i" :of="of.of.length" />
    <Todo
      :text="
        of.ask ??
        (now.heard
          ? t('Follow the page while it sounds. One bar is not as it is written: touch it.')
          : t('Something is badly written. Touch the bar where it is.'))
      "
    />
    <Leaf
      :rows="rows"
      :size="narrow ? 46 : 52"
      :at="s.on.value === 'as' ? s.note.value : -1"
      :touch="told ? undefined : 'bar'"
      :each="each"
      @tap="tap"
    />
    <div class="acts">
      <button v-if="now.heard || told" class="btn soft" @click="hear()">
        <Icon :name="s.on.value === 'it' ? 'pause' : 'volume'" />{{
          s.on.value === 'it' ? t('Stop') : now.heard ? t('Hear it') : t('Hear how it goes')
        }}</button
      ><button v-if="now.heard && told" class="btn soft" @click="hear(true)">
        <Icon :name="s.on.value === 'as' ? 'pause' : 'volume'" />{{ t('As it is written') }}</button
      ><button v-if="told && !over" class="btn main" @click="next">
        {{ i < of.of.length - 1 ? t('Next one') : t('That was the last one') }}
      </button>
    </div>
  </div>
</template>
