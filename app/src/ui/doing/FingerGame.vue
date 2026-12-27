<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { t } from '../../core/i18n';
import { numberOf } from '../../core/hands';
import type { Page } from '../../core/teachers';
import OpenHand from '../OpenHand.vue';
import Progress from './Count.vue';
import { useTool } from '../tool';
/** Which finger is that one. Once each has been asked for, the numbers go away, and come back if it goes wrong. */
const p = defineProps<{ of: NonNullable<Page['finger']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const NAMES = ['thumb', 'index finger', 'middle finger', 'ring finger', 'little finger'];
const tool = useTool(),
  at = ref(0),
  wave = ref<number>(),
  no = ref<number[]>([]),
  want = computed(() => p.of.ask[at.value]),
  number = computed(() => numberOf(p.of.hand, want.value - 1, tool.value.instrument.numbers)),
  blank = computed(() => p.of.ask.slice(0, at.value).includes(want.value) && !no.value.length);
let wait = 0;
function tap(k: number) {
  if (wave.value !== undefined || want.value === undefined) return;
  if (k !== want.value - 1) {
    if (!no.value.includes(k)) no.value = [...no.value, k];
    const n = numberOf(p.of.hand, k, tool.value.instrument.numbers);
    emit(
      'say',
      n
        ? t('That one is {0}. Look for {1}.', n, number.value || t(NAMES[want.value - 1]))
        : t('Nearly! Look again.'),
    );
    return;
  }
  wave.value = k;
  emit('say', t('That is it!'), true);
  wait = window.setTimeout(() => {
    wave.value = undefined;
    no.value = [];
    at.value++;
    if (at.value >= p.of.ask.length) emit('done');
    else emit('say', '');
  }, 950);
}
onBeforeUnmount(() => clearTimeout(wait));
</script>
<template>
  <div class="dg">
    <Progress :at="at" :of="of.ask.length" />
    <p v-if="want" class="asked" role="status">
      <b v-if="number">{{ number }}</b><template v-else>{{ t(NAMES[want - 1]) }}</template>
    </p>
    <OpenHand :side="of.hand" :blank="blank" :wave="wave" :no="no" touch @tap="tap" />
  </div>
</template>
