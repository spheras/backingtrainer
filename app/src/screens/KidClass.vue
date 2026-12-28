<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { NOTES } from '../audio/pitch';
import { engine } from '../audio/engine';
import { lang, t, tone } from '../core/i18n';
import type { Thing } from '../core/child';
import { pic } from '../core/friends';
import { go, tab } from '../core/nav';
import { lessons } from '../core/notes';
import { another, begin, did, overs, place, plan, reward, thing } from '../core/nursery';
import { patchState, profile, sessions, stateOf, tutorPrefs } from '../core/state';
import { card, HEAD, NAME } from '../core/teacher';
import { instrument, phrase } from '../core/teachers';
import Icon from '../ui/Icon.vue';
import KidCover from '../ui/KidCover.vue';
import KidQuiz from '../ui/KidQuiz.vue';
import Teacher from '../ui/Teacher.vue';
/** The class of a child: the teacher, large, and one thing to do. When it is done, the next one; and at the end, a sticker. */
const quiz = ref(false);
const lesson = (id: string) => lessons.value.find((l) => l.id === id);
const names = (l: number[]) =>
  new Intl.ListFormat(lang.value).format(
    l.map((n) => tone(NOTES[(n + (instrument.value.transpose ?? 0)) % 12])),
  );
const song = (x: Thing) => ('piece' in x ? card(x.piece) : null),
  title = (x: Thing) => song(x)?.title ?? '';
const says = computed(() => {
  const x = thing.value;
  if (!x) return phrase(plan.value.things.length ? 'kidOver' : 'empty');
  const own =
    x.is === 'lesson'
      ? lesson(x.id)?.notes
        ? phrase('kidNotes', names(lesson(x.id)!.notes!))
        : phrase('kidLesson', lesson(x.id)?.title ?? '')
      : x.is === 'song'
        ? phrase('kidSong', title(x))
        : x.is === 'friend'
          ? phrase('kidFriend', title(x))
          : phrase(x.is === 'quiz' ? 'kidQuiz' : 'kidGame');
  const first = !sessions.value.length && !tutorPrefs.value.lessons?.length && !place.value;
  return first ? `${phrase('kidHello', profile.value?.name ?? '', NAME.value)} ${own}` : own;
});
const label = computed(() => {
  const x = thing.value;
  return !x
    ? ''
    : x.is === 'lesson'
      ? t('Show me!')
      : x.is === 'quiz' || x.is === 'game'
        ? t('Play the game')
        : t('Play the song');
});
const PICTURE = { lesson: 'books', quiz: 'owl', game: 'cloud_with_rain', song: '', friend: '' };
async function start() {
  const x = thing.value;
  if (!x) return;
  void engine().unlock();
  await begin();
  if (x.is === 'quiz') quiz.value = true;
  else if (x.is === 'lesson') void go({ learn: x.id });
  else if (x.is === 'game') void go({ hero: x.piece });
  else {
    void patchState(x.piece, { rate: stateOf(x.piece).stars ? 1 : 0.7 });
    void go({ piece: x.piece, stand: true, lesson: true, loop: null, suite: false, flowing: false });
  }
}
async function pass() {
  await begin();
  await did();
}
async function known() {
  quiz.value = false;
  await did();
}
const sticker = computed(() => plan.value.sticker);
onMounted(() =>
  watch(
    () => !thing.value && plan.value === tutorPrefs.value.child,
    (over) => over && void reward(),
    { immediate: true },
  ),
);
</script>
<template>
  <div class="screen">
    <KidQuiz v-if="quiz" class="mid" @done="known" @close="quiz = false" />
    <div v-else class="mid kc">
      <ol
        v-if="plan.things.length"
        class="way"
        :aria-label="t('{0} of {1}', overs.filter(Boolean).length, overs.length)"
      >
        <li v-for="(_, i) in plan.things" :key="i" :class="{ ok: overs[i], now: i === place }">
          <span>{{ overs[i] ? '★' : i + 1 }}</span>
        </li>
      </ol>
      <Teacher class="tea" :text="says" :pose="thing ? 'hold' : 'clap'" stage />
      <button v-if="thing" :key="place" class="do press" @click="start">
        <span class="art"
          ><KidCover v-if="song(thing) && thing.is !== 'game'" :card="song(thing)!" wide /><img
            v-else
            :src="pic(PICTURE[thing.is])"
            alt="" /></span
        ><span class="btn main big"><Icon name="play" :size="28" />{{ label }}</span>
      </button>
      <template v-else-if="plan.things.length">
        <img
          v-if="sticker"
          class="stk"
          :src="pic(sticker)"
          :alt="t('Your sticker')"
          width="170"
          height="170"
        />
        <button class="btn main big" @click="another()">{{ t('Another class!') }}</button>
      </template>
      <div class="else">
        <button v-if="thing" class="btn soft" @click="pass">{{ t('Something else') }}</button><button
          v-else
          class="btn soft"
          @click="tab('progress')"
        >
          {{ t('My stickers') }}</button
        ><button class="btn soft" @click="go({ theory: '' })">{{ t('With {0}', HEAD) }}</button
        ><button class="btn soft" @click="go({ games: true })">{{ t('Games') }}</button>
      </div>
    </div>
  </div>
</template>
<style scoped>
.kc {
  --fig: 27vh;
  display: grid;
  justify-items: center;
  align-content: start;
  gap: 12px;
  text-align: center;
}
.way {
  display: flex;
  align-items: center;
  margin: 0;
  padding: 0;
  list-style: none;
}
.way li {
  display: flex;
  align-items: center;
}
.way li + li::before {
  content: '';
  width: 26px;
  height: 6px;
  background: #fff;
  opacity: 0.8;
}
.way span {
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
  border-radius: 23px;
  background: #fff;
  color: #17324d8c;
  font: 800 22px/1 var(--display);
}
.way .now span {
  box-shadow: 0 0 0 5px #ffb000;
  color: #17324d;
}
.way .ok span {
  background: #ffc02e;
  color: #fff;
  font-size: 27px;
}
.tea {
  width: 100%;
}
.do {
  display: grid;
  justify-items: center;
  width: min(420px, 100%);
  animation: up 0.45s var(--ease);
}
.art {
  display: grid;
  place-items: center;
  width: 100%;
  height: clamp(110px, 21vh, 190px);
  border: 6px solid #fff;
  border-radius: 34px;
  overflow: hidden;
  background: linear-gradient(#bfe9ff, #e9faff);
  box-shadow: 0 7px 0 #17324d24;
}
.art > :deep(svg),
.art > :deep(div) {
  width: 100%;
  height: 100%;
}
.art img {
  height: 78%;
  width: auto;
}
.do .btn {
  margin-top: -30px;
  z-index: 1;
}
.stk {
  animation: win 0.9s cubic-bezier(0.2, 1.7, 0.4, 1) both;
  filter: drop-shadow(0 0 0 #fff) drop-shadow(0 6px 0 #17324d24);
}
.else {
  margin-top: 2px;
}
@keyframes up {
  from {
    opacity: 0;
    transform: translateY(18px);
  }
}
@keyframes win {
  from {
    opacity: 0;
    transform: scale(0.2) rotate(-40deg);
  }
}
@media (prefers-reduced-motion: reduce) {
  .do,
  .stk {
    animation: none;
  }
}
/* Lying down: she on one side, and what there is to do on the other */
@media (max-height: 560px) and (min-width: 600px) {
  .kc {
    --fig: 52vh;
    grid-template-columns: 1fr 1fr;
    align-items: center;
    column-gap: 26px;
  }
  .way {
    grid-column: 1 / -1;
  }
  .tea {
    grid-row: 2 / span 2;
  }
  .art {
    height: 34vh;
  }
}
</style>
