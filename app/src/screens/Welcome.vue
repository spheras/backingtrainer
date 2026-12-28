<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { plays } from '../core/instruments';
import { MINUTES } from '../core/lesson';
import { hush } from '../core/speech';
import {
  COLORS,
  enter,
  profiles,
  saveProfile,
  saveTutor,
  seek,
  seeking,
  settings,
  toast,
} from '../core/state';
import { home, tab } from '../core/nav';
import { HEAD, NAME, STARTS, taught, waiting } from '../core/teacher';
import { dress, mine, phrase, teacher, teachers, type Teacher as Mate } from '../core/teachers';
import Face from '../ui/Face.vue';
import { Ear } from '../audio/ear';
import ProfileForm from '../ui/ProfileForm.vue';
import Icon from '../ui/Icon.vue';
import type { Pose } from '../ui/Face.vue';
import { summon, type Bearing } from '../ui/Maestro.vue';
import Teacher from '../ui/Teacher.vue';
import Backdrop from '../ui/Backdrop.vue';
import Demo from '../ui/Demo.vue';
import Placed from '../ui/Placed.vue';
import { beginAt, openBook, READS } from '../core/theory';
import type { Grade } from '../core/exam';
import { drawn as pic } from '../ui/instruments';
/** The first day. The head of the academy receives and enrols, one chooses an instrument and a teacher, and the teacher goes on from there.
 *  Whoever prefers a form has it one touch away. The teachers come from their libraries, which are being brought meanwhile. */
const f = reactive({ name: '', kids: false, minutes: 0, instrument: '', alone: false, reading: 0, level: 0 }),
  form = ref(false),
  field = ref<HTMLInputElement>();
type Page =
  | 'about'
  | 'name'
  | 'how'
  | 'minutes'
  | 'instrument'
  | 'teacher'
  | 'reading'
  | 'meet'
  | 'level'
  | 'place'
  | 'ear'
  | 'begin';
/** Children go straight to their songs, and whoever goes alone is not introduced to anybody */
const pages = computed<Page[]>(() => [
  'about',
  'name',
  'how',
  ...(f.kids ? [] : (['minutes'] as const)),
  'instrument',
  ...(f.kids
    ? []
    : ([
        ...(mates.value.length ? ['teacher'] : []),
        ...(f.alone ? ['level'] : ['reading', 'meet', 'level', 'place']),
        'ear',
      ] as Page[])),
  ...(f.kids || f.alone ? [] : (['begin'] as const)),
]);
const at = ref<Page>('about'),
  who = computed(() => f.name.trim() || t('Musician')),
  mates = computed(() => teachers.value.filter((x) => x.instrument.id === f.instrument)),
  /** There is nobody to choose: they are on their way, or they cannot be reached */
  nobody = computed(() => !taught.value.length),
  /** Until the teacher is introduced, and if there is none, it is the head who speaks */
  head = computed(() =>
    f.alone || pages.value.indexOf(at.value) <= pages.value.indexOf('meet')
      ? (BEARING[at.value] ?? 'arms')
      : undefined,
  );
const says = computed(
  () =>
    ({
      about: '',
      name: t(
        'Welcome to Tutti Academy! I am {0}, and this is your house. Let us enrol you: what is your name?',
        HEAD,
      ),
      how: t('Delighted, {0}. How would you like the academy?', who.value),
      minutes: t('How long do you usually have to play?'),
      instrument: !nobody.value
        ? t(
            'With me you learn to read music and its theory, a little each day, until you know all that it takes. And beside that, the important thing: what would you like to play?',
          )
        : seeking.value
          ? t('One moment: I am calling the teachers.')
          : t('I cannot reach the teachers. Is there a connection?'),
      teacher: t('Here is who can teach you. Who will it be?'),
      reading: t('And to give you your place in my class, {0}: how do you read music?', who.value),
      place: t(
        'You have your place now, {0}. This is your course, and what is learned in it. If it is not yours, change it: nobody is examined here.',
        who.value,
      ),
      meet: t(
        'It is done, {0}: you are one of us. I leave you with {1}, in very good hands.',
        who.value,
        NAME.value,
      ),
      level: f.alone
        ? t('Then the library is yours. How far have you got?')
        : phrase('level', who.value, NAME.value),
      ear: phrase('ear'),
      begin: phrase('begin', f.minutes),
    })[at.value],
);
const BEARING: Partial<Record<Page, Bearing>> = {
  how: 'book',
  minutes: 'book',
  instrument: 'baton',
  teacher: 'show',
  reading: 'book',
  level: 'book',
};
const POSE: Partial<Record<Page, Pose>> = { level: 'hold', place: 'mind', ear: 'cross', begin: 'mind' };
watch(teachers, (l) => l.forEach((x) => void dress(x.id)), { immediate: true });
/** An instrument, and until its teacher is chosen, the first of those who teach it. null: on one's own, with what there is */
function pick(x: (typeof taught.value)[number] | null) {
  f.instrument = x?.id ?? '';
  f.alone = !x;
  mine.value = x && { teacher: x.by };
  on();
}
function meet(x: Mate) {
  f.alone = false;
  mine.value = { teacher: x.id };
  on();
}
/** What there is here, in three lines */
const DOES = [
  ['speed', 'At the speed you need, going over what resists you'],
  ['ear', 'It listens to you and tells you which notes did not come out'],
  ['library', 'Hundreds of works, studies and exercises for your level, free'],
];
onMounted(() => {
  summon();
  if (nobody.value) void seek();
});
watch(at, () => void nextTick(() => at.value === 'name' && field.value?.focus()));
function on() {
  const next = pages.value[pages.value.indexOf(at.value) + 1];
  if (next) at.value = next;
  else void make();
}
const back = () => (at.value = pages.value[pages.value.indexOf(at.value) - 1]);
async function make() {
  const kids = f.kids,
    chosen = f.instrument ? teacher.value : null;
  try {
    const x = {
      id: 'p' + Date.now().toString(36),
      created: Date.now(),
      name: who.value,
      kids,
      level: kids ? 1 : f.level,
      color: COLORS[profiles.value.length % COLORS.length],
      ...(chosen && { teacher: chosen.id }),
      ...plays(chosen?.instrument),
      goal: 0,
    };
    hush();
    await saveProfile(x);
    await enter(x);
    if (!kids) await saveTutor({ minutes: f.minutes, off: f.alone });
    // Without its book, theory asks again on going in
    if (!kids && !f.alone && f.reading)
      await openBook().then(
        () => beginAt(f.reading as Grade),
        () => {},
      );
    void navigator.storage?.persist?.().catch(() => {});
    await nextTick();
    tab(home.value);
  } catch {
    toast(t('The browser does not allow data to be saved. Are you in a private window?'));
  }
}
function listen(yes: boolean) {
  settings.ear = yes;
  on();
}
</script>
<template>
  <main class="screen hello">
    <Backdrop />
    <div v-if="form" class="card">
      <header>
        <img :src="'./icons/stand.webp'" alt="" />
        <div>
          <h1>Tutti Academy</h1>
          <p>{{ t('You read the score. The band plays behind you.') }}</p>
        </div>
      </header>
      <ProfileForm first @done="nextTick(() => tab(home))" />
    </div>
    <div v-else-if="at === 'about'" class="in about">
      <Demo class="dm" />
      <div class="ab">
        <h1>{{ t('Welcome to Tutti Academy') }}</h1>
        <p>
          {{
            t('Practise your instrument with real music: you read the score, and the band plays with you.')
          }}
        </p>
        <ul>
          <li v-for="[icon, what] in DOES" :key="what"><Icon :name="icon" />{{ t(what) }}</li>
        </ul>
        <button class="btn main big" @click="on">{{ t('Start') }}</button>
      </div>
    </div>
    <div
      v-else
      class="in"
      :class="{ low: ['level', 'teacher', 'instrument', 'reading', 'place'].includes(at) }"
    >
      <Teacher class="tea" :text="says" :pose="POSE[at]" :head="head" stage />
      <form v-if="at === 'name'" class="a" @submit.prevent="on">
        <input
          ref="field"
          v-model="f.name"
          type="text"
          maxlength="20"
          autocomplete="off"
          :aria-label="t('Name')"
          :placeholder="t('Your name')"
        /><button class="btn main big">{{ t('Next') }}</button>
      </form>
      <div v-else-if="at === 'how'" class="a">
        <button
          v-for="k in [false, true]"
          :key="+k"
          class="btn soft op two"
          @click="
            f.kids = k;
            on();
          "
        >
          <b>{{ k ? t('For children') : t('Complete') }}</b><small>{{
            k ? t('Big buttons, stars and note names') : t('Every piece and every control')
          }}</small>
        </button>
      </div>
      <div v-else-if="at === 'minutes'" class="a ch">
        <button
          v-for="n in MINUTES"
          :key="n"
          class="btn soft"
          @click="
            f.minutes = n;
            on();
          "
        >
          {{ n }} min
        </button>
      </div>
      <div v-else-if="at === 'instrument'" class="a">
        <button v-for="x in taught" :key="x.id" class="card1 press" @click="pick(x)">
          <img v-if="pic(x.id, x.by)" :src="pic(x.id, x.by)" alt="" /><b>{{ x.title }}</b
          ><Icon name="next" />
        </button>
        <template v-if="nobody"
          ><span v-if="seeking" class="load" role="status" :aria-label="t('Looking…')"><i /><i /><i /></span
          ><button v-else class="btn main big" @click="seek(true)">{{ t('Try again') }}</button
          ><button class="btn soft op mid" @click="pick(null)">
            {{ t('Go on without a teacher for now') }}
          </button></template
        >
        <div v-if="waiting.length" class="soon">
          <p class="dim">{{ t('Still without a teacher:') }}</p>
          <figure v-for="x in waiting" :key="x.id">
            <img :src="pic(x.id)" alt="" />
            <figcaption>{{ t(x.name) }}</figcaption>
          </figure>
        </div>
      </div>
      <div v-else-if="at === 'teacher'" class="a">
        <button v-for="x in mates" :key="x.id" class="prof press" @click="meet(x)">
          <Face :who="x.id" :size="104" />
          <span class="says"
            ><b>{{ x.name }}</b
            ><em>{{ x.instrument.title }}</em
            ><small>{{ x.says }}</small></span
          ><img v-if="pic(x.instrument.id, x.id)" :src="pic(x.instrument.id, x.id)" alt="" /></button
        ><button
          class="btn soft op mid"
          @click="
            f.alone = true;
            on();
          "
        >
          {{ t('I prefer to go on my own') }}
        </button>
      </div>
      <div v-else-if="at === 'meet'" class="a">
        <button class="btn main big" @click="on">{{ t('Meet {0}', NAME) }}</button>
      </div>
      <div v-else-if="at === 'reading'" class="a">
        <button
          v-for="(what, n) in READS"
          :key="n"
          class="btn soft op"
          @click="
            f.reading = n + 1;
            on();
          "
        >
          {{ t(what) }}
        </button>
      </div>
      <div v-else-if="at === 'place'" class="a">
        <Placed v-model:theory="f.reading" v-model:level="f.level" />
        <button class="btn main big" @click="on">{{ t('This is my place') }}</button>
      </div>
      <div v-else-if="at === 'level'" class="a">
        <button
          v-for="(what, n) in STARTS"
          :key="n"
          class="btn soft op"
          @click="
            f.level = n + 1;
            on();
          "
        >
          {{ t(what) }}
        </button>
      </div>
      <div v-else-if="at === 'ear'" class="a">
        <button v-if="Ear.possible" class="btn main op" @click="listen(true)">
          <Icon name="ear" />{{ t('Yes, listen to me') }}</button
        ><button class="btn soft op" @click="listen(false)">{{ t('Not for now') }}</button>
        <p class="dim">
          {{ t('The first time, the browser will ask for the microphone. Nothing leaves this device.') }}
        </p>
      </div>
      <div v-else class="a">
        <button class="btn main big" @click="on">{{ t('Let us begin') }}</button>
        <p class="dim">
          {{ t('You can have a day off, enrol with other teachers or go on your own whenever you like.') }}
        </p>
      </div>
      <footer>
        <button class="lnk" @click="back">{{ t('Back') }}</button><button
          v-if="head && at !== 'meet'"
          class="lnk"
          @click="form = true"
        >
          {{ t('I prefer to fill in a form') }}
        </button>
      </footer>
    </div>
  </main>
</template>
<style scoped>
.hello {
  display: grid;
  place-items: center;
}
/* How tall whoever speaks is: with many answers there is less room for them */
.in {
  --high: 40vh;
  --low: 24vh;
  --fig: var(--high);
  position: relative;
  width: min(560px, 100%);
}
.in.low {
  --fig: var(--low);
}
.about {
  display: grid;
  gap: 38px;
}
.ab {
  display: grid;
  gap: 14px;
  animation: a 0.6s var(--ease);
}
.dm {
  animation: page 0.8s var(--ease) both;
}
@keyframes page {
  from {
    opacity: 0;
    transform: translateY(24px) rotate(-4deg);
  }
}
.ab h1 {
  font-size: 34px;
  line-height: 1.08;
}
.ab p {
  font-size: 19px;
  line-height: 1.4;
}
ul {
  list-style: none;
  display: grid;
  gap: 12px;
  padding: 0;
  margin: 4px 0 8px;
}
li {
  display: flex;
  align-items: center;
  gap: 14px;
  line-height: 1.3;
}
li :deep(svg) {
  flex: none;
  color: var(--gold);
}
@media (min-width: 860px) {
  .about {
    width: min(1040px, 100%);
    grid-template-columns: 1.1fr 1fr;
    align-items: center;
    gap: 60px;
  }
  .ab h1 {
    font-size: 46px;
  }
}
@media (max-height: 720px) and (max-width: 639px) {
  .in {
    --high: 29vh;
    --low: 17vh;
  }
  .about {
    gap: 30px;
  }
  .dm {
    width: 86%;
    justify-self: center;
  }
  .ab {
    gap: 9px;
  }
  .ab h1 {
    font-size: 27px;
  }
  .ab p {
    font-size: 17px;
  }
  .ab ul {
    gap: 8px;
    font-size: 16px;
  }
}
/* Lying down there is no height: who speaks goes to one side */
@media (max-height: 520px) and (min-width: 640px) {
  .in:not(.about) {
    width: min(860px, 100%);
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0 28px;
    grid-template-rows: auto 1fr;
    align-items: start;
    --high: 45vh;
    --low: 50vh;
  }
  .in:not(.about) .tea {
    grid-row: 1 / span 2;
  }
  .about {
    width: 100%;
    grid-template-columns: 1fr 1fr;
    align-items: center;
    gap: 30px;
  }
  .ab {
    gap: 10px;
  }
  .ab h1 {
    font-size: 28px;
  }
}
.card {
  position: relative;
}
.prof {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 18px;
  border-radius: 28px;
  background: var(--card);
  text-align: left;
}
/* By its class: the face is a span too, and would be squashed */
.prof .says {
  flex: 1;
  display: grid;
  gap: 3px;
}
.prof b {
  font: 700 26px/1.1 var(--display);
}
.prof em {
  font-style: normal;
  font-weight: 600;
  color: var(--gold);
}
.prof small {
  font-size: 16px;
  line-height: 1.35;
  color: var(--dim);
  margin-top: 4px;
}
.prof > img {
  height: 116px;
  margin: -4px 0;
}
@media (max-width: 479px) {
  .prof > img {
    display: none;
  }
}
.card1 {
  display: flex;
  align-items: center;
  gap: 20px;
  min-height: 116px;
  padding: 10px 22px;
  border-radius: 28px;
  background: var(--card);
  text-align: left;
}
.card1 img {
  height: 104px;
}
.card1 b {
  flex: 1;
  text-align: left;
  font: 700 24px/1.1 var(--display);
}
.card1 :deep(svg) {
  flex: none;
  color: var(--gold);
}
.load {
  display: flex;
  justify-content: center;
  gap: 10px;
  padding: 22px;
}
.load i {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--amber);
  animation: load 1.1s ease-in-out infinite alternate;
}
.load i:nth-child(2) {
  animation-delay: 0.25s;
}
.load i:nth-child(3) {
  animation-delay: 0.5s;
}
@keyframes load {
  from {
    opacity: 0.25;
    transform: scale(0.7);
  }
}
/* They are not buttons, and it has to be seen */
.soon {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 10px;
  text-align: center;
}
.soon p {
  grid-column: 1 / -1;
  text-align: left;
}
.soon figure {
  margin: 0;
  font-size: 15px;
  color: var(--dim);
}
.soon img {
  height: 74px;
  opacity: 0.45;
}
.op.two {
  display: grid;
  gap: 2px;
  padding-block: 14px;
}
.op.two b {
  font: 700 20px/1.15 var(--display);
}
.op.two small {
  font-size: 16px;
  font-weight: 400;
  color: var(--dim);
}
.tea {
  margin-bottom: 26px;
}
.a {
  display: grid;
  gap: 12px;
  animation: a 0.45s var(--ease);
}
@keyframes a {
  from {
    opacity: 0;
    transform: translateY(14px);
  }
}
.a input {
  min-height: 62px;
  font-size: 22px;
  border-radius: 24px;
  padding: 0 22px;
}
.ch {
  grid-template-columns: repeat(auto-fit, minmax(136px, 1fr));
}
.op {
  justify-content: flex-start;
  white-space: normal;
  text-align: left;
  min-height: 58px;
}
.op.mid {
  justify-content: center;
}
footer {
  display: flex;
  justify-content: space-between;
  margin-top: 22px;
}
.lnk {
  min-height: 44px;
  color: var(--dim);
  text-decoration: underline;
  text-underline-offset: 4px;
}
.card {
  background: var(--bg2);
  border-radius: 32px;
  padding: 26px;
  width: min(560px, 100%);
}
header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 22px;
}
header img {
  width: 84px;
  height: 84px;
}
</style>
