<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { GRADES, type Grade } from '../core/exam';
import { putOff } from '../core/honours';
import { t } from '../core/i18n';
import { back, go, route } from '../core/nav';
import { LEVELS } from '../core/practice';
import { kids, profile } from '../core/state';
import { desk, hired } from '../core/teacher';
import { teachers } from '../core/teachers';
import {
  accredited,
  beginAt,
  courseTitle,
  begun,
  chapter,
  chapters,
  doneIn,
  due,
  before,
  missing,
  nextLesson,
  openBook,
  READS,
  over,
  settled,
  studied,
  titleOf,
  type Chapter,
} from '../core/theory';
import Desk from '../ui/Desk.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import Maestro from '../ui/Maestro.vue';
import Teacher from '../ui/Teacher.vue';
import TheoryLesson from '../ui/TheoryLesson.vue';
import Topic from '../ui/Topic.vue';
/** The class of the head of the academy: reading and theory (docs/design/theory.md). It is there for everybody. For whoever has no teacher, it is
 *  the page of the class; for the others, a page that opens from theirs. */
const failed = ref(false);
const bring = () =>
  void openBook().then(
    () => (failed.value = false),
    () => (failed.value = true),
  );
onMounted(bring);
/** the course that is being looked at, before saying “here” */ const picked = ref<Grade>();
/** it is not one's course, and another one is wanted */ const moving = ref(false);
const asking = computed(() => (!begun.value || moving.value) && chapters.value.length > 0),
  fresh = computed(() => !chapters.value.some(doneIn));
const at = computed(() => chapter.value?.grade ?? 5);
const says = computed(() => {
  const n = profile.value?.name ?? '';
  if (moving.value)
    return t('You are in course {0}, {1}. Which one is yours? What you have done is kept.', at.value, n);
  if (asking.value)
    return t(
      'Welcome to my class, {0}. Here nothing is played: one learns to read music and to understand it. Where shall we begin?',
      n,
    );
  if (!chapter.value)
    return t('You have been through my whole course, {0}. Bravo! Practise so as not to forget it.', n);
  if (fresh.value) return t('Let us begin, {0}: five minutes, and something to do in each page.', n);
  if (due.value && !kids.value) return t('That course is over, {0}. Do you dare with its exam?', n);
  return doneIn(chapter.value)
    ? t('Here you are again, {0}! We go on where we were.', n)
    : t('Here you are again, {0}! Today, something new.', n);
});
/** The syllabus, by courses. It opens at one's own; a child sees as far as theirs, and not everything that is left. */
const courses = computed(() =>
    GRADES.flatMap((g) => {
      const units = chapters.value.filter((u) => u.grade === g);
      return units.length && (!kids.value || g <= (chapter.value?.grade ?? 5))
        ? [{ g, units, known: units.filter(over).length }]
        : [];
    }),
  ),
  seen = ref<Grade>(1),
  course = computed(() => courses.value.find((c) => c.g === seen.value) ?? courses.value[0]);
watch(
  () => chapter.value?.grade,
  (g) => g && (seen.value = g),
  { immediate: true },
);
const more = computed(() => !hired.value && !kids.value && teachers.value.length > 0);
const learn = (id: string) => void go({ theory: id }),
  open = (u: Chapter) => void go({ theory: `@${u.id}` });
/** What the topic of today is built on comes first; and with all its lessons over, its test */
const onward = (u: Chapter) =>
  nextLesson.value && (doneIn(u) || !missing(u).length) ? learn(nextLesson.value) : open(u);
const drill = (u: Chapter) => void go({ exam: `${u.drill!.subject}.${u.drill!.grade}` });
async function start(g: Grade) {
  await beginAt(g);
  moving.value = false;
  picked.value = undefined;
  seen.value = g;
}
</script>
<template>
  <Topic v-if="route.theory?.startsWith('@')" :id="route.theory.slice(1)" :key="route.theory" />
  <TheoryLesson v-else-if="route.theory" :id="route.theory" :key="route.theory" />
  <div v-else class="screen">
    <Desk v-if="desk && !hired" />
    <div v-else class="wide th">
      <header v-if="route.theory === ''">
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('Reading and theory') }}</h1>
      </header>
      <div v-if="failed" class="panel er">
        <p>{{ t('The course could not be brought. Is there a connection?') }}</p>
        <button class="btn" @click="bring">{{ t('Try again') }}</button>
      </div>
      <template v-if="chapters.length">
        <Teacher
          class="tea"
          :text="says"
          :head="asking || kids ? 'arms' : 'book'"
          :size="140"
          :stage="asking || kids"
        />
        <div v-if="asking" class="ask">
          <template v-for="(x, i) in READS" :key="i">
            <button
              class="btn soft op"
              :aria-expanded="picked === i + 1"
              @click="picked = picked === i + 1 ? undefined : ((i + 1) as Grade)"
            >
              <Level :n="i + 1" />{{ t(x) }}
            </button>
            <section v-if="picked === i + 1" class="panel pk">
              <h2>{{ t('Course {0}', i + 1) }}</h2>
              <p class="dim">{{ t('This is what one learns in it:') }}</p>
              <ul>
                <li v-for="u in chapters.filter((c) => c.grade === i + 1)" :key="u.id">{{ u.title }}</li>
              </ul>
              <p v-if="i" class="dim">
                {{
                  t(
                    'What comes before, I take as known: when something of it is needed, I will ask you, and you can always go back.',
                  )
                }}
              </p>
              <button class="btn main big" @click="start(picked!)">{{ t('This is my course') }}</button>
              <button v-if="i && !accredited(i)" class="btn soft" @click="go({ exam: `course.${i}` })">
                <Icon name="pencil" :size="20" />{{ t('I would rather prove it: the exam of course {0}', i) }}
              </button>
            </section>
          </template>
        </div>
        <template v-else>
          <section v-if="chapter" class="panel now">
            <p class="kick">
              <span v-if="!kids"
                >{{ t('Course {0}', chapter.grade) }} · {{ t('Topic {0}', chapter.number) }}</span
              ><span v-else>{{ chapter.title }}</span>
            </p>
            <h2>{{ kids && nextLesson ? titleOf(nextLesson) : chapter.title }}</h2>
            <p v-if="!kids" class="dim">{{ chapter.aim }}</p>
            <div class="dots" :aria-label="t('{0} of {1}', doneIn(chapter), chapter.lessons.length)">
              <i
                v-for="id in chapter.lessons"
                :key="id"
                :class="{ ok: studied(id), on: id === nextLesson }"
              />
            </div>
            <p v-if="missing(chapter).length && !doneIn(chapter)" class="ms">
              {{
                t(
                  'First: {0}',
                  missing(chapter)
                    .map((x) => x.title)
                    .join(' · '),
                )
              }}
            </p>
            <div class="acts">
              <button class="btn main big" @click="onward(chapter)">
                <Icon name="play" :size="26" />{{
                  !nextLesson ? t('Take the test') : doneIn(chapter) ? t('Go on') : t('Begin')
                }}</button
              ><button v-if="!kids" class="btn soft big" @click="open(chapter)">
                {{ t('See the topic') }}
              </button>
            </div>
          </section>
          <section v-if="due && !kids" class="panel">
            <p class="kick"><Icon name="pencil" :size="20" />{{ t('An exam?') }}</p>
            <h2>{{ due.title }}</h2>
            <div class="acts">
              <button class="btn main" @click="go({ exam: due.id })">{{ t('Let us see') }}</button><button
                class="btn soft"
                @click="putOff(due)"
              >
                {{ t('Another day') }}
              </button>
            </div>
          </section>
          <section class="panel ls">
            <h2>{{ kids ? t('Games') : t('Practise without an end') }}</h2>
            <button v-if="!kids" class="row" @click="go({ train: '' })">
              <Icon name="music" :size="22" /><span class="grow"
                ><b>{{ t('Reading and rhythm, every day') }}</b
                ><small>{{
                  t('Whole pages, rung by rung, and what they open on your instrument')
                }}</small></span
              ><Icon name="next" :size="20" /></button
            ><button v-if="chapter?.drill" class="row" @click="drill(chapter)">
              <Icon name="pencil" :size="22" /><span class="grow"
                ><b>{{ kids ? t('Questions') : t('Questions of this unit') }}</b
                ><small>{{ t('Never the same ones, and with the reason of each answer') }}</small></span
              ><Icon name="next" :size="20" /></button
            ><button class="row" @click="go({ games: true })">
              <Icon name="spark" :size="22" /><span class="grow"
                ><b>{{ t('Games with real works') }}</b
                ><small>{{ t('The rain of notes, and the score in the wind') }}</small></span
              ><Icon name="next" :size="20" /></button
            ><button class="row" @click="go({ game: 'beat' })">
              <Icon name="metronome" :size="22" /><span class="grow"
                ><b>{{ t('The machine of rhythms') }}</b
                ><small>{{ t('Patterns that are repeated, changed and joined, with a drum') }}</small></span
              ><Icon name="next" :size="20" /></button
            ><button v-if="!kids" class="row" @click="go({ exam: '' })">
              <Icon name="progress" :size="22" /><span class="grow"
                ><b>{{ t('Exams') }}</b
                ><small>{{ t('Each subject, by grades, with a certificate') }}</small></span
              ><Icon name="next" :size="20" />
            </button>
          </section>
          <section class="panel ls road">
            <h2>{{ kids ? t('The road') : t('The syllabus') }}</h2>
            <div v-if="courses.length > 1" class="seg" role="group" :aria-label="t('Courses')">
              <button
                v-for="c in courses"
                :key="c.g"
                :aria-pressed="c.g === course?.g"
                :aria-label="t('Course {0}', c.g)"
                @click="seen = c.g"
              >
                <b>{{ c.g }}</b><small class="num">{{ c.known }}/{{ c.units.length }}</small>
              </button>
            </div>
            <template v-if="course">
              <button v-if="!kids && chapter" class="btn soft mv" @click="moving = true">
                {{ t('You are in course {0}. Is it not yours? Change it', at) }}
              </button>
              <h3><Level :n="course.g" />{{ t('Course {0}', course.g) }} · {{ t(LEVELS[course.g]) }}</h3>
              <button
                v-for="u in course.units"
                :key="u.id"
                class="row"
                :class="{ on: u.id === chapter?.id }"
                @click="open(u)"
              >
                <span class="no num" :class="{ ok: over(u) }"
                  ><Icon v-if="over(u)" name="check" :size="20" /><template v-else>{{
                    u.number
                  }}</template></span
                ><span class="grow"
                  ><b>{{ u.title }}</b
                  ><small v-if="!kids">{{
                    u.id === chapter?.id
                      ? t('You are here')
                      : over(u)
                        ? settled(u)
                          ? t('Settled')
                          : t('You told me that you know it')
                        : before(u)
                          ? t('From before your course')
                          : missing(u).length
                            ? t(
                                'Built on: {0}',
                                missing(u)
                                  .map((x) => x.title)
                                  .join(' · '),
                              )
                            : doneIn(u)
                              ? t('{0} of {1} lessons', doneIn(u), u.lessons.length)
                              : t('You can begin it')
                  }}</small></span
                ><Icon name="next" :size="20" />
              </button>
              <button v-if="!kids" class="row" @click="go({ exam: `course.${course.g}` })">
                <span class="no" :class="{ ok: accredited(course.g) }"
                  ><Icon :name="accredited(course.g) ? 'check' : 'pencil'" :size="20" /></span
                ><span class="grow"
                  ><b>{{ courseTitle(course.g) }}</b
                  ><small>{{
                    accredited(course.g)
                      ? t('Accredited')
                      : t('With it the whole course is yours, also without its lessons')
                  }}</small></span
                ><Icon name="next" :size="20" />
              </button>
            </template>
          </section>
          <section v-if="more" class="panel off">
            <span class="fig" aria-hidden="true"><Maestro pose="show" /></span>
            <div>
              <h2>{{ t('Would you like to play an instrument?') }}</h2>
              <p class="dim">{{ t('My teachers prepare a class for you every day.') }}</p>
              <button class="btn main" @click="desk = { to: 'in' }">{{ t('Choose a teacher') }}</button>
            </div>
          </section>
        </template>
      </template>
    </div>
  </div>
</template>
<style scoped>
.th {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
}
h2 {
  font-size: 24px;
}
h3 {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 18px 0 2px;
  font-size: 18px;
  color: var(--dim);
}
.panel {
  margin: 0;
}
.kids .tea {
  --fig: 27vh;
}
.ask {
  display: grid;
  gap: 12px;
}
.op {
  justify-content: flex-start;
  height: auto;
  min-height: 58px;
  padding-block: 10px;
  white-space: normal;
  text-align: left;
}
.mv {
  width: 100%;
  height: auto;
  margin-top: 12px;
  padding-block: 10px;
  white-space: normal;
}
.pk {
  display: grid;
  gap: 10px;
}
.pk .btn {
  height: auto;
  padding-block: 12px;
  white-space: normal;
}
.pk ul {
  padding-left: 22px;
  line-height: 1.6;
}
.kick {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--gold);
  font-weight: 600;
  margin-bottom: 6px;
}
.now h2 {
  font-size: clamp(26px, 5vw, 34px);
  margin-bottom: 6px;
}
.now .big {
  flex: 1 1 auto;
}
.dots {
  display: flex;
  gap: 8px;
  margin: 16px 0;
}
.dots i {
  flex: 1;
  max-width: 64px;
  height: 8px;
  border-radius: 4px;
  background: var(--card2);
}
.dots .ok {
  background: var(--teal);
}
.dots .on {
  background: var(--amber);
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
}
.acts .btn {
  flex: 1 1 auto;
}
.ls .row {
  width: 100%;
  min-height: 58px;
  text-align: left;
}
.seg {
  margin: 10px 0 4px;
}
.seg button {
  min-height: 52px;
  padding-inline: 4px;
  line-height: 1.15;
}
.seg b {
  font-size: 20px;
}
.seg small {
  font-size: 14px;
}
.no {
  display: grid;
  flex: none;
  place-items: center;
  width: 42px;
  height: 36px;
  border-radius: 12px;
  background: var(--card2);
  font-weight: 700;
}
.no.ok {
  color: var(--leaf);
}
.ms {
  margin-bottom: 4px;
  color: var(--dim);
}
.ls b,
small {
  display: block;
}
.ls b {
  font-weight: 600;
}
small {
  color: var(--dim);
  font-size: 15px;
}
.ls svg {
  flex: none;
}
.road .on b {
  color: var(--gold);
}
.kids .road .on b {
  color: var(--ink);
  text-decoration: underline 3px var(--amber);
  text-underline-offset: 5px;
}
.off {
  display: flex;
  align-items: flex-end;
  gap: 16px;
  padding-bottom: 0;
}
.off > div {
  align-self: center;
  display: grid;
  gap: 10px;
  justify-items: start;
  padding-bottom: 18px;
}
.fig {
  flex: none;
  width: clamp(92px, 24vw, 150px);
}
@media (min-width: 900px) {
  .th {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }
  header,
  .tea,
  .ask,
  .er {
    grid-column: 1 / -1;
  }
  .road {
    grid-column: 2;
    grid-row: 2 / span 5;
  }
  header ~ .road {
    grid-row: 3 / span 5;
  }
}
</style>
