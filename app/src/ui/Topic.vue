<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { enough, honours } from '../core/exam';
import { t } from '../core/i18n';
import { back, go } from '../core/nav';
import { rungs } from '../core/ladder';
import { kids } from '../core/state';
import {
  beginAt,
  chapter,
  doneIn,
  markOf,
  missing,
  openBook,
  opens,
  over,
  said,
  say,
  settled,
  studied,
  timeOf,
  TIMES,
  titleOf,
  topic,
} from '../core/theory';
import { rungsAbout, worksAt } from '../core/training';
import Icon from './Icon.vue';
import Needs from './Needs.vue';
import Teacher from './Teacher.vue';
import WorkRows from './WorkRows.vue';
/** A topic of the syllabus: what it is built on, its lessons, and how one knows that it is known. It can always be opened, to go over it. */
const p = defineProps<{ id: string }>();
onMounted(() => void openBook().catch(() => {}));
const u = computed(() => topic(p.id)),
  lost = computed(() => (u.value ? missing(u.value) : [])),
  needs = computed(() => (u.value?.needs ?? []).flatMap((id) => topic(id) ?? [])),
  next = computed(() => u.value?.lessons.find((id) => !studied(id))),
  mark = computed(() => (u.value ? markOf(u.value) : undefined)),
  known = computed(() => !!u.value && over(u.value));
/** Where it is practised without an end, and what it opens on the instrument */
const practice = computed(() =>
    rungsAbout(p.id).map((r) => ({
      ...r,
      id: `${r.ladder}.${r.rung}`,
      title: rungs(r.ladder)[r.rung - 1].title,
    })),
  ),
  works = computed(() => {
    const l = practice.value.map((r) => worksAt(r.ladder, r.rung, 3));
    return [...new Set([0, 1, 2].flatMap((i) => l.flatMap((x) => x[i] ?? [])))].slice(0, 6);
  });
const says = computed(() => {
  const x = u.value!;
  if (known.value && !settled(x))
    return t('You told me that you know this. If you want to be sure, here you have its lessons.');
  if (known.value)
    return t('This topic is settled. Come in whenever you like: going over things is also learning.');
  if (needs.value.length && lost.value.length && !doneIn(x))
    return t(
      'I am going to explain this to you: {0}. For that you need to know a few things. Tick the ones that you know, and I believe you.',
      x.title,
    );
  if (!next.value && x.test)
    return t('You have done all its lessons. With its test we will know that it is yours.');
  return doneIn(x) ? t('We go on where we were.') : t('Let us see it slowly, from the beginning.');
});
const learn = (id: string) => void go({ theory: id }),
  open = (id: string) => void go({ theory: `@${id}` }),
  test = (id: string) => void go({ exam: `topic.${id}` });
</script>
<template>
  <div class="screen">
    <div v-if="u" class="mid tp">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <div>
          <p class="kick">{{ t('Course {0}', u.grade) }} · {{ t('Topic {0}', u.number) }}</p>
          <h1>{{ u.title }}</h1>
        </div>
      </header>
      <Teacher :text="says" :head="known ? 'arms' : 'book'" :size="112" />
      <p class="lead">{{ u.aim }}</p>

      <section v-if="needs.length" class="panel">
        <h2>{{ t('What you need to know first') }}</h2>
        <Needs :of="needs" />
      </section>

      <section class="panel">
        <h2>{{ t('Its lessons') }}</h2>
        <button
          v-for="(lesson, i) in u.lessons"
          :key="lesson"
          class="row"
          :class="{ on: lesson === next && !lost.length }"
          @click="learn(lesson)"
        >
          <span class="no num" :class="{ ok: studied(lesson) }"
            ><Icon v-if="studied(lesson)" name="check" :size="20" /><template v-else>{{
              i + 1
            }}</template></span
          ><span class="grow"
            ><b>{{ titleOf(lesson) }}</b
            ><small v-if="timeOf(lesson) !== 'class'">{{ t(TIMES[timeOf(lesson)]) }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <button v-if="u.test" class="row" @click="test(u.id)">
          <span class="no" :class="{ ok: known }"><Icon :name="known ? 'check' : 'pencil'" :size="20" /></span
          ><span class="grow"
            ><b>{{ t('The test of this topic') }}</b
            ><small>{{
              mark
                ? honours(mark)
                  ? t('Passed without a mistake')
                  : known
                    ? t('Passed: {0} of {1}', mark.best, mark.of)
                    : t('So far, {0} of {1}. With {2} it is passed.', mark.best, mark.of, enough(mark.of))
                : t('{0} questions. If you know it already, begin here.', u.test.long)
            }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <div class="acts">
          <button v-if="next" class="btn big" :class="lost.length ? 'soft' : 'main'" @click="learn(next)">
            {{ lost.length ? t('Go in all the same') : doneIn(u) ? t('Go on') : t('Begin') }}</button><button
            v-else-if="u.test && !known"
            class="btn main big"
            @click="test(u.id)"
          >
            {{ t('Take the test') }}</button
          ><button
            v-if="u.drill"
            class="btn soft big"
            @click="go({ exam: `${u.drill.subject}.${u.drill.grade}` })"
          >
            {{ t('Practise') }}
          </button>
        </div>
      </section>

      <section v-if="practice.length" class="panel">
        <h2>{{ t('To make it yours') }}</h2>
        <button v-for="r in practice" :key="r.id" class="row" @click="go({ train: r.id })">
          <span class="no"><Icon :name="r.ladder === 'rhythm' ? 'metronome' : 'music'" :size="20" /></span
          ><span class="grow"
            ><b>{{ t(r.title) }}</b
            ><small>{{ t('Whole pages, day after day') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <template v-if="works.length">
          <h3>{{ t('Works that you can play with this') }}</h3>
          <WorkRows :of="works" />
        </template>
      </section>

      <section v-if="opens(u).length" class="panel">
        <h2>{{ t('What comes after it') }}</h2>
        <p class="dim">{{ t('These topics are built on this one.') }}</p>
        <div class="acts">
          <button v-for="x in opens(u)" :key="x.id" class="btn soft" @click="open(x.id)">
            {{ x.title }}
          </button>
        </div>
      </section>

      <div v-if="!kids" class="acts end">
        <button v-if="u.id !== chapter?.id && !known" class="btn soft" @click="beginAt(u)">
          {{ t('Follow the course from here') }}</button><button
          v-if="!settled(u)"
          class="btn soft"
          @click="say(u, !said(u))"
        >
          {{ said(u) ? t('I do not know it, after all') : t('I already know this') }}
        </button>
      </div>
    </div>
  </div>
</template>
<style scoped>
.tp {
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
.kick {
  color: var(--gold);
  font-weight: 600;
}
h1 {
  font-size: clamp(26px, 5vw, 38px);
  line-height: 1.1;
}
h2 {
  margin-bottom: 8px;
  font-size: 22px;
}
.panel {
  margin: 0;
}
.row svg {
  flex: none;
}
.ok {
  color: var(--leaf);
}
h3 {
  margin: 16px 0 4px;
  font-size: 18px;
  color: var(--dim);
}
.row b,
small {
  display: block;
}
.row b {
  font-weight: 600;
}
small {
  color: var(--dim);
  font-size: 15px;
}
.row {
  width: 100%;
  min-height: 58px;
  text-align: left;
}
.row.on b {
  color: var(--gold);
}
.no {
  display: grid;
  flex: none;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--card2);
  font-weight: 700;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
}
.acts .big {
  flex: 1 1 auto;
}
.end {
  margin: 0;
}
</style>
