<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { passed, type Grade } from '../../core/exam';
import { partId, PARTS, type Part } from '../../core/exam/course';
import { resultOf } from '../../core/honours';
import { t } from '../../core/i18n';
import { rungs } from '../../core/ladder';
import { back, go } from '../../core/nav';
import { profile } from '../../core/state';
import {
  accredited,
  askedIn,
  chapters,
  courseTitle,
  opened,
  openYear,
  proved,
  sheetFor,
  topOf,
} from '../../core/theory';
import { warmUp } from '../../score/client';
import CertificateSheet from '../CertificateSheet.vue';
import Icon from '../Icon.vue';
import Seal from '../Seal.vue';
import Teacher from '../Teacher.vue';
/** The exam of a whole course: its parts, which of them are done, and what each one asks for. In any order, and on as many days as one likes. */
const p = defineProps<{ grade: Grade }>();
onMounted(() => {
  void openYear(p.grade).catch(() => {});
  void warmUp();
});
const paper = ref(false),
  all = computed(() => proved(p.grade)),
  got = (x: Part) => resultOf(partId(p.grade, x)),
  done = computed(() => PARTS.filter((x) => passed(got(x))).length);
const parts = computed(() =>
  PARTS.map((id) => {
    const [kind, n] = id.split('.'),
      r = got(id);
    return {
      id,
      ok: passed(r),
      icon: { theory: 'pencil', writing: 'text', dictation: 'ear', reading: 'music', rhythm: 'metronome' }[
        kind
      ] as 'pencil' | 'text' | 'ear' | 'music' | 'metronome',
      title: {
        theory: t('Questions'),
        writing: t('Writing'),
        dictation: t('Dictation'),
        reading: t('Reading a whole score, {0} of 2', n),
        rhythm: t('The rhythm of a whole score, {0} of 2', n),
      }[kind],
      says: {
        theory: opened(p.grade)
          ? t('{0} questions about everything in the course', askedIn(p.grade).long)
          : '',
        writing:
          p.grade > 1
            ? t('Notes on the stave, and what a signature changes')
            : t('Notes on the stave, by their names'),
        dictation: t('Melodies and rhythms: you hear them, and write them down'),
        reading: t(
          'On the keyboard. The hardest thing in it: {0}',
          t(rungs('reading')[topOf('reading', p.grade) - 1].title),
        ),
        rhythm: t(
          'On the drum. The hardest thing in it: {0}',
          t(rungs('rhythm')[topOf('rhythm', p.grade) - 1].title),
        ),
      }[kind],
      mark: r && !passed(r) ? t('So far, {0} of {1}', r.best, r.of) : '',
    };
  }),
);
const says = computed(() => {
  const n = profile.value?.name ?? '';
  if (all.value)
    return t('You have shown me that course {0} is yours, {1}. Here is your certificate.', p.grade, n);
  if (accredited(p.grade)) return t('You have passed a higher course, so I take this one as known, {0}.', n);
  if (done.value)
    return t(
      'You have {0} of {1} parts, {2}. The rest, whenever you like: what is passed is kept.',
      done.value,
      PARTS.length,
      n,
    );
  return t(
    'This is a real exam, {0}: long, and of doing things. Whoever passes it has the whole course, also without its lessons. Take each part on the day that you like, and as many times as you need.',
    n,
  );
});
const take = (x: Part) => void go(/^r/.test(x) ? sheetFor(p.grade, x) : { exam: partId(p.grade, x) });
</script>
<template>
  <div class="screen">
    <div v-if="chapters.length" class="mid ce">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ courseTitle(grade) }}</h1>
      </header>
      <Teacher :text="says" :head="all ? 'arms' : 'book'" :size="120" />
      <section v-if="all" class="panel won">
        <Seal :grade="grade" state="honours" />
        <button class="btn main big" @click="paper = true">
          <Icon name="file" />{{ t('Your certificate') }}
        </button>
      </section>
      <section class="panel ls">
        <button v-for="x in parts" :key="x.id" class="row" @click="take(x.id)">
          <span class="no" :class="{ ok: x.ok }"><Icon :name="x.ok ? 'check' : x.icon" :size="20" /></span
          ><span class="grow"
            ><b>{{ x.title }}</b
            ><small>{{ x.ok ? t('Passed') : x.mark || x.says }}</small></span
          ><Icon name="next" :size="20" />
        </button>
      </section>
      <p class="dim">
        {{
          t(
            'In the questions, the writing and the dictation, eight out of ten are needed. In what is read, nine.',
          )
        }}
      </p>
    </div>
    <CertificateSheet v-if="paper" :of="{ course: grade }" @close="paper = false" />
  </div>
</template>
<style scoped>
.ce {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
}
.panel {
  margin: 0;
}
.won {
  display: flex;
  align-items: center;
  gap: 18px;
}
.won .se {
  flex: none;
  width: 72px;
}
.won .btn {
  flex: 1;
  min-width: 0;
  height: auto;
  padding: 12px 18px;
  white-space: normal;
}
.ls .row {
  width: 100%;
  min-height: 64px;
  text-align: left;
}
.ls b,
small {
  display: block;
}
small {
  color: var(--dim);
  font-size: 15px;
}
.no {
  display: grid;
  flex: none;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: var(--card2);
}
.no.ok {
  color: var(--leaf);
}
.ls svg {
  flex: none;
}
</style>
