<script setup lang="ts">
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { PLAYS } from '../core/instruments';
import { MINUTES } from '../core/lesson';
import { hush } from '../core/speech';
import { COLORS, enter, profiles, saveProfile, saveTutor, settings, toast } from '../core/state';
import { home, tab } from '../core/nav';
import { HEAD, NAME, SUBJECTS, TEACHERS } from '../core/teacher';
import Face from '../ui/Face.vue';
import { Ear } from '../audio/ear';
import ProfileForm from '../ui/ProfileForm.vue';
import Icon from '../ui/Icon.vue';
import type { Pose } from '../ui/Face.vue';
import { summon, type Bearing } from '../ui/Maestro.vue';
import Teacher from '../ui/Teacher.vue';
import Backdrop from '../ui/Backdrop.vue';
import Demo from '../ui/Demo.vue';
/** The first day. The head of the academy receives and enrols, one chooses an instrument and a teacher, and the teacher goes on from there.
 *  Whoever prefers a form has it one touch away. */
const f = reactive({ name: '', kids: false, minutes: 0, instrument: '', alone: false, level: 0 }),
  form = ref(false),
  field = ref<HTMLInputElement>();
type Page =
  'about' | 'name' | 'how' | 'minutes' | 'instrument' | 'teacher' | 'meet' | 'level' | 'ear' | 'begin';
/** Children go straight to their songs, and whoever goes alone is not introduced to anybody */
const pages = computed<Page[]>(() => [
  'about',
  'name',
  'how',
  ...(f.kids ? [] : (['minutes'] as const)),
  'instrument',
  ...(f.kids ? [] : (['teacher', ...(f.alone ? [] : ['meet']), 'level', 'ear'] as Page[])),
  ...(f.kids || f.alone ? [] : (['begin'] as const)),
]);
const at = ref<Page>('about'),
  who = computed(() => f.name.trim() || t('Musician')),
  mates = computed(() => TEACHERS.filter((x) => x.instrument === f.instrument)),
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
      instrument: t('And the important question: what would you like to play?'),
      teacher: t('Here is who can teach you. Who will it be?'),
      meet: t(
        'It is done, {0}: you are one of us. I leave you with {1}, in very good hands.',
        who.value,
        NAME,
      ),
      level: f.alone
        ? t('Then the library is yours. How far have you got with the flute?')
        : t(
            'Hello, {0}! I am {1}. How far have you got with the flute? Do not be modest, nor brave: I will adjust it as we go.',
            who.value,
            NAME,
          ),
      ear: t('May I listen to you? That way I can tell you which notes did not come out.'),
      begin: t(
        'Each day I will have a class of {0} minutes ready: I listen to you, tell you what to repeat and set you homework. And the library is yours. Shall we begin?',
        f.minutes,
      ),
    })[at.value],
);
const BEARING: Partial<Record<Page, Bearing>> = {
  how: 'book',
  minutes: 'book',
  instrument: 'baton',
  teacher: 'show',
  level: 'book',
};
const POSE: Partial<Record<Page, Pose>> = { level: 'flute', ear: 'cross', begin: 'mind' };
const pics = import.meta.glob<string>('../assets/instruments/*.webp', { eager: true, import: 'default' }),
  pic = (id: string) => pics[`../assets/instruments/${id}.webp`];
/** What there is here, in three lines */
const DOES = [
  ['speed', 'At the speed you need, going over what resists you'],
  ['ear', 'It listens to you and tells you which notes did not come out'],
  ['library', 'Hundreds of works, studies and exercises for your level, free'],
];
const LEVELS: [n: number, what: string][] = [
  [1, 'I am beginning: five or six notes'],
  [2, 'Easy tunes, within an octave'],
  [3, 'Whole pieces, with up to three sharps or flats'],
  [4, 'Studies and sonatas, up to the high notes'],
  [5, 'Concert repertoire'],
];
onMounted(summon);
watch(at, () => void nextTick(() => at.value === 'name' && field.value?.focus()));
function on() {
  const next = pages.value[pages.value.indexOf(at.value) + 1];
  if (next) at.value = next;
  else void make();
}
const back = () => (at.value = pages.value[pages.value.indexOf(at.value) - 1]);
async function make() {
  const kids = f.kids;
  try {
    const x = {
      id: 'p' + Date.now().toString(36),
      created: Date.now(),
      name: who.value,
      kids,
      level: kids ? 1 : f.level,
      color: COLORS[profiles.value.length % COLORS.length],
      ...PLAYS,
      goal: 0,
    };
    hush();
    await saveProfile(x);
    await enter(x);
    if (!kids) await saveTutor({ minutes: f.minutes, off: f.alone });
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
    <div v-else class="in" :class="{ low: ['level', 'teacher', 'instrument'].includes(at) }">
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
        <button
          v-for="x in SUBJECTS.filter((s) => s.taught)"
          :key="x.id"
          class="card1 press"
          @click="
            f.instrument = x.id;
            on();
          "
        >
          <img :src="pic(x.id)" alt="" /><b>{{ t(x.name) }}</b
          ><Icon name="next" />
        </button>
        <div class="soon">
          <p class="dim">{{ t('Still without a teacher:') }}</p>
          <figure v-for="x in SUBJECTS.filter((s) => !s.taught)" :key="x.id">
            <img :src="pic(x.id)" alt="" />
            <figcaption>{{ t(x.name) }}</figcaption>
          </figure>
        </div>
      </div>
      <div v-else-if="at === 'teacher'" class="a">
        <button
          v-for="x in mates"
          :key="x.id"
          class="prof press"
          @click="
            f.alone = false;
            on();
          "
        >
          <Face :size="104" />
          <span
            ><b>{{ x.name }}</b
            ><em>{{ t(SUBJECTS.find((s) => s.id === x.instrument)!.name) }}</em
            ><small>{{ t(x.says) }}</small></span
          ><img :src="pic(x.instrument)" alt="" /></button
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
      <div v-else-if="at === 'level'" class="a">
        <button
          v-for="[n, what] in LEVELS"
          :key="n"
          class="btn soft op"
          @click="
            f.level = n;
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
        <p class="dim">{{ t('You can dismiss her, give her the day off or hire her whenever you like.') }}</p>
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
/* How tall she is: with many answers there is less room for her */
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
  color: var(--amber);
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
/* Lying down there is no height: she goes to one side */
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
.prof span {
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
  color: var(--amber);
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
  color: var(--amber);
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
