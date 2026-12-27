<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import { MINUTES } from '../core/lesson';
import { profile, toast } from '../core/state';
import { attend, desk, enrol, enrolled, leaveFor, known, STARTS } from '../core/teacher';
import { dress, saidBy, teachers, type Teacher as Mate } from '../core/teachers';
import Face from './Face.vue';
import Icon from './Icon.vue';
import { drawn } from './instruments';
import { summon, type Bearing } from './Maestro.vue';
import Teacher from './Teacher.vue';
/** The desk of the head of the academy, who enrols and takes off the list, as on the first day. Nothing changes until the end: whoever goes away
 *  in the middle is still where they were. */
type Page = 'instrument' | 'teacher' | 'minutes' | 'meet' | 'level' | 'which' | 'sure';
const free = computed(() => teachers.value.filter((x) => !enrolled.value.includes(x))),
  taught = computed(() => [...new Map(free.value.map((x) => [x.instrument.id, x])).values()]);
const who = ref<Mate | null>(enrolled.value.find((x) => x.id === desk.value?.who) ?? null),
  at = ref<Page>(desk.value?.to === 'in' ? 'instrument' : who.value ? 'sure' : 'which'),
  instrument = ref(''),
  time = ref(0);
const mates = computed(() => free.value.filter((x) => x.instrument.id === instrument.value));
const says = computed(
  () =>
    ({
      instrument: t('How good to see you here, {0}! What else would you like to play?', profile.value!.name),
      teacher: t('Here is who can teach you. Who will it be?'),
      minutes: t('How long will you have for this class?'),
      meet: t(
        'Done, {0}: your name is in the book. I leave you with {1}.',
        profile.value!.name,
        who.value?.name,
      ),
      level: who.value ? saidBy(who.value.id, 'level', profile.value!.name, who.value.name) : '',
      which: t('Which class do you want to leave?'),
      sure: t(
        'So you are leaving {0}. I will keep your course and your homework, in case you come back. Shall I take you off the list?',
        who.value?.name,
      ),
    })[at.value],
);
const BEARING: Partial<Record<Page, Bearing>> = {
  teacher: 'show',
  minutes: 'book',
  meet: 'arms',
  instrument: 'baton',
};
onMounted(() => {
  summon();
  free.value.forEach((x) => void dress(x.id));
});
function pick(x: Mate) {
  instrument.value = x.instrument.id;
  at.value = 'teacher';
}
/** Whoever was here before is not asked anything again */
async function take(x: Mate) {
  who.value = x;
  if (!known(x)?.minutes) return void (at.value = 'minutes');
  desk.value = null;
  await attend(x);
}
async function finish(level: number) {
  const x = who.value!;
  desk.value = null;
  await enrol(x, { minutes: time.value, began: level });
}
async function leave() {
  const x = who.value!;
  desk.value = null;
  await leaveFor(x);
  toast(t('You have left the class of {0}', x.name), 'Undo', () => void attend(x));
}
const BEFORE: Partial<Record<Page, Page>> = {
  teacher: 'instrument',
  minutes: 'teacher',
  meet: 'minutes',
  level: 'meet',
};
function back() {
  const to = BEFORE[at.value];
  if (to) at.value = to;
  else desk.value = null;
}
</script>
<template>
  <div class="desk" :class="{ low: ['level', 'teacher', 'instrument'].includes(at) }">
    <Teacher
      class="tea"
      :text="says"
      :head="at === 'level' ? undefined : (BEARING[at] ?? 'book')"
      :who="who ?? undefined"
      pose="hold"
      stage
    />
    <div :key="at" class="a">
      <template v-if="at === 'instrument'"
        ><button v-for="x in taught" :key="x.id" class="one press" @click="pick(x)">
          <img v-if="drawn(x.instrument.id, x.id)" :src="drawn(x.instrument.id, x.id)" alt="" /><b>{{
            x.instrument.title
          }}</b
          ><Icon name="next" /></button
      ></template>
      <template v-else-if="at === 'teacher' || at === 'which'"
        ><button
          v-for="x in at === 'which' ? enrolled : mates"
          :key="x.id"
          class="one press"
          @click="
            if (at === 'which') {
              who = x;
              at = 'sure';
            } else take(x);
          "
        >
          <Face :who="x.id" :size="92" /><span class="says"
            ><b>{{ x.name }}</b
            ><em>{{ x.instrument.title }}</em
            ><small>{{ x.says }}</small></span
          ><Icon name="next" /></button
      ></template>
      <div v-else-if="at === 'minutes'" class="ch">
        <button
          v-for="n in MINUTES"
          :key="n"
          class="btn soft"
          @click="
            time = n;
            at = 'meet';
          "
        >
          {{ n }} min
        </button>
      </div>
      <button v-else-if="at === 'meet'" class="btn main big" @click="at = 'level'">
        {{ t('Meet {0}', who?.name) }}
      </button>
      <template v-else-if="at === 'level'"
        ><button v-for="(what, i) in STARTS" :key="i" class="btn soft op" @click="finish(i + 1)">
          {{ t(what) }}
        </button></template
      >
      <template v-else
        ><button class="btn main big" @click="desk = null">{{ t('No, I stay') }}</button
        ><button class="btn soft" @click="leave">{{ t('Yes, take me off the list') }}</button></template
      >
    </div>
    <button class="lnk" @click="back">{{ t('Back') }}</button>
  </div>
</template>
<style scoped>
/* How tall whoever speaks is: with many answers there is less room */
.desk {
  --fig: 40vh;
  width: min(560px, 100%);
  margin: 0 auto;
}
.desk.low {
  --fig: 26vh;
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
.one {
  display: flex;
  align-items: center;
  gap: 18px;
  min-height: 112px;
  padding: 10px 20px;
  border-radius: 28px;
  background: var(--card);
  text-align: left;
}
.one img {
  height: 96px;
}
.one > b,
.says {
  flex: 1;
}
.says {
  display: grid;
  gap: 2px;
}
.one b {
  font: 700 24px/1.1 var(--display);
}
.one em {
  font-style: normal;
  font-weight: 600;
  color: var(--amber);
}
.one small {
  font-size: 16px;
  line-height: 1.35;
  color: var(--dim);
}
.one :deep(svg) {
  flex: none;
  color: var(--amber);
}
.ch {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(110px, 1fr));
  gap: 12px;
}
.op {
  justify-content: flex-start;
  white-space: normal;
  text-align: left;
  min-height: 58px;
}
.lnk {
  min-height: 44px;
  margin-top: 16px;
  color: var(--dim);
  text-decoration: underline;
  text-underline-offset: 4px;
}
@media (max-height: 520px) and (min-width: 640px) {
  .desk {
    --fig: 48vh;
    width: min(860px, 100%);
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0 28px;
    align-items: start;
  }
  .desk.low {
    --fig: 50vh;
  }
  .tea {
    grid-row: 1 / span 2;
  }
}
</style>
