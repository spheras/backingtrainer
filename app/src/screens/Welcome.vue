<script setup lang="ts">
import { computed, nextTick, reactive, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { INSTRUMENTS } from '../core/instruments';
import { MINUTES } from '../core/lesson';
import { hush } from '../core/speech';
import { COLORS, enter, profiles, saveProfile, saveTutor, settings, toast } from '../core/state';
import { home, tab } from '../core/nav';
import { NAME } from '../core/teacher';
import { Ear } from '../audio/ear';
import ProfileForm from '../ui/ProfileForm.vue';
import Icon from '../ui/Icon.vue';
import type { Pose } from '../ui/Face.vue';
import Teacher from '../ui/Teacher.vue';
import Backdrop from '../ui/Backdrop.vue';
import Demo from '../ui/Demo.vue';
/** The first day: she introduces herself, asks four things and shows the place. Whoever prefers a form has it one touch away. */
const f = reactive({ name: '', instrument: 'Flute', level: 0, minutes: 0 }),
  /** -1: what the app is, before anybody talks */ at = ref(-1),
  form = ref(false),
  field = ref<HTMLInputElement>();
const who = computed(() => f.name.trim() || t('Musician'));
const says = computed(
  () =>
    [
      t(
        'Hello! I am {0}, and if you like I will be your teacher: I prepare your classes, listen to you and tell you how to go on. What is your name?',
        NAME,
      ),
      t('Delighted, {0}. What do you play?', who.value),
      t('And how far have you got? Do not be modest, nor brave: I will adjust it as we go.'),
      t('How long do you usually have to play?'),
      t('One last thing: may I listen to you? That way I can tell you which notes did not come out.'),
      t(
        'I would prepare your classes, listen to you and set you homework. The library is yours in any case, to explore as you please. Well, {0}: am I hired?',
        who.value,
      ),
    ][Math.max(0, at.value)],
);
const POSE: Pose[] = ['flute', 'clap', 'mind', 'cross', 'flute', 'mind'];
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
watch(at, () => void nextTick(() => at.value === 0 && field.value?.focus()));
const on = () => at.value++;
async function make(kids = false, alone = false) {
  try {
    const x = {
      id: 'p' + Date.now().toString(36),
      created: Date.now(),
      name: who.value,
      kids,
      level: kids ? 1 : f.level,
      color: COLORS[profiles.value.length % COLORS.length],
      instrument: f.instrument,
      transpose: INSTRUMENTS.find((i) => i.name === f.instrument)!.transpose,
      goal: 0,
    };
    hush();
    await saveProfile(x);
    await enter(x);
    if (!kids) await saveTutor({ minutes: f.minutes, off: alone });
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
          <h1>BackingTrainer</h1>
          <p>{{ t('You read the score. The band plays behind you.') }}</p>
        </div>
      </header>
      <ProfileForm first @done="nextTick(() => tab(home))" />
    </div>
    <div v-else-if="at < 0" class="in about">
      <Demo class="dm" />
      <div class="ab">
        <h1>{{ t('Welcome to BackingTrainer') }}</h1>
        <p>
          {{ t('Practise the flute with real music: you read the score, and the band plays with you.') }}
        </p>
        <ul>
          <li v-for="[icon, what] in DOES" :key="what"><Icon :name="icon" />{{ t(what) }}</li>
        </ul>
        <button class="btn main big" @click="at = 0">{{ t('Start') }}</button>
      </div>
    </div>
    <div v-else class="in" :style="{ '--fig': at === 2 ? 'var(--low)' : 'var(--high)' }">
      <Teacher class="tea" :text="says" :pose="POSE[at]" stage />
      <form v-if="at === 0" class="a" @submit.prevent="on">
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
      <div v-else-if="at === 1" class="a ch">
        <button
          v-for="i in INSTRUMENTS"
          :key="i.name"
          class="btn"
          :class="i.name === 'Flute' ? 'main' : 'soft'"
          @click="
            f.instrument = i.name;
            on();
          "
        >
          {{ t(i.name) }}
        </button>
      </div>
      <div v-else-if="at === 2" class="a">
        <button
          v-for="[n, what] in LEVELS"
          :key="n"
          class="btn soft op"
          @click="
            f.level = n;
            on();
          "
        >
          {{ t(what) }}</button><button class="btn soft op" @click="make(true)">
          {{ t('I am a child and I want songs') }}
        </button>
      </div>
      <div v-else-if="at === 3" class="a ch">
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
      <div v-else-if="at === 4" class="a">
        <button v-if="Ear.possible" class="btn main op" @click="listen(true)">
          <Icon name="ear" />{{ t('Yes, listen to me') }}</button
        ><button class="btn soft op" @click="listen(false)">{{ t('Not for now') }}</button>
        <p class="dim">
          {{ t('The first time, the browser will ask for the microphone. Nothing leaves this device.') }}
        </p>
      </div>
      <div v-else class="a">
        <button class="btn main big" @click="make()">{{ t('Hired!') }}</button><button
          class="btn soft op mid"
          @click="make(false, true)"
        >
          {{ t('I prefer to go on my own') }}
        </button>
        <p class="dim">{{ t('You can dismiss her, give her the day off or hire her whenever you like.') }}</p>
      </div>
      <footer>
        <button class="lnk" @click="at--">{{ t('Back') }}</button><button
          v-if="at < 5"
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
  position: relative;
  width: min(560px, 100%);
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
    --high: 50vh;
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
