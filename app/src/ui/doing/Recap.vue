<script lang="ts">
/** Which question one was in: whoever goes to look something up comes back to it */
const left = new WeakMap<object, number>();
</script>
<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Count from './Count.vue';
import Quiz from './Quiz.vue';
/** What has been learnt, a question at a time. Whoever does not know one is taken back to where it was explained. */
const p = defineProps<{ of: NonNullable<Page['recap']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean]; leap: [id: string] }>();
const at = ref(Math.min(left.get(p.of) ?? 0, p.of.length - 1)),
  well = ref(false),
  slipped = ref(false);
onMounted(() => at.value && emit('say', t('Here we were. Let us see now.')));
function say(text: string, good?: boolean) {
  if (!good) slipped.value = true;
  emit('say', text, good);
}
function on() {
  if (at.value + 1 >= p.of.length) {
    left.delete(p.of);
    well.value = false;
    at.value++;
    emit('say', t('You know it, and you have shown it. Well done!'), true);
    return emit('done');
  }
  left.set(p.of, ++at.value);
  well.value = slipped.value = false;
  emit('say', '');
}
</script>
<template>
  <div class="dg">
    <Count :at="at + (well ? 1 : 0)" :of="of.length" />
    <Quiz v-if="of[at]" :key="at" :of="of[at]" @say="say" @done="well = true" />
    <button v-if="well" class="btn main mid1" @click="on">
      {{ at + 1 < of.length ? t('Next one') : t('That was the last one') }}
    </button>
    <button v-else-if="slipped && of[at]?.back" class="btn soft mid1" @click="emit('leap', of[at].back!)">
      <Icon name="eye" />{{ t('See again where it was explained') }}
    </button>
  </div>
</template>
