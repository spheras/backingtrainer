<script setup lang="ts">
import { computed, onMounted, provide, ref, watch } from 'vue';
import { doingOf } from '../core/doing';
import { t } from '../core/i18n';
import { back, go, swap } from '../core/nav';
import { kids } from '../core/state';
import {
  due,
  learnt,
  lessonFor,
  nextLesson,
  openFor,
  over,
  studied,
  timeOf,
  TIMES,
  titleOf,
  topicOf,
} from '../core/theory';
import { summon } from './Maestro.vue';
import { hearing } from './hearing';
import Icon from './Icon.vue';
import LessonPage from './LessonPage.vue';
import Teacher from './Teacher.vue';
import { keyboard, TOOL } from './tool';
import { walk } from './walk';
import './lesson.css';
/** A lesson of the head of the academy: its pages are those of any teacher, but what is touched in them is a keyboard */
const p = defineProps<{ id: string }>();
provide(TOOL, keyboard);
const ear = hearing(),
  lesson = computed(() => lessonFor(p.id)),
  time = computed(() => timeOf(p.id)),
  steps = computed(() => lesson.value?.steps ?? []),
  at = ref(0),
  did = ref(false),
  top = ref<HTMLElement>(),
  step = computed(() => steps.value[at.value]),
  end = computed(() => !!steps.value.length && at.value >= steps.value.length),
  left = computed(() => {
    const d = step.value && doingOf(step.value);
    return !!d && d !== 'show' && !did.value;
  });
const way = walk(
    () => p.id,
    () => steps.value,
    at,
  ),
  { from, part } = way;
onMounted(() => {
  summon();
  bring();
});
const failed = ref(false),
  bring = () => {
    failed.value = false;
    openFor(p.id).catch(() => (failed.value = true));
  };
watch(() => p.id, bring);
watch(at, () => {
  did.value = false;
  top.value?.scrollTo(0, 0);
});
watch(end, (e) => e && void learnt(p.id));
const unit = computed(() => topicOf(p.id)),
  /** what is left of this topic, and then its test: one topic is finished before another one */ rest =
    computed(() => unit.value?.lessons.find((id) => id !== p.id && !studied(id))),
  test = computed(() => !!unit.value?.test && !over(unit.value) && !rest.value),
  following = computed(() => rest.value ?? (test.value ? undefined : nextLesson.value)),
  last = computed(() => !!unit.value && !rest.value);
const bye = computed(() =>
  !last.value
    ? rest.value && timeOf(rest.value) === 'homework'
      ? t(
          'Well done! That is all for today. There is homework, to be done better tomorrow than now: what is slept on stays.',
        )
      : t('Well done! That is all for this lesson.')
    : test.value
      ? t(
          'Well done! You have been through the whole topic. A short test, and we will know that it is yours.',
        )
      : due.value && !kids.value
        ? t('Well done! With this one the course is over: its exam is waiting for you.')
        : t('Well done! With this one the unit is over.'),
);
</script>
<template>
  <div ref="top" class="screen">
    <div class="mid ln">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <div>
          <p v-if="lesson && time !== 'class'" class="kick">{{ t(TIMES[time]) }}</p>
          <h1>{{ lesson?.title }}</h1>
        </div>
      </header>
      <section v-if="failed" class="pg">
        <p>{{ t('The course could not be brought. Is there a connection?') }}</p>
        <button class="btn main" @click="bring">{{ t('Try again') }}</button>
      </section>
      <template v-else-if="lesson && steps.length">
        <div class="bar" aria-hidden="true">
          <i v-for="(_, i) in steps.length + 1" :key="i" :class="{ ok: i <= at }" />
        </div>
        <h2 v-if="part && step" class="part">
          <small>{{ part.n }}/{{ part.of }}</small> {{ part.says }}
        </h2>
        <LessonPage
          v-if="step"
          :key="at"
          :page="step"
          :n="at"
          :hands="lesson.hands"
          :ear="ear"
          head
          @done="did = true"
          @leap="way.leap"
        />
        <section v-else class="pg"><Teacher :text="bye" head="arms" stage /></section>
        <footer :class="{ col: end }">
          <template v-if="end"
            ><button
              v-if="test"
              class="btn main big"
              @click="(swap({ theory: `@${unit!.id}` }), go({ exam: `topic.${unit!.id}` }))"
            >
              {{ t('The test of this topic') }}</button
            ><button
              v-else-if="following"
              class="btn big"
              :class="timeOf(following) === 'homework' ? 'soft' : 'main'"
              @click="swap({ theory: following })"
            >
              {{ t('Next: {0}', titleOf(following)) }}</button
            ><button
              class="btn big"
              :class="(following && timeOf(following) !== 'homework') || test ? 'soft' : 'main'"
              @click="back()"
            >
              {{ t('Finish') }}
            </button></template
          ><template v-else
            ><button v-if="from !== null" class="btn main big" @click="way.back()">
              {{ t('Back to the question') }}</button
            ><button v-if="at && from === null" class="btn soft" @click="at--">{{ t('Back') }}</button
            ><button v-if="from === null" class="btn big" :class="left ? 'soft' : 'main'" @click="at++">
              {{ left ? t('Skip it') : t('Next') }}
            </button></template
          >
        </footer>
      </template>
    </div>
  </div>
</template>
