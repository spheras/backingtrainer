<script setup lang="ts">
import { computed, onMounted, provide, ref, watch } from 'vue';
import { doingOf } from '../core/doing';
import { t } from '../core/i18n';
import { back, swap } from '../core/nav';
import { kids } from '../core/state';
import { chapters, due, learnt, lessonFor, nextLesson, openBook, over, titleOf } from '../core/theory';
import { summon } from './Maestro.vue';
import { hearing } from './hearing';
import Icon from './Icon.vue';
import LessonPage from './LessonPage.vue';
import Teacher from './Teacher.vue';
import { keyboard, TOOL } from './tool';
import './lesson.css';
/** A lesson of the head of the academy: its pages are those of any teacher, but what is touched in them is a keyboard */
const p = defineProps<{ id: string }>();
provide(TOOL, keyboard);
const ear = hearing(),
  lesson = computed(() => lessonFor(p.id)),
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
onMounted(() => {
  summon();
  openBook().catch(() => {});
});
watch(at, () => {
  did.value = false;
  top.value?.scrollTo(0, 0);
});
watch(end, (e) => e && void learnt(p.id));
const unit = computed(() => chapters.value.find((u) => u.lessons.includes(p.id))),
  last = computed(() => !!unit.value && over(unit.value));
const bye = computed(() =>
  !last.value
    ? t('Well done! That is all for this lesson.')
    : due.value && !kids.value
      ? t('Well done! With this one the grade is over: its exams are waiting for you.')
      : t('Well done! With this one the unit is over.'),
);
</script>
<template>
  <div ref="top" class="screen">
    <div class="mid ln">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ lesson?.title }}</h1>
      </header>
      <template v-if="lesson">
        <div class="bar" aria-hidden="true">
          <i v-for="(_, i) in steps.length + 1" :key="i" :class="{ ok: i <= at }" />
        </div>
        <LessonPage
          v-if="step"
          :key="at"
          :page="step"
          :n="at"
          :hands="lesson.hands"
          :ear="ear"
          head
          @done="did = true"
        />
        <section v-else class="pg"><Teacher :text="bye" head="arms" stage /></section>
        <footer :class="{ col: end }">
          <template v-if="end"
            ><button v-if="nextLesson" class="btn main big" @click="swap({ theory: nextLesson })">
              {{ t('Next: {0}', titleOf(nextLesson)) }}</button
            ><button class="btn big" :class="nextLesson ? 'soft' : 'main'" @click="back()">
              {{ t('Finish') }}
            </button></template
          ><template v-else
            ><button v-if="at" class="btn soft" @click="at--">{{ t('Back') }}</button
            ><button class="btn big" :class="left ? 'soft' : 'main'" @click="at++">
              {{ left ? t('Skip it') : t('Next') }}
            </button></template
          >
        </footer>
      </template>
    </div>
  </div>
</template>
