<script setup lang="ts">
import { computed, ref } from 'vue';
import { figure, PASSED, said, TOP, type Played } from '../core/audition';
import { dated } from '../core/coach';
import { t } from '../core/i18n';
import { go } from '../core/nav';
import { pieces } from '../core/state';
import CertificateSheet from './CertificateSheet.vue';
import MarkBars from './MarkBars.vue';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
/** The best mark of a work, with what it is made of, and its certificate if it is a pass */
const p = defineProps<{ of: Played }>(),
  emit = defineEmits<{ close: [] }>();
const paper = ref(false),
  there = computed(() => pieces.value.some((c) => c.id === p.of.piece));
function open() {
  emit('close');
  void go({ piece: p.of.piece, exam: null, prizes: false });
}
</script>
<template>
  <CertificateSheet v-if="paper" :of="{ work: of }" @close="emit('close')" />
  <Sheet v-else :title="of.title" @close="emit('close')">
    <p class="big num" :class="{ ok: of.mark >= PASSED, top: of.mark >= TOP }">
      {{ figure(of.mark) }}<small>/10</small> <span>{{ t(said(of.mark)) }}</span>
    </p>
    <p class="dim">{{ dated(of.at, true) }}</p>
    <MarkBars :of="of" />
    <div class="acts">
      <button v-if="of.mark >= PASSED" class="btn main" @click="paper = true">
        <Icon name="file" />{{ t('Your certificate') }}</button
      ><button v-if="there" class="btn soft" @click="open">{{ t('Go to the work') }}</button>
    </div>
  </Sheet>
</template>
<style scoped>
.big {
  font: 800 56px/1 var(--display);
}
.big small {
  font-size: 0.45em;
  color: var(--dim);
}
.big span {
  font-size: 24px;
  margin-left: 10px;
}
.ok span {
  color: var(--teal);
}
.top span {
  color: var(--amber);
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 20px;
}
.acts .btn {
  flex: 1 1 180px;
}
</style>
