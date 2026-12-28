<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { go } from '../core/nav';
import { seat } from '../core/teacher';
import { teacher } from '../core/teachers';
import { begun, chapter, chapters } from '../core/theory';
import Icon from './Icon.vue';
/** In which course one is, of theory and of the instrument: always in sight, and one touch away from the whole syllabus, where it is changed */
defineEmits<{ road: [] }>();
const topic = computed(() =>
  begun.value && chapter.value
    ? {
        n: chapter.value.grade,
        i: Number(chapter.value.number.split('.')[1]),
        of: chapters.value.filter((u) => u.grade === chapter.value!.grade).length,
        title: chapter.value.title,
      }
    : null,
);
</script>
<template>
  <nav class="seats" :aria-label="t('Your courses')">
    <button v-if="chapters.length" class="st press" @click="go({ theory: '' })">
      <span class="grow"
        ><small>{{ t('Theory') }}</small
        ><b>{{
          topic ? t('Course {0}', topic.n) : begun ? t('All of it done') : t('Without a course yet')
        }}</b
        ><small v-if="topic">{{ t('{0} of {1}', topic.i, topic.of) }} · {{ topic.title }}</small
        ><small v-else>{{
          begun ? t('Whenever you like, go over it') : t('Tell me how you read')
        }}</small></span
      ><Icon name="next" :size="18" /></button
    ><button v-if="teacher?.course?.length" class="st press" @click="$emit('road')">
      <span class="grow"
        ><small>{{ teacher.instrument.title }}</small
        ><b>{{ seat ? t('Course {0}', seat.n) : t('All of it done') }}</b
        ><small v-if="seat">{{ t('{0} of {1}', seat.i, seat.of) }} · {{ seat.title }}</small></span
      ><Icon name="next" :size="18" />
    </button>
  </nav>
</template>
<style scoped>
.seats {
  display: flex;
  gap: 10px;
}
.st {
  display: flex;
  flex: 1 1 0;
  align-items: flex-start;
  gap: 6px;
  min-width: 0;
  min-height: 64px;
  padding: 10px 10px 10px 16px;
  border-radius: var(--r);
  background: var(--card);
  text-align: left;
}
.grow {
  min-width: 0;
}
b,
small {
  display: block;
}
b {
  font: 700 19px/1.2 var(--display);
}
small {
  color: var(--dim);
  font-size: 14px;
  line-height: 1.3;
}
small:first-child {
  color: var(--gold);
  font-weight: 600;
}
svg {
  flex: none;
  align-self: center;
}
</style>
