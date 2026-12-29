<script lang="ts">
import { ref as keep } from 'vue';
/** What was being looked at, on coming back from it */
const last = keep<string | null>(null);
</script>
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { plural, t } from '../core/i18n';
import { LEVELS } from '../core/practice';
import { mmss } from '../core/time';
import { MINUTES } from '../core/lesson';
import { dayNo } from '../core/tutor';
import type { PieceCard } from '../core/types';
import { accept, aloud, profile, saveTutor, settings, toast, tutorPrefs } from '../core/state';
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
  agenda,
  aim,
  begun,
  inCalendar,
  lacking,
  homework,
  last as closing,
  nextItem,
  opening,
  pass as over1,
  prepare,
  start,
  total,
  which,
  type Item,
} from '../core/agenda';
import {
  assign,
  call,
  card,
  coming,
  course,
  desk,
  goTo,
  hall,
  harder,
  HEAD,
  knows,
  leaveClass,
  left,
  minutes,
  NAME,
  ofWeek,
  oneMore,
  onDay,
  days,
  strandsOf,
  over,
  rest,
  resting,
  seat,
  setDays,
  setMinutes,
  settle,
  stranger,
  takeUp,
  task,
  tasks,
  TIPS,
  unit,
  wanted,
  week,
  weekday,
  why,
  work,
  worksOf,
  trialId,
} from '../core/teacher';
import { asked, grows, idle as spare, lines, towards, wantsGoals } from '../core/goals';
import { putOff } from '../core/honours';
import { titled } from '../core/examiner';
import { lessons } from '../core/notes';
import { openBook, topic } from '../core/theory';
import { able, allow, calendarFile, googleLink, look as look1 } from '../core/remind';
import { download } from '../core/save';
import { phrase, teacher, type Unit } from '../core/teachers';
import { say } from '../core/speech';
import Cover from '../ui/Cover.vue';
import DrillCover from '../ui/DrillCover.vue';
import GameCards from '../ui/GameCards.vue';
import Games from '../ui/Games.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import LevelPanel from '../ui/LevelPanel.vue';
import Needs from '../ui/Needs.vue';
import Notebook from '../ui/Notebook.vue';
import Road from '../ui/Road.vue';
import Sheet from '../ui/Sheet.vue';
import Teacher from '../ui/Teacher.vue';
import Toggle from '../ui/Toggle.vue';
import WeekStave from '../ui/WeekStave.vue';
import Why from '../ui/Why.vue';
import Face from '../ui/Face.vue';
import { playAlone } from '../ui/alone';
import Growth from '../ui/Growth.vue';
import Hall from '../ui/Hall.vue';
import Seats from '../ui/Seats.vue';
import Backdrop from '../ui/Backdrop.vue';
import { Ear } from '../audio/ear';
/** What each class of the week is for, if the teacher shares it out: the strands of each one */
const shared = computed(() => {
  const l = days.value.filter((d) => d.is !== 'rest');
  return l
    .map((d, i) => ({
      day: d.day,
      now: d.day === dayNo(Date.now()),
      done: d.is === 'held',
      strands: strandsOf(i + 1)
        .map((s) => s.title)
        .join(' · '),
    }))
    .filter((d) => d.strands);
});
/** With what a unit works on each strand */
const drilled = computed(
  () => teacher.value?.plan?.strands.filter((s) => about.value?.practice?.[s.id]?.length) ?? [],
);
/** The place of the teacher. She says what the week is for and what today is, and one button goes through all of it; the rest waits behind two
 *  doors: what one tells her, and what one does alone (docs/design/class.md). */
const sheet = ref<
    | ''
    | 'growth'
    | 'memory'
    | 'minutes'
    | 'works'
    | 'road'
    | 'unit'
    | 'level'
    | 'why'
    | 'talk'
    | 'own'
    | 'days'
  >(''),
  about = ref<Unit | null>(null);
/** One of the list may be open, to see what it is, or to do it out of turn */
const open = ref<string | null>(last.value);
last.value = null;
const step = computed(() => {
    const x = agenda.value.find((y) => y.key === open.value);
    return x?.is === 'step' ? x.step : undefined;
  }),
  it = computed(() => (step.value ? card(step.value.piece) : null));
/** What is proposed because of what was played has its figures to show */
const offer = computed(() => (step.value && !it.value?.made ? proposal(step.value.piece) : null));
/* What the teacher says: the greeting, and when touched, something about the app each time */
const told = ref(tutorPrefs.value.told ?? 0),
  line = ref(opening());
watch(
  [minutes, left, () => unit.value?.id, resting, onDay, work, () => nextItem.value?.key],
  () => (line.value = opening()),
);
watch(left, async (n) => n || (await assign(), (line.value = opening())), { immediate: true });
watch(work, prepare, { immediate: true });
/** The gesture: a finger up for an advice, applause at the end of the class, and arms crossed if nobody does anything for a while */
const idle = ref(false),
  tip = ref(''),
  finished = computed(() => !nextItem.value && begun.value),
  pose = computed(() =>
    tip.value && line.value === tip.value
      ? 'mind'
      : finished.value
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
onMounted(() => {
  awake();
  void openBook().catch(() => {});
});
onBeforeUnmount(() => clearTimeout(bored));
function more() {
  const x = t(TIPS[told.value % TIPS.length]);
  if (line.value === x) say(x, aloud.value, teacher.value?.voice);
  line.value = tip.value = x;
  void saveTutor({ told: ++told.value });
}
async function play(x: Item) {
  void engine().unlock();
  if (x.is === 'step') {
    await settle();
    last.value = x.key;
    accept(
      x.step.piece,
      {
        sound: 'warm',
        technique: 'warm',
        recall: 'passage',
        study: 'work',
        work: 'work',
        friend: 'friend',
      }[x.step.kind] as 'warm',
    );
  }
  await start(x);
}
/** On a day without a class there may be homework, and nothing more is asked for */
const owed = computed(() => tasks.value.filter((x) => !x.done));
/** Somebody new who is not wanted is not a class to leave: one goes on alone, as before */
const alone = () => void saveTutor({ off: true }).then(() => tab('library'));
/** It is the head of the academy who takes one off the list */
function leave() {
  sheet.value = '';
  desk.value = { to: 'out', who: teacher.value?.id };
  leaveClass();
}
function put(x: Item) {
  if (x.is === 'exam') void putOff({ id: x.id });
  else void over1(x);
  open.value = null;
}
/** One day less, or one more; there has to be some */
function can(i: number) {
  const l = wanted.value.includes(i) ? wanted.value.filter((x) => x !== i) : [...wanted.value, i].sort();
  if (l.length) void setDays(l);
}
/** Works to choose from: those of the unit, and what suits for other reasons */
const others = computed(() => {
  const mine = unit.value ? worksOf(unit.value) : [],
    has = new Set(mine.map((c) => c.id));
  return offers.value.flatMap((o) => (has.has(o.piece) ? [] : (card(o.piece) ?? [])));
});
/* The classes, in the calendar of whoever wants them there (core/remind.ts) */
const at = computed({
    get: () => inCalendar().at,
    set: (x) => x && void saveTutor({ remind: { ...tutorPrefs.value.remind, at: x } }),
  }),
  reminds = computed({
    get: () => !!tutorPrefs.value.remind?.app,
    set: (on) =>
      void (async () => {
        if (on && !(await allow()))
          return toast('Notifications are blocked: they are allowed in the settings of the telephone');
        await saveTutor({ remind: { ...tutorPrefs.value.remind, app: on } });
      })(),
  });
const toCalendar = () =>
  download('tutti-academy.ics', calendarFile(inCalendar(), `class-${teacher.value?.id}`), 'text/calendar');
const toGoogle = () => void window.open(googleLink(inCalendar()), '_blank', 'noopener');
watch(sheet, (x) => x === 'days' && void look1());
function choose(c: PieceCard) {
  sheet.value = '';
  void takeUp(c.id);
}
function look(u: Unit) {
  about.value = u;
  sheet.value = 'unit';
}
/** What is looked after these weeks, in a line (core/goals.ts) */
const looked = computed(() =>
  lines.value
    .filter((x) => x.goal)
    .map((x) => x.step!.title)
    .join(' · '),
);
watch(
  asked,
  (yes) => {
    if (!yes) return;
    asked.value = false;
    sheet.value = 'growth';
  },
  { immediate: true },
);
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
async function tell(by: 1 | -1) {
  sheet.value = '';
  await harder(by);
}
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
        {{
          coming
            ? t('Your class goes to {0}. Today, play whatever you like.', weekday(coming))
            : t('Next week your classes will be ready. Today, play whatever you like.')
        }}
      </p>
      <button class="btn main big" @click="call()">{{ t('Call {0} now', NAME) }}</button>
      <GameCards />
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
      <Teacher class="tea" :text="line" :pose="pose" :mood="nextItem ? undefined : 'happy'" stage @more="more"
        ><p class="wh">{{ which }}</p>
        <div class="now">
          <template v-if="!onDay"
            ><button v-if="owed.length" class="btn main big" @click="play(homework(owed[0]))">
              <Icon name="pencil" :size="24" />{{ t('Do the homework') }}</button
            ><button class="btn big" :class="owed.length ? 'dark' : 'main'" @click="oneMore()">
              {{ t('Have a class today') }}
            </button></template
          ><template v-else-if="nextItem"
            ><button class="btn main big go" @click="play(nextItem)">
              <Icon name="play" :size="28" />{{ begun ? t('Go on with it') : t('Begin the class') }}</button
            ><span class="num">{{ minutes }} min</span></template
          ><button v-else-if="owed.length" class="btn dark big" @click="play(homework(owed[0]))">
            <Icon name="pencil" :size="24" />{{ t('Do the homework') }}
          </button>
        </div></Teacher
      >
      <Seats @road="sheet = 'road'" />
      <section v-if="onDay" class="plan" :aria-label="t('Today’s class')">
        <h2>
          {{ finished ? t('What we did today') : t('What we will do today')
          }}<span class="num">{{ total }} min</span>
        </h2>
        <ol>
          <li
            v-for="(x, i) in agenda"
            :key="x.key"
            :class="[
              x.is,
              x.is === 'step' && x.step.kind,
              { ok: x.done, now: x === nextItem, open: open === x.key },
            ]"
          >
            <button class="it" :aria-expanded="open === x.key" @click="open = open === x.key ? null : x.key">
              <i
                ><Icon v-if="x.done" name="check" :size="20" /><template v-else>{{ i + 1 }}</template></i
              ><span class="grow"
                ><b>{{ x.title }}</b
                ><small v-if="x.says">{{ x.says }}</small></span
              ><span class="num">{{ x.minutes }} min</span><Icon name="next" :size="18" class="ch" />
            </button>
            <div v-if="open === x.key" class="more">
              <template v-if="x.is === 'step' && it">
                <button class="art press" :aria-label="it.title" @click="go({ piece: it.id })">
                  <DrillCover v-if="it.made" :card="it" wide /><Cover v-else :card="it" wide />
                  <span class="m"
                    ><Level :n="it.level" />{{
                      x.step.bars
                        ? placed({ piece: it.id, bars: x.step.bars }, true)
                        : it.made
                          ? it.subtitle
                          : t(it.composer)
                    }}<span class="num">{{ mmss(it.duration) }}</span></span
                  >
                </button>
                <button v-if="offer" class="why" @click="sheet = 'why'">
                  {{ why(x.step) }} <b>{{ t('Why?') }}</b>
                </button>
                <p v-else-if="why(x.step)" class="why">{{ why(x.step) }}</p>
              </template>
              <template v-if="x.is === 'theory' && lacking.length">
                <p class="why">
                  {{
                    t(
                      'In “{0}” we are going to use this. Do you know it already? Tick it, and we go on; if not, Maestro Tutti explains it to you.',
                      unit?.title,
                    )
                  }}
                </p>
                <Needs :of="lacking" />
              </template>
              <div class="acts">
                <button class="btn" :class="x === nextItem ? 'main' : 'soft'" @click="play(x)">
                  <Icon name="play" :size="22" />{{
                    x.done ? t('Again') : x.is === 'step' || x.is === 'task' ? t('Play') : t('Begin')
                  }}</button
                ><button
                  v-if="x.is === 'step' && x.step.kind === 'work'"
                  class="btn soft"
                  @click="sheet = 'works'"
                >
                  {{ t('Choose another') }}</button
                ><button v-if="x.is === 'lesson' && !x.done" class="btn soft" @click="put(x)">
                  {{ t('I already know this') }}</button
                ><button
                  v-else-if="['step', 'exam', 'theory', 'growth'].includes(x.is)"
                  class="btn soft"
                  @click="put(x)"
                >
                  {{ x.done ? t('Not done yet') : t('Not today') }}
                </button>
              </div>
            </div>
          </li>
        </ol>
      </section>
      <section v-else-if="tasks.length" class="plan" :aria-label="t('Homework')">
        <h2>{{ t('Homework') }}</h2>
        <ol>
          <li v-for="(x, i) in tasks" :key="x.piece" class="task" :class="{ ok: x.done, now: x === owed[0] }">
            <button class="it" @click="play(homework(x))">
              <i
                ><Icon v-if="x.done" name="check" :size="20" /><template v-else>{{ i + 1 }}</template></i
              ><span class="grow"
                ><b>{{ card(x.piece)?.title }}</b
                ><small>{{ task(x) }}</small></span
              ><Icon name="play" :size="20" />
            </button>
          </li>
        </ol>
      </section>
      <section v-if="!onDay && spare.length" class="plan" :aria-label="t('Ten minutes, if you feel like it')">
        <h2>{{ t('Ten minutes, if you feel like it') }}</h2>
        <ol>
          <li v-for="(x, i) in spare" :key="x.piece" class="task">
            <button class="it" @click="playAlone(x.piece)">
              <i>{{ i + 1 }}</i><span class="grow"
                ><b>{{ x.title }}</b
                ><small>{{ x.says }}</small></span
              ><Icon name="play" :size="20" />
            </button>
          </li>
        </ol>
      </section>
      <section class="wek" :aria-label="t('Your week')">
        <h2>
          {{ t('Your week')
          }}<button @click="sheet = 'days'">
            {{ plural(ofWeek, 'class', 'classes') }}<Icon name="pencil" :size="18" />
          </button>
        </h2>
        <WeekStave />
        <ol v-if="shared.length" class="str">
          <li v-for="d in shared" :key="d.day" :class="{ now: d.now, ok: d.done }">
            <b>{{ d.now ? t('Today') : weekday(d.day) }}</b><span>{{ d.strands }}</span>
          </li>
        </ol>
        <div v-if="aim" class="aim">
          <p class="kick">
            {{ closing && ofWeek > 1 ? t('On {0}', weekday(closing.day)) : t('What the week is for') }}
          </p>
          <b>{{ aim.title }}</b>
          <p v-if="aim.says">{{ aim.says }}</p>
        </div>
        <button v-if="grows && wantsGoals && looked" class="gls" @click="sheet = 'growth'">
          <span class="kick">{{ t('What we work on these weeks') }}</span>
          <b>{{ looked }}</b><Icon name="next" :size="20" />
        </button>
        <div class="doors">
          <button class="btn soft" @click="sheet = 'talk'">{{ t('Talk to {0}', NAME) }}</button><button
            class="btn soft"
            @click="sheet = 'own'"
          >
            {{ t('On my own') }}
          </button>
        </div>
      </section>
      <section class="play">
        <h2>
          {{ t('Games')
          }}<button @click="go({ games: true })">
            {{ t('All of them') }}<Icon name="next" :size="18" />
          </button>
        </h2>
        <GameCards />
      </section>
    </div>
    <Sheet v-if="sheet === 'talk'" :title="t('What would you like to tell me?')" @close="sheet = ''">
      <div class="rows">
        <button class="row" @click="sheet = 'minutes'">
          <Icon name="speed" /><span class="grow"
            ><b>{{ t('How long I have today') }}</b
            ><small>{{ minutes }} min</small></span
          ><Icon name="next" :size="20" /></button
        ><button class="row" @click="sheet = 'days'">
          <Icon name="class" /><span class="grow"
            ><b>{{ t('The days I can') }}</b
            ><small>{{ wanted.map((i) => weekday(week.from + i, 'short')).join(' · ') }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button
          v-if="onDay"
          class="row"
          @click="
            sheet = '';
            rest();
          "
        >
          <Icon name="moon" /><span class="grow"
            ><b>{{ t('I cannot today') }}</b
            ><small>{{ t('I will find it another day') }}</small></span
          ></button
        ><button v-if="course.length" class="row" @click="tell(-1)">
          <Icon name="down" /><span class="grow"
            ><b>{{ t('It is too hard') }}</b
            ><small>{{ t('We go back one unit') }}</small></span
          ></button
        ><button v-if="course.length" class="row" @click="tell(1)">
          <Icon name="up" /><span class="grow"
            ><b>{{ t('It is too easy') }}</b
            ><small>{{ t('We go on to the next unit') }}</small></span
          ></button
        ><button class="row" @click="sheet = 'works'">
          <Icon name="music" /><span class="grow"
            ><b>{{ t('I would like to study another work') }}</b
            ><small v-if="work">{{ t('Now, “{0}”', card(work)?.title) }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button v-if="course.length" class="row" @click="sheet = 'road'">
          <Icon name="follow" /><span class="grow"
            ><b>{{ t('Where the course goes') }}</b
            ><small>{{ unit ? unit.title : t('You have reached the end of the road') }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button v-if="grows" class="row" @click="sheet = 'growth'">
          <Icon name="up" /><span class="grow"
            ><b>{{ t('What we work on besides the course') }}</b
            ><small>{{ looked || t('The sound, the scales: what is never finished') }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button class="row" @click="sheet = 'memory'">
          <Icon name="pencil" /><span class="grow"
            ><b>{{ t('What do you remember of me?') }}</b
            ><small>{{ recalled }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button class="row" @click="sheet = 'level'">
          <Level :n="level" /><span class="grow"
            ><b>{{ t('Your level') }}</b
            ><small>{{ t(LEVELS[level]) }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button
          class="row"
          @click="
            sheet = '';
            more();
          "
        >
          <Icon name="spark" /><span class="grow"
            ><b>{{ t('Give me some advice on the app') }}</b></span
          >
        </button>
      </div>
      <Toggle
        v-if="Ear.possible"
        v-model="settings.ear"
        :label="t('Listen to me play')"
        :note="t('So that I can tell you which notes did not come out')"
      />
      <button class="btn soft wd" @click="leave()">{{ t('Leave {0} for good', NAME) }}</button>
    </Sheet>
    <Sheet v-if="sheet === 'own'" :title="t('On my own')" @close="sheet = ''">
      <p class="dim">
        {{ t('None of this is homework: it is there for whenever you feel like it.') }}
      </p>
      <div class="rows">
        <button v-if="lessons.length" class="row" @click="go({ learn: '' })">
          <Icon name="music" /><span class="grow"
            ><b>{{ teacher?.instrument.title }}</b
            ><small>{{ t('Its notes, one by one, and the lessons') }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button class="row" @click="go({ theory: '' })">
          <Icon name="class" /><span class="grow"
            ><b>{{ t('Reading and theory') }}</b
            ><small>{{ t('With {0}, without an instrument', HEAD) }}</small></span
          ><Icon name="next" :size="20" /></button
        ><Games /><button class="row" @click="go({ exam: '' })">
          <Icon name="pencil" /><span class="grow"
            ><b>{{ t('Exams') }}</b
            ><small>{{ t('Reading, rhythm, theory, positions and works, by grades') }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button class="row" @click="go({ prizes: true })">
          <Icon name="progress" /><span class="grow"
            ><b>{{ t('Prizes') }}</b
            ><small>{{ t('Your medals and your certificates') }}</small></span
          ><Icon name="next" :size="20" /></button
        ><button class="row" @click="tab('library')">
          <Icon name="library" /><span class="grow"
            ><b>{{ t('I choose what I play') }}</b
            ><small>{{ t('All the pieces, in the library') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
      </div>
    </Sheet>
    <Sheet v-if="sheet === 'days'" :title="t('Which days can you?')" @close="sheet = ''">
      <div class="dys">
        <button
          v-for="i in 7"
          :key="i"
          class="btn soft"
          :aria-pressed="wanted.includes(i - 1)"
          @click="can(i - 1)"
        >
          {{ weekday(week.from + i - 1) }}
        </button>
      </div>
      <p class="dim">
        {{ t('If one day it cannot be, I move the class to another. Nothing happens.') }}
      </p>
      <h3>{{ t('Shall something remind you?') }}</h3>
      <p class="dim">
        {{
          t(
            'Only if you like. In your calendar they are at their time every week, with a reminder ten minutes before.',
          )
        }}
      </p>
      <label class="at"
        ><span>{{ t('At what time?') }}</span
        ><input v-model.lazy="at" type="time"
      /></label>
      <div class="acts">
        <button class="btn soft" @click="toCalendar()">
          <Icon name="download" />{{ t('To my calendar') }}</button
        ><button class="btn soft" @click="toGoogle()">{{ t('To Google Calendar') }}</button>
      </div>
      <Toggle
        v-if="able || reminds"
        v-model="reminds"
        :label="t('Let the app remind me')"
        :note="
          t(
            'A notice on the days with a class, if I have not come yet. Android chooses the moment, and may miss one.',
          )
        "
      />
    </Sheet>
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
      <Toggle
        :model-value="tutorPrefs.theory !== false"
        :label="t('A part of it, with Maestro Tutti')"
        :note="
          t(
            'A third of each class, to read and to understand what you play, until you know all that you need',
          )
        "
        @update:model-value="saveTutor({ theory: $event, today: undefined })"
      />
    </Sheet>
    <Sheet v-if="sheet === 'growth'" :title="t('Your progress')" @close="sheet = ''">
      <Growth />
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
          <div v-for="{ card: c, says } in towards(list)" :key="c.id" class="pick">
            <button class="row" @click="choose(c)">
              <span class="ar"><Cover :card="c" now /></span
              ><span class="grow"
                ><b>{{ c.title }}</b
                ><small
                  >{{ t(c.composer) }} · {{ mmss(c.duration)
                  }}{{ knows(c.id) ? ` · ${t('you know it')}` : '' }}</small
                ><small v-if="says" class="suits">{{ says }}</small></span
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
    <Sheet v-if="sheet === 'road'" :title="t('The road')" @close="sheet = ''">
      <p v-if="seat" class="dim">
        {{
          t(
            'You are in course {0}: {1}. If it is not yours, touch the unit where you want to go on.',
            seat.n,
            seat.title,
          )
        }}
      </p>
      <Road @pick="look"
    /></Sheet>
    <Sheet v-if="sheet === 'unit' && about" :title="about.title" @close="sheet = 'road'">
      <p>{{ about.aim }}</p>
      <button v-if="about.trial?.length" class="row" @click="go({ exam: trialId(about) })">
        <Icon name="class" /><span class="grow"
          ><b>{{ titled(about) }}</b
          ><small>{{ about.trial.map((x) => x.title).join(' · ') }}</small></span
        ><Icon name="next" :size="20" />
      </button>
      <p v-if="about.weeks" class="dim">
        {{ t('It usually takes {0}.', plural(about.weeks, 'week', 'weeks')) }}
      </p>
      <template v-if="about.needs?.length">
        <h3>{{ t('What it is built on, with Maestro Tutti') }}</h3>
        <Needs :of="about.needs.flatMap((id) => topic(id) ?? [])" />
      </template>
      <template v-if="drilled.length">
        <h3>{{ t('What is worked on') }}</h3>
        <dl class="dr">
          <div v-for="s in drilled" :key="s.id">
            <dt>{{ s.title }}</dt>
            <dd>{{ s.why }}</dd>
          </div>
        </dl>
      </template>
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
            plural(
              about.sound.length + about.technique.length + Object.values(about.practice ?? {}).flat().length,
              'exercise',
              'exercises',
            ),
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
  grid-template-columns: minmax(0, 1fr);
  gap: 26px 44px;
  align-items: start;
}
.out {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  color: var(--dim);
  font-weight: 600;
}
/* ── The teacher, and the one thing to do now ── */
.tea {
  --fig: min(30vh, 260px);
}
.wh {
  order: -1;
  color: var(--inner);
  font: 700 16px var(--display);
  animation: none;
}
.now {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 18px;
}
.now .big {
  flex: 1 1 auto;
}
.now .num {
  opacity: 0.65;
  font-weight: 600;
}
.dark {
  background: #8d7d6638;
  color: inherit;
}
h2 {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 44px;
  margin-bottom: 8px;
  font-size: 23px;
}
h2 .num,
h2 button {
  color: var(--dim);
  font: 600 16px var(--body, inherit);
}
h2 button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
}
/* ── What is done today, one thing after another ── */
ol {
  margin: 0;
  padding: 0;
  list-style: none;
}
li {
  position: relative;
}
li:not(:last-child)::after {
  content: '';
  position: absolute;
  left: 18px;
  top: 50px;
  bottom: -12px;
  width: 2px;
  background: rgb(var(--ink-rgb) / 18%);
}
.it {
  display: grid;
  grid-template-columns: 38px minmax(0, 1fr) auto 18px;
  align-items: center;
  gap: 0 14px;
  width: 100%;
  min-height: 64px;
  padding: 8px 0;
  text-align: left;
}
.task .it {
  grid-template-columns: 38px minmax(0, 1fr) auto;
}
i {
  position: relative;
  z-index: 1;
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: 2.5px solid rgb(var(--ink-rgb) / 35%);
  background: var(--bg);
  color: var(--dim);
  font: 700 17px var(--display);
}
.now > .it i {
  background: var(--coral);
  border-color: var(--coral);
  color: var(--on);
}
.ok > .it i {
  background: var(--teal);
  border-color: var(--teal);
  color: var(--on);
}
.ok > .it b {
  color: var(--dim);
}
.it b {
  display: block;
  font: 700 18px/1.2 var(--display);
}
.it .num {
  color: var(--dim);
  font-size: 15.5px;
  white-space: nowrap;
}
.ch {
  color: var(--dim);
  transition: transform 0.2s;
}
.open .ch {
  transform: rotate(90deg);
}
small {
  display: block;
  margin-top: 2px;
  color: var(--dim);
  font-size: 15.5px;
  line-height: 1.3;
}
.more {
  padding: 4px 0 18px 52px;
  animation: st 0.3s var(--ease);
}
@keyframes st {
  from {
    opacity: 0;
    transform: translateY(-6px);
  }
}
.art {
  position: relative;
  display: block;
  width: 100%;
  height: clamp(120px, 18vh, 170px);
  border-radius: 20px;
  overflow: hidden;
  contain: paint;
  text-align: left;
}
.m {
  position: absolute;
  inset: auto 0 0;
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 40px 14px 11px;
  background: linear-gradient(#07161c00, #07161ce0);
  color: #dbe6e6;
  font-size: 15.5px;
}
.why {
  display: block;
  min-height: 44px;
  margin: 10px 0 12px;
  font-size: 17px;
  line-height: 1.35;
  text-align: left;
}
.why b {
  color: var(--gold);
  font-weight: 600;
  white-space: nowrap;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn {
  flex: 1 1 auto;
  padding-inline: 16px;
}
/* ── The week ── */
.str {
  display: grid;
  gap: 2px;
  margin: 10px 0 4px;
  padding: 0;
  list-style: none;
}
.str li {
  display: grid;
  grid-template-columns: 92px minmax(0, 1fr);
  gap: 10px;
  padding: 8px 12px;
  border-radius: 14px;
  line-height: 1.35;
}
.str b::first-letter {
  text-transform: uppercase;
}
.str span {
  color: var(--dim);
}
.str .now {
  background: rgb(var(--coral-rgb) / 15%);
}
.str .now span {
  color: inherit;
}
.str .ok b {
  color: var(--leaf);
}
.dr {
  display: grid;
  gap: 10px;
  margin: 0;
}
.dr dt {
  font-weight: 700;
}
.dr dd {
  margin: 0;
  color: var(--dim);
  line-height: 1.4;
}
.aim {
  margin-top: 8px;
  padding: 15px 18px;
  border-radius: 20px;
  background: var(--bg2);
}
.aim b {
  font: 700 19px/1.25 var(--display);
}
.aim p {
  margin-top: 4px;
  color: var(--dim);
  font-size: 16px;
  line-height: 1.35;
}
.aim .kick {
  margin: 0 0 3px;
  color: var(--gold);
  font-weight: 600;
}
.suits {
  color: var(--teal);
}
.gls {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 2px 10px;
  align-items: center;
  width: 100%;
  padding: 14px 16px;
  border-radius: 20px;
  background: var(--card2);
  text-align: left;
}
.gls .kick {
  grid-column: 1 / -1;
}
.doors {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
}
.doors .btn {
  flex: 1 1 150px;
  min-height: 54px;
  padding-inline: 12px;
}
/* ── What waits behind the doors ── */
.rows {
  display: grid;
  margin-bottom: 12px;
}
.rows :deep(.row) {
  width: 100%;
  gap: 14px;
  min-height: 62px;
  padding-block: 7px;
  text-align: left;
}
.row b,
.pick b {
  display: block;
  font-weight: 600;
}
.dys {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.dys .btn {
  text-transform: capitalize;
}
.at {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  margin: 12px 0;
  font-weight: 600;
}
.at input {
  min-height: 50px;
  padding: 0 14px;
  border: 1.5px solid var(--line);
  border-radius: 14px;
  background: var(--bg);
  font-size: 19px;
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
.mins [aria-pressed='true'],
.dys [aria-pressed='true'] {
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
.rows .lv {
  width: 24px;
  gap: 1.5px;
}
@media (max-width: 520px) {
  .tea .num {
    display: none;
  }
}
/* With room, she stands beside what she says, and the week beside the day */
@media (min-width: 900px) {
  .cl {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }
  .tea {
    grid-column: 1 / -1;
    flex-direction: row !important;
    align-items: flex-end !important;
  }
  .tea :deep(.say) {
    flex: 1;
    align-self: flex-end !important;
    margin: 0 0 14px -4px !important;
    border-radius: 26px 26px 26px 6px !important;
  }
  .tea :deep(.nm) {
    display: none;
  }
  .now .big {
    flex: 0 0 auto;
  }
}
</style>
