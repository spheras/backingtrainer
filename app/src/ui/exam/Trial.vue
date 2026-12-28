<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
import { PACE, right, type Ladder } from '../../core/ladder';
import type { Read } from '../../core/reader';
import Icon from '../Icon.vue';
import Teacher from '../Teacher.vue';
/** How a whole score of the exam of a course went. What went wrong is marked on the page, over this. */
const p = defineProps<{
  of: Read;
  ladder: Ladder;
  trial: { grade: number; passed: boolean; slow: boolean; over: boolean };
}>();
defineEmits<{ close: []; again: []; back: [] }>();
const rhythm = computed(() => p.ladder === 'rhythm');
const says = computed(() => {
  if (p.trial.over)
    return t('And with this one, all of it is done: course {0} is yours. Congratulations!', p.trial.grade);
  if (p.trial.passed) return t('Passed! This part is kept, and you need not do it again.');
  if (p.trial.slow)
    return t('In an exam the music goes at its speed. Take another one, without making it slower.');
  if (right(p.of) && (p.of.pace ?? PACE) < PACE)
    return t('All of it right, but still spelling: at least {0} notes a minute are needed.', PACE);
  return right(p.of)
    ? t('It was going well, but it has to be read to the end.')
    : t(
        'Not yet, and nothing is lost: nine out of ten are needed. Look at what went wrong, and try another.',
      );
});
</script>
<template>
  <section class="td" role="status">
    <button class="x" :aria-label="t('Look at the score')" @click="$emit('close')">
      <Icon name="close" :size="20" />
    </button>
    <Teacher :text="says" :head="trial.passed ? 'arms' : 'book'" :size="72" />
    <p class="how">
      <b class="num">{{ of.ok }}/{{ of.of }}</b
      ><span>{{ rhythm ? t('in their place') : t('at the first touch') }}</span
      ><template v-if="of.rushed"
        ><b class="num">{{ of.rushed }}</b
        ><span>{{ t('too early') }}</span></template
      ><template v-if="of.dragged"
        ><b class="num">{{ of.dragged }}</b
        ><span>{{ t('too late') }}</span></template
      ><template v-if="of.extra"
        ><b class="num">{{ of.extra }}</b
        ><span>{{ t('where there was nothing') }}</span></template
      >
    </p>
    <div class="acts">
      <button class="btn" :class="trial.passed ? 'main first' : 'soft'" @click="$emit('back')">
        {{ trial.passed ? t('Go on') : t('Back to the exam') }}</button><button
        v-if="!trial.passed"
        class="btn main first"
        @click="$emit('again')"
      >
        <Icon name="next" />{{ t('Another score') }}
      </button>
    </div>
  </section>
</template>
<style scoped src="../train/told.css"></style>
