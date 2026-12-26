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
import type { Mood, Pose } from '../ui/Face.vue';
import Teacher from '../ui/Teacher.vue';
/** The first day: she introduces herself, asks four things and shows the place. Whoever prefers a form has it one touch away. */
const f = reactive({ name: '', instrument: 'Flute', level: 0, minutes: 0 }),
  at = ref(0),
  form = ref(false),
  field = ref<HTMLInputElement>();
const who = computed(() => f.name.trim() || t('Musician'));
const says = computed(
  () =>
    [
      t('Hello! I am {0}, and I would like to be your teacher. What is your name?', NAME),
      t('Delighted, {0}. What do you play?', who.value),
      t('And how far have you got? Do not be modest, nor brave: I will adjust it as we go.'),
      t('How long do you usually have to play?'),
      t('One last thing: may I listen to you? That way I can tell you which notes did not come out.'),
      t(
        'I would prepare your classes, listen to you and set you homework. The library is yours in any case, to explore as you please. Well, {0}: am I hired?',
        who.value,
      ),
    ][at.value],
);
const POSE: (Pose | undefined)[] = ['flute', , , 'cross', , 'mind'],
  MOOD: (Mood | undefined)[] = [, 'happy', 'think', , 'listen'];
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
    <div v-else class="in">
      <Teacher class="tea" :text="says" :size="168" :mood="MOOD[at]" :pose="POSE[at]" />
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
          class="btn soft"
          :class="{ main: i.name === 'Flute' }"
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
        <button v-if="at" class="lnk" @click="at--">{{ t('Back') }}</button><button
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
.in {
  width: min(660px, 100%);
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
@media (max-width: 520px) {
  .tea {
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }
  .tea :deep(.say) {
    border-radius: 24px;
    width: 100%;
  }
  .tea :deep(.say)::before {
    left: calc(50% - 9px);
    bottom: auto;
    top: -11px;
    border: 9px solid #0000;
    border-bottom: 12px solid var(--ink);
    border-top: 0;
  }
}
</style>
