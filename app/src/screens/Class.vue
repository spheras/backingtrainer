<script lang="ts">
import { ref as keep } from 'vue';
/** The step that was being looked at, on coming back from it */
const last = keep<string | null>(null);
</script>
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { plural, t } from '../core/i18n';
import { LEVELS } from '../core/practice';
import { mmss } from '../core/time';
import { MINUTES, type Step, type Task } from '../core/lesson';
import type { PieceCard } from '../core/types';
import { accept, patchState, profile, saveTutor, settings, tutorPrefs, aloud } from '../core/state';
import {
  aside,
  cardOf,
  datedDay,
  level,
  memory,
  offers,
  placed,
  proposal,
  readmit,
  refuse,
} from '../core/coach';
import { go, tab } from '../core/nav';
import { engine } from '../audio/engine';
import {
  assign,
  call,
  card,
  course,
  desk,
  done,
  following,
  goTo,
  greeting,
  hall,
  harder,
  HEAD,
  knows,
  leaveClass,
  left,
  lesson,
  minutes,
  NAME,
  next,
  over,
  pace,
  pass,
  pitch,
  progressOf,
  rest,
  resting,
  setMinutes,
  settle,
  skip,
  stranger,
  takeUp,
  task,
  tasks,
  TIPS,
  today,
  unit,
  unskip,
  why,
  worksOf,
} from '../core/teacher';
import { proposed, putOff } from '../core/honours';
import { finish, lessons } from '../core/notes';
import { phrase, teacher, type Unit } from '../core/teachers';
import { say } from '../core/speech';
import Cover from '../ui/Cover.vue';
import DrillCover from '../ui/DrillCover.vue';
import Games from '../ui/Games.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import LevelPanel from '../ui/LevelPanel.vue';
import Notebook from '../ui/Notebook.vue';
import Road from '../ui/Road.vue';
import Sheet from '../ui/Sheet.vue';
import Strip from '../ui/Strip.vue';
import Teacher from '../ui/Teacher.vue';
import Toggle from '../ui/Toggle.vue';
import Why from '../ui/Why.vue';
import Face from '../ui/Face.vue';
import Hall from '../ui/Hall.vue';
import Backdrop from '../ui/Backdrop.vue';
import { Ear } from '../audio/ear';
/** The place of the teacher: the class of today, one step in view at a time, and where the course is. All the rest is in the library. */
const sheet = ref<'' | 'memory' | 'minutes' | 'works' | 'road' | 'unit' | 'level' | 'why'>(''),
  about = ref<Unit | null>(null);
const steps = computed(() => today.value.steps),
  oks = computed(() => steps.value.map(done));
const at = ref(0);
watch(
  () => [steps.value, next.value] as const,
  () => {
    const back = steps.value.findIndex((s) => s.piece === last.value && !done(s));
    at.value = back >= 0 ? back : Math.max(0, steps.value.indexOf(next.value!));
  },
  { immediate: true },
);
const step = computed<Step | undefined>(() => steps.value[at.value]),
  it = computed(() => (step.value ? card(step.value.piece) : null)),
  speed = computed(() => (step.value ? Math.round(pace(step.value.piece) * 100) : 100));
/** What is proposed because of what was played has its figures to show */
const offer = computed(() => (step.value && !it.value?.made ? proposal(step.value.piece) : null));
/* What the teacher says: the greeting, and when touched, something about the app each time */
const told = ref(tutorPrefs.value.told ?? 0),
  line = ref(greeting());
watch([minutes, left, unit, resting, lesson], () => (line.value = greeting()));
watch(left, async (n) => n || (await assign(), (line.value = greeting())), { immediate: true });
/** The gesture: a finger up for an advice, applause at the end of the class, and arms crossed if nobody does anything for a while */
const idle = ref(false),
  tip = ref(''),
  pose = computed(() =>
    tip.value && line.value === tip.value
      ? 'mind'
      : steps.value.length && !next.value
        ? 'clap'
        : idle.value
          ? 'cross'
          : undefined,
  );
let bored = 0;
function awake() {
  idle.value = false;
  clearTimeout(bored);
  bored = window.setTimeout(() => (idle.value = true), 25_000);
}
onMounted(awake);
onBeforeUnmount(() => clearTimeout(bored));
function more() {
  const x = t(TIPS[told.value % TIPS.length]);
  if (line.value === x) say(x, aloud.value, teacher.value?.voice);
  line.value = tip.value = x;
  void saveTutor({ told: ++told.value });
}
async function play(s: Step) {
  void engine().unlock();
  await settle();
  last.value = s.piece;
  accept(
    s.piece,
    { sound: 'warm', technique: 'warm', recall: 'passage', study: 'work', work: 'work', friend: 'friend' }[
      s.kind
    ] as 'warm',
  );
  void patchState(s.piece, { rate: pace(s.piece) });
  void go({
    piece: s.piece,
    stand: true,
    lesson: true,
    loop: s.bars ?? null,
    suite: false,
    flowing: false,
  });
}
/** Homework goes straight to its bars */
function doTask(x: Task) {
  void engine().unlock();
  void patchState(x.piece, { rate: x.rate });
  void go({ piece: x.piece, stand: true, lesson: true, loop: x.bars ?? null, suite: false, flowing: false });
}
/** Somebody new who is not wanted is not a class to leave: one goes on alone, as before */
const alone = () => void saveTutor({ off: true }).then(() => tab('library'));
/** It is the head of the academy who takes one off the list */
function leave() {
  desk.value = { to: 'out', who: teacher.value?.id };
  leaveClass();
}
async function pass1(s: Step) {
  await settle();
  await (oks.value[at.value] ? unskip(s) : skip(s));
}
/** Works to choose from: those of the unit, and what suits for other reasons */
const others = computed(() => {
  const mine = unit.value ? worksOf(unit.value) : [],
    has = new Set(mine.map((c) => c.id));
  return offers.value.flatMap((o) => (has.has(o.piece) ? [] : (card(o.piece) ?? [])));
});
function choose(c: PieceCard) {
  sheet.value = '';
  last.value = c.id;
  void takeUp(c.id);
}
function look(u: Unit) {
  about.value = u;
  sheet.value = 'unit';
}
/** In a line: how much resists, and how much does not any more */
const recalled = computed(() => {
  const n = (...how: string[]) =>
      [...memory.value.places, ...memory.value.topics].filter((x) => how.includes(x.how)).length,
    l = [
      [n('stuck'), 'resists', 'resist'],
      [n('better'), 'getting better', 'getting better'],
      [n('over', 'good'), 'overcome', 'overcome'],
    ] as const;
  return (
    l.flatMap(([k, one, many]) => (k ? plural(k, one, many) : [])).join(' · ') ||
    t('What resists you, and what is already yours')
  );
});
const p = computed(() => (unit.value ? progressOf(unit.value) : null));
const dots = computed(() =>
  p.value
    ? (
        [
          ['Exercises', p.value.warm],
          ['Study', p.value.study],
          ['Work', p.value.work],
        ] as [string, [number, number]][]
      ).filter(([, [, n]]) => n)
    : [],
);
</script>
<template>
  <div class="screen" @pointerdown.passive="awake" @scroll.passive="awake">
    <button v-if="!hall && !stranger" class="out" @click="leaveClass()">
      <Icon name="back" :size="20" />{{ t('Leave the class') }}
    </button>
    <Hall v-if="hall" />
    <div v-else-if="resting" class="mid off">
      <Face :size="210" pose="play" />
      <h2>{{ t('{0} has the day off', NAME) }}</h2>
      <p class="dim">
        {{ t('Tomorrow your class will be ready. Today, play whatever you like.') }}
      </p>
      <button class="btn main big" @click="call()">{{ t('Call {0} now', NAME) }}</button>
    </div>
    <div v-else-if="stranger" class="meet">
      <Backdrop />
      <Teacher class="tea" :text="phrase('introduce', profile!.name, NAME)" pose="hold" stage />
      <div class="mins">
        <button v-for="n in MINUTES" :key="n" class="btn soft" @click="setMinutes(n)">{{ n }} min</button>
      </div>
      <button class="btn soft" @click="alone">{{ t('I prefer to go on my own') }}</button>
      <p class="dim">
        {{ t('You can have a day off, enrol with other teachers or go on your own whenever you like.') }}
      </p>
    </div>
    <div v-else class="wide cl">
      <Teacher
        class="tea"
        :text="line"
        :size="128"
        :pose="pose"
        :mood="next ? undefined : 'happy'"
        @more="more"
      />
      <section v-if="tasks.length" class="panel hw" :aria-label="t('Homework')">
        <h2>{{ t('Homework') }}</h2>
        <button v-for="x in tasks" :key="x.piece" class="row" :class="{ ok: x.done }" @click="doTask(x)">
          <Icon :name="x.done ? 'check' : 'pencil'" /><span class="grow"
            ><b>{{ card(x.piece)?.title }}</b
            ><small>{{ task(x) }}</small></span
          ><Icon name="play" :size="22" />
        </button>
      </section>
      <section v-if="lesson" class="panel les" :aria-label="t('Lesson')">
        <div class="grow">
          <p class="kick">{{ t('Lesson') }}</p>
          <h2>{{ lesson.title }}</h2>
          <p v-if="lesson.notes" class="dim">{{ lesson.notes.map(pitch).join(' · ') }}</p>
        </div>
        <div class="acts">
          <button class="btn main" @click="go({ learn: lesson.id })">{{ t('Begin') }}</button><button
            class="btn soft"
            @click="finish(lesson.id)"
          >
            {{ t('I already know this') }}
          </button>
        </div>
      </section>
      <section v-if="steps.length" class="day" :aria-label="t('Today’s class')">
        <div class="hd">
          <h2>{{ t('Today’s class') }}</h2>
          <button @click="sheet = 'minutes'">
            <span class="num">{{ minutes }} min</span><Icon name="next" :size="18" />
          </button>
        </div>
        <Strip :steps="steps" :done="oks" :at="at" @pick="at = $event" />
        <article v-if="step && it" :key="step.piece" class="st">
          <button class="art press" :aria-label="it.title" @click="go({ piece: it.id })">
            <DrillCover v-if="it.made" :card="it" wide /><Cover v-else :card="it" wide />
            <span class="tx"
              ><strong>{{ it.title }}</strong
              ><span class="m"
                ><Level :n="it.level" />{{
                  step.bars
                    ? placed({ piece: it.id, bars: step.bars }, true)
                    : it.made
                      ? it.subtitle
                      : t(it.composer)
                }}<span class="num">{{ mmss(it.duration) }}</span></span
              ></span
            >
          </button>
          <button v-if="offer" class="why" @click="sheet = 'why'">
            {{ why(step) }} <b>{{ t('Why?') }}</b>
          </button>
          <p v-else class="why">{{ why(step) }}</p>
          <div class="acts">
            <button class="btn main big go" @click="play(step)">
              <Icon name="play" :size="28" />{{ oks[at] ? t('Again') : t('Play')
              }}<span v-if="speed !== 100" class="num pc">{{ speed }} %</span>
            </button>
            <button v-if="step.kind === 'work'" class="btn soft" @click="sheet = 'works'">
              {{ t('Choose another') }}</button><button class="btn soft" @click="pass1(step)">
              {{ oks[at] ? t('Not done yet') : t('Skip it') }}
            </button>
          </div>
        </article>
      </section>
      <aside>
        <section v-if="unit && p" class="panel un">
          <p class="kick"><Level :n="unit.level" />{{ t('Your unit') }}</p>
          <h2>{{ unit.title }}</h2>
          <p>{{ unit.aim }}</p>
          <ul>
            <li v-for="[name, [n, all]] in dots" :key="name" :class="{ ok: n === all }">
              <Icon :name="n === all ? 'check' : 'music'" :size="20" /><b>{{ t(name) }}</b
              ><span class="num">{{ n }}/{{ all }}</span>
            </li>
          </ul>
          <p v-if="following" class="dim nx">{{ t('Next: {0}', following.title) }}</p>
          <div class="acts">
            <button class="btn soft" @click="sheet = 'road'">{{ t('See the whole road') }}</button><button
              class="btn soft"
              @click="pass(unit)"
            >
              {{ t('I already know this') }}
            </button>
          </div>
        </section>
        <section v-else-if="course.length" class="panel un">
          <h2>{{ t('You have reached the end of the road') }}</h2>
          <p>{{ phrase('end') }}</p>
          <div class="acts">
            <button class="btn soft" @click="sheet = 'road'">{{ t('See the whole road') }}</button>
          </div>
        </section>
        <section class="panel lv">
          <button class="row" @click="sheet = 'level'">
            <Level :n="level" /><span class="grow"
              ><b>{{ t('Your level') }}</b
              ><small>{{ t(LEVELS[level]) }}</small></span
            ><Icon name="next" :size="20" />
          </button>
          <div class="acts">
            <button class="btn soft" @click="harder(-1)">{{ t('Too hard') }}</button><button
              class="btn soft"
              @click="harder(1)"
            >
              {{ t('Too easy') }}
            </button>
          </div>
        </section>
        <section class="panel lv">
          <button class="row" @click="sheet = 'memory'">
            <Icon name="pencil" /><span class="grow"
              ><b>{{ t('What {0} remembers', NAME) }}</b
              ><small>{{ recalled }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section v-if="proposed" class="panel un exm">
          <p class="kick"><Icon name="pencil" :size="20" />{{ t('An exam?') }}</p>
          <h2>{{ proposed.title }}</h2>
          <p>
            {{ t('I think you are ready for it. If you would rather practise first, that is there too.') }}
          </p>
          <div class="acts">
            <button class="btn main" @click="go({ exam: proposed.id })">
              {{ t('Let us see') }}</button><button class="btn soft" @click="putOff(proposed)">
              {{ t('Another day') }}
            </button>
          </div>
        </section>
        <section v-if="lessons.length" class="panel lv">
          <button class="row" @click="go({ learn: '' })">
            <Icon name="music" /><span class="grow"
              ><b>{{ teacher?.instrument.title }}</b
              ><small>{{ t('Its notes, one by one, and the lessons') }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section class="panel lv">
          <button class="row" @click="go({ theory: '' })">
            <Icon name="class" /><span class="grow"
              ><b>{{ t('Reading and theory') }}</b
              ><small>{{ t('With {0}, without an instrument', HEAD) }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section class="panel lv">
          <h2>{{ t('Games') }}</h2>
          <Games />
        </section>
        <section class="panel lv">
          <button class="row" @click="go({ exam: '' })">
            <Icon name="pencil" /><span class="grow"
              ><b>{{ t('Exams') }}</b
              ><small>{{ t('Reading, rhythm, theory, positions and works, by grades') }}</small></span
            ><Icon name="next" :size="20" />
          </button>
          <button class="row" @click="go({ prizes: true })">
            <Icon name="progress" /><span class="grow"
              ><b>{{ t('Prizes') }}</b
              ><small>{{ t('Your medals and your certificates') }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section class="panel me">
          <Toggle
            v-if="Ear.possible"
            v-model="settings.ear"
            :label="t('Listen to me play')"
            :note="t('So that I can tell you which notes did not come out')"
          />
          <div class="acts">
            <button class="btn soft" @click="rest()">{{ t('Take the day off') }}</button><button
              class="btn soft"
              @click="leave()"
            >
              {{ t('Leave {0} for good', NAME) }}
            </button>
          </div>
        </section>
      </aside>
    </div>
    <Why v-if="sheet === 'why' && offer" :offer="offer" @close="sheet = ''" />
    <Sheet v-if="sheet === 'minutes'" :title="t('How long do you have today?')" @close="sheet = ''">
      <div class="mins">
        <button
          v-for="n in MINUTES"
          :key="n"
          class="btn soft"
          :aria-pressed="n === minutes"
          @click="
            setMinutes(n);
            sheet = '';
          "
        >
          {{ n }} min
        </button>
      </div>
      <p class="dim">{{ t('It is a guide: no clock runs, and nothing is cut short.') }}</p>
    </Sheet>
    <Sheet v-if="sheet === 'memory'" :title="t('What {0} remembers', NAME)" @close="sheet = ''">
      <Notebook />
    </Sheet>
    <Sheet v-if="sheet === 'works'" :title="t('Which one shall we study?')" @close="sheet = ''">
      <template
        v-for="[name, list] in [
          [unit ? unit.title : '', unit ? worksOf(unit) : []],
          [t('Others that suit you'), others],
        ] as [string, PieceCard[]][]"
        :key="name"
      >
        <template v-if="list.length"
          ><h3>{{ name }}</h3>
          <div v-for="c in list" :key="c.id" class="pick">
            <button class="row" @click="choose(c)">
              <span class="ar"><Cover :card="c" now /></span
              ><span class="grow"
                ><b>{{ c.title }}</b
                ><small
                  >{{ t(c.composer) }} · {{ mmss(c.duration)
                  }}{{ knows(c.id) ? ` · ${t('you know it')}` : '' }}</small
                ></span
              ><Level :n="c.level" /></button
            ><button
              v-if="others.includes(c)"
              class="btn round soft"
              :aria-label="t('Do not propose {0} again', c.title)"
              @click="refuse(offers.find((o) => o.piece === c.id)!)"
            >
              <Icon name="close" :size="20" />
            </button></div
        ></template>
      </template>
      <p class="dim">
        {{ t('Or open any piece in the library and touch “Study it in class”.') }}
      </p>
    </Sheet>
    <Sheet v-if="sheet === 'road'" :title="t('The road')" @close="sheet = ''"><Road @pick="look" /></Sheet>
    <Sheet v-if="sheet === 'unit' && about" :title="about.title" @close="sheet = 'road'">
      <p>{{ about.aim }}</p>
      <h3>{{ t('Works to choose from') }}</h3>
      <button v-for="c in worksOf(about)" :key="c.id" class="row pick" @click="go({ piece: c.id })">
        <span class="ar"><Cover :card="c" now /></span
        ><span class="grow"
          ><b>{{ c.title }}</b
          ><small>{{ t(c.composer) }} · {{ mmss(c.duration) }}</small></span
        ><Icon v-if="knows(c.id)" name="check" /><Level :n="c.level" />
      </button>
      <p class="dim">
        {{
          [
            plural(about.sound.length + about.technique.length, 'exercise', 'exercises'),
            about.studies.length && plural(about.studies.length, 'study', 'studies'),
          ]
            .filter(Boolean)
            .join(' · ')
        }}
      </p>
      <button
        v-if="about.id !== unit?.id"
        class="btn main wd"
        @click="
          goTo(about);
          sheet = '';
        "
      >
        {{ over(about) ? t('Go over it again') : t('Go to this unit') }}
      </button>
    </Sheet>
    <Sheet v-if="sheet === 'level'" :title="t('Your level')" @close="sheet = ''">
      <LevelPanel class="in" />
      <template v-if="aside.length">
        <h3>{{ t('Set aside') }}</h3>
        <div v-for="a in aside" :key="a.id" class="row as">
          <span class="grow"
            ><b>{{ cardOf(a.id)?.title ?? a.id }}</b
            ><small>{{ a.until ? t('Until {0}', datedDay(a.until)) : t('I do not propose it') }}</small></span
          ><button class="btn soft" @click="readmit(a.id)">{{ t('Bring back') }}</button>
        </div>
      </template>
    </Sheet>
  </div>
</template>
<style scoped>
.cl {
  display: grid;
  gap: 20px;
  align-items: start;
}
.out {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  margin-bottom: 8px;
  color: var(--dim);
  font-weight: 600;
}
.day {
  background: var(--bg2);
  border-radius: 28px;
  padding: 18px 18px 20px;
}
.hd {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}
h2 {
  font-size: 24px;
}
.hd button {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  color: var(--amber);
  font-weight: 600;
}
.st {
  margin-top: 8px;
  animation: st 0.4s var(--ease);
}
@keyframes st {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}
.art {
  position: relative;
  display: block;
  width: 100%;
  height: clamp(150px, 24vh, 230px);
  border-radius: 22px;
  overflow: hidden;
  contain: paint;
  text-align: left;
}
.tx {
  position: absolute;
  inset: auto 0 0;
  display: grid;
  gap: 4px;
  padding: 60px 18px 14px;
  background: linear-gradient(#07161c00, #07161ce0);
}
.tx strong {
  font: 800 clamp(23px, 4vw, 32px)/1.08 var(--display);
}
.m {
  display: flex;
  align-items: center;
  gap: 9px;
  color: #dbe6e6;
  font-size: 16px;
}
.why {
  display: block;
  min-height: 44px;
  font-size: 18px;
  margin: 12px 4px 14px;
  text-align: left;
}
.why b {
  color: var(--amber);
  font-weight: 600;
  white-space: nowrap;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.go {
  flex: 1 1 100%;
}
.acts .soft {
  flex: 1 1 auto;
  padding-inline: 14px;
}
.pc {
  opacity: 0.75;
}
aside {
  display: grid;
  gap: 16px;
}
.panel {
  margin: 0;
}
.kick {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--amber);
  font-weight: 600;
  margin-bottom: 6px;
}
.un h2 {
  margin-bottom: 8px;
}
ul {
  list-style: none;
  margin: 16px 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px 20px;
}
li {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--dim);
}
li b {
  font-weight: 600;
}
li.ok {
  color: var(--teal);
}
.nx {
  margin-bottom: 14px;
}
.exm .acts {
  margin-top: 14px;
}
.lv .row {
  width: 100%;
  min-height: 52px;
  text-align: left;
  margin-bottom: 10px;
}
.row b,
.pick b {
  display: block;
  font-weight: 600;
}
small {
  display: block;
  color: var(--dim);
  font-size: 15px;
}
.les {
  grid-column: 1 / -1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px 24px;
}
.les .grow {
  flex: 1 1 240px;
}
.hw {
  grid-column: 1 / -1;
  padding-bottom: 8px;
}
.hw .row {
  width: 100%;
  min-height: 62px;
  text-align: left;
}
.hw .ok {
  color: var(--teal);
}
.me .acts {
  margin-top: 12px;
}
.meet {
  display: grid;
  gap: 18px;
  width: min(660px, 100%);
  margin: 6vh auto 0;
}
.off {
  display: grid;
  justify-items: center;
  gap: 16px;
  text-align: center;
  padding-top: 10vh;
}
.mins {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(96px, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.mins [aria-pressed='true'] {
  background: var(--ink);
  color: var(--bg);
}
h3 {
  font-size: 19px;
  margin: 18px 0 4px;
}
.pick {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  min-height: 72px;
  text-align: left;
}
.pick .row {
  flex: 1;
  min-width: 0;
  text-align: left;
}
.ar {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  overflow: hidden;
  flex: none;
  contain: paint;
}
.wd {
  width: 100%;
  margin-top: 16px;
}
.in {
  --card: var(--bg2);
}
.as {
  min-height: 62px;
}
@media (min-width: 900px) {
  .cl {
    grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
  }
  .tea {
    grid-column: 1 / -1;
  }
}
</style>
