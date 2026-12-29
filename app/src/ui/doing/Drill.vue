<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { another, isRight, SUBJECTS, type Given, type Grade } from '../../core/exam';
import { aboutFor } from '../../core/honours';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Question from '../Question.vue';
import { useTool } from '../tool';
import Count from './Count.vue';
/** Questions that the app writes. As many stars as right ones; the wrong ones are explained, and another one comes. */
const p = defineProps<{ of: NonNullable<Page['drill']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const tool = useTool(),
  subject = SUBJECTS.find((s) => s.id === p.of.subject) ?? SUBJECTS[0],
  grade = Math.max(1, Math.min(5, p.of.grade)) as Grade,
  goal = p.of.long ?? 5,
  make = (before?: ReturnType<typeof another>) =>
    another(subject, grade, aboutFor(grade), before, Math.random, p.of.only, p.of.notes),
  q = ref(make()),
  given = ref<Given>({}),
  shown = ref(false),
  stars = ref(0),
  ok = computed(() => isRight(q.value, given.value, tool.value.positions)),
  ready = computed(() => Object.keys(given.value).length > 0);
let wait = 0;
function look() {
  shown.value = true;
  if (!ok.value) return emit('say', t('Not this time. Look why, and another one comes.'));
  stars.value++;
  emit('say', t('That is it!'), true);
  if (stars.value >= goal) emit('done');
  else wait = window.setTimeout(next, 1500);
}
function next() {
  clearTimeout(wait);
  q.value = make(q.value);
  given.value = {};
  shown.value = false;
  emit('say', '');
}
/** What is chosen among several is an answer at once */
function answer(g: Given) {
  given.value = g;
  if (g.pick !== undefined && !shown.value) look();
}
onBeforeUnmount(() => clearTimeout(wait));
</script>
<template>
  <div class="dg">
    <Count :at="stars" :of="goal" />
    <Question
      :key="q.ask + JSON.stringify(q.music ?? q.heard ?? q.midi)"
      :model-value="given"
      :q="q"
      :grade="grade"
      :shown="shown"
      @update:model-value="answer"
    />
    <button v-if="!shown && ready" class="btn main" @click="look">{{ t('This is my answer') }}</button>
    <button v-else-if="shown && stars < goal" class="btn soft mid1" @click="next">
      {{ t('Another one') }}
    </button>
  </div>
</template>
