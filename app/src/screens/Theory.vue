<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { GRADES, type Grade } from '../core/exam';
import { putOff } from '../core/honours';
import { t } from '../core/i18n';
import { back, go, route } from '../core/nav';
import { LEVELS } from '../core/practice';
import { kids, profile } from '../core/state';
import { desk, HEAD, hired } from '../core/teacher';
import { teachers } from '../core/teachers';
import {
  beginAt,
  begun,
  chapter,
  chapters,
  doneIn,
  due,
  nextLesson,
  openBook,
  over,
  skipOver,
  studied,
  titleOf,
  type Chapter,
} from '../core/theory';
import Desk from '../ui/Desk.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import Maestro from '../ui/Maestro.vue';
import Sheet from '../ui/Sheet.vue';
import Teacher from '../ui/Teacher.vue';
import TheoryLesson from '../ui/TheoryLesson.vue';
/** The class of the head of the academy: reading and theory (docs/design/theory.md). It is there for everybody. For whoever has no teacher, it is
 *  the page of the class; for the others, a page that opens from theirs. */
const failed = ref(false);
const bring = () =>
  void openBook().then(
    () => (failed.value = false),
    () => (failed.value = true),
  );
onMounted(bring);
const STARTS = [
  'I cannot read music yet',
  'I know the notes, but I read them slowly',
  'I read easy pieces',
  'I read well, and I want to understand what I play',
  'I know quite a lot: let us see the most difficult',
];
const asking = computed(() => !begun.value && chapters.value.length > 0),
  whole = computed(() => !!chapters.value.length && chapters.value.every(over)),
  fresh = computed(() => !chapters.value.some(doneIn));
const says = computed(() => {
  const n = profile.value?.name ?? '';
  if (asking.value)
    return t(
      'Welcome to my class, {0}. Here nothing is played: one learns to read music and to understand it. Where shall we begin?',
      n,
    );
  if (!chapter.value)
    return t('You have been through my whole course, {0}. Bravo! Practise so as not to forget it.', n);
  if (fresh.value) return t('Let us begin, {0}: five minutes, and something to do in each page.', n);
  if (due.value && !kids.value) return t('That grade is over, {0}. Do you dare with its exams?', n);
  return doneIn(chapter.value)
    ? t('Here you are again, {0}! We go on where we were.', n)
    : t('Here you are again, {0}! Today, something new.', n);
});
const about = ref<Chapter | null>(null);
/** The road, by grades. A child sees where they are, and not everything that is left. */
const road = computed(() =>
  GRADES.flatMap((g) => {
    const units = chapters.value.filter((u) => u.grade === g);
    return units.length && (!kids.value || g <= (chapter.value?.grade ?? 5)) ? [{ g, units }] : [];
  }),
);
const more = computed(() => !hired.value && !kids.value && teachers.value.length > 0);
const learn = (id: string) => void go({ theory: id });
const drill = (u: Chapter) => void go({ exam: `${u.drill!.subject}.${u.drill!.grade}` });
async function start(g: Grade) {
  await beginAt(g);
}
</script>
<template>
  <TheoryLesson v-if="route.theory" :id="route.theory" :key="route.theory" />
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
          <button v-for="(x, i) in STARTS" :key="i" class="btn soft op" @click="start((i + 1) as Grade)">
            {{ t(x) }}
          </button>
        </div>
        <template v-else>
          <section v-if="chapter && nextLesson" class="panel now">
            <p class="kick"><Level v-if="!kids" :n="chapter.grade" />{{ chapter.title }}</p>
            <h2>{{ titleOf(nextLesson) }}</h2>
            <p v-if="!kids" class="dim">{{ chapter.aim }}</p>
            <div class="dots" :aria-label="t('{0} of {1}', doneIn(chapter), chapter.lessons.length)">
              <i
                v-for="id in chapter.lessons"
                :key="id"
                :class="{ ok: studied(id), on: id === nextLesson }"
              />
            </div>
            <button class="btn main big" @click="learn(nextLesson)">
              <Icon name="play" :size="26" />{{ doneIn(chapter) ? t('Go on') : t('Begin') }}
            </button>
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
            <button v-if="chapter?.drill" class="row" @click="drill(chapter)">
              <Icon name="pencil" :size="22" /><span class="grow"
                ><b>{{ kids ? t('Questions') : t('Questions of this unit') }}</b
                ><small>{{ t('Never the same ones, and with the reason of each answer') }}</small></span
              ><Icon name="next" :size="20" /></button
            ><button class="row" @click="go({ game: 'beat' })">
              <Icon name="metronome" :size="22" /><span class="grow"
                ><b>{{ t('The machine of rhythms') }}</b
                ><small>{{ t('Read them and tap them, with three lives') }}</small></span
              ><Icon name="next" :size="20" /></button
            ><button v-if="!kids" class="row" @click="go({ exam: '' })">
              <Icon name="progress" :size="22" /><span class="grow"
                ><b>{{ t('Exams') }}</b
                ><small>{{ t('Each subject, by grades, with a certificate') }}</small></span
              ><Icon name="next" :size="20" />
            </button>
          </section>
          <section class="panel ls road">
            <h2>{{ t('The road') }}</h2>
            <template v-for="{ g, units } in road" :key="g">
              <h3><Level :n="g" />{{ t(LEVELS[g]) }}</h3>
              <button
                v-for="u in units"
                :key="u.id"
                class="row"
                :class="{ on: u.id === chapter?.id }"
                @click="about = u"
              >
                <Icon :name="over(u) ? 'check' : 'music'" :size="22" :class="{ ok: over(u) }" /><span
                  class="grow"
                  ><b>{{ u.title }}</b
                  ><small v-if="!kids">{{ u.aim }}</small></span
                ><span class="num">{{ doneIn(u) }}/{{ u.lessons.length }}</span>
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
    <Sheet v-if="about" :title="about.title" @close="about = null">
      <p>{{ about.aim }}</p>
      <div class="ls">
        <button v-for="id in about.lessons" :key="id" class="row" @click="learn(id)">
          <Icon :name="studied(id) ? 'check' : 'music'" :size="22" :class="{ ok: studied(id) }" /><span
            class="grow"
            ><b>{{ titleOf(id) }}</b></span
          ><Icon name="next" :size="20" />
        </button>
      </div>
      <div class="acts">
        <button v-if="about.drill" class="btn soft" @click="drill(about)">{{ t('Practise') }}</button><button
          v-if="!kids && about.id !== chapter?.id"
          class="btn soft"
          @click="
            beginAt(about);
            about = null;
          "
        >
          {{ t('Go on from here') }}</button
        ><button
          v-if="!kids && !over(about)"
          class="btn soft"
          @click="
            skipOver(about);
            about = null;
          "
        >
          {{ t('I already know this') }}
        </button>
      </div>
      <p v-if="!whole && !kids" class="dim by">{{ t('With {0}', HEAD) }}</p>
    </Sheet>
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
.kick {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--amber);
  font-weight: 600;
  margin-bottom: 6px;
}
.now h2 {
  font-size: clamp(26px, 5vw, 34px);
  margin-bottom: 6px;
}
.now .big {
  width: 100%;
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
.ls svg.ok {
  color: var(--teal);
}
.road .on b {
  color: var(--amber);
}
.kids .road .on b {
  color: var(--ink);
  text-decoration: underline 3px var(--amber);
  text-underline-offset: 5px;
}
.num {
  color: var(--dim);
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
.by {
  margin-top: 14px;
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
