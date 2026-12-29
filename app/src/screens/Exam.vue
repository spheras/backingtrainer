<script setup lang="ts">
import { computed, onMounted, ref, shallowRef, watch } from 'vue';
import {
  answered,
  enough,
  GRADES,
  honours,
  isRight,
  passed,
  whole,
  type Exam,
  type Given,
  type Grade,
  type Question as Asked,
} from '../core/exam';
import { examOf, idOf, keep, ofGrade, played, resultOf, results, subjects, theirs } from '../core/honours';
import { dated } from '../core/coach';
import { figure, PASSED, said, TOP, type Played } from '../core/audition';
import { t } from '../core/i18n';
import { back, go, route, tab } from '../core/nav';
import { kind } from '../core/notes';
import { LEVELS } from '../core/practice';
import { profile } from '../core/state';
import { hired, trialId } from '../core/teacher';
import { partIn } from '../core/exam/course';
import { resultIn, titled, trialIn, trials } from '../core/examiner';
import { askedIn, handIn, openFor, opened, openYear, testOf } from '../core/theory';
import { dress, instrument, teacher } from '../core/teachers';
import { engine } from '../audio/engine';
import { warmUp } from '../score/client';
import CertificateSheet from '../ui/CertificateSheet.vue';
import CourseExam from '../ui/exam/CourseExam.vue';
import PlayingExam from '../ui/exam/PlayingExam.vue';
import Paper from '../ui/exam/Paper.vue';
import Icon from '../ui/Icon.vue';
import Question from '../ui/Question.vue';
import Seal from '../ui/Seal.vue';
import Teacher from '../ui/Teacher.vue';
import WorkMark from '../ui/WorkMark.vue';
import type { Pose } from '../ui/Face.vue';
/** The exams (docs/design/exams.md): the hall with all of them, and one of them: what is in it, its ten questions, and how it went. Practising is
 *  the same without an end, and with the answer at once. */
const course = partIn(route.exam ?? ''),
  playing = computed(() => trialIn(route.exam ?? ''));
const one = computed(() =>
    course?.part === 'theory'
      ? opened(course.grade)
        ? askedIn(course.grade)
        : null
      : (testOf(route.exam ?? '') ?? examOf(route.exam ?? '')),
  ),
  /** it is of the head of the academy, whoever one's teacher is, and it has no certificate of its own */ his =
    computed(() => !!one.value && !!(one.value.topic || one.value.part));
/** Those of the head of the academy are in his books, by years (core/theory.ts) */
const failed = ref(false),
  booked = course?.part === 'theory' || !!route.exam?.startsWith('topic.'),
  bring = () => {
    failed.value = false;
    if (booked) (course ? openYear(course.grade) : openFor(route.exam!)).catch(() => (failed.value = true));
  };
bring();
if (teacher.value) void dress(teacher.value.id);
onMounted(warmUp);
const here = computed(() => (hired.value ? teacher.value : null)),
  old = computed(() => (one.value ? resultOf(one.value.id) : undefined));
const seal = (id: string) => {
  const r = resultOf(id);
  return honours(r) ? 'honours' : passed(r) ? 'passed' : r ? 'tried' : 'none';
};
const marks = (id: string) => {
  const r = resultOf(id);
  return r ? `${r.best}/${r.of}` : ' ';
};
const STATE = { none: '', tried: 'tried', passed: 'passed', honours: 'passed with honours' };

/* ── One of them ── */
type Is = 'door' | 'exam' | 'practice' | 'end';
const is = ref<Is>('door'),
  list = shallowRef<Asked[]>([]),
  given = ref<Given[]>([]),
  at = ref(0),
  /** practising: the answer is on view */ shown = ref(false),
  /** with this part, the course is over */ crowned = ref(false),
  /** those of this practice */ score = ref({ ok: 0, of: 0 }),
  first = ref(false),
  paper = ref(false),
  top = ref<HTMLElement>();
const q = computed(() => list.value[at.value]),
  all = computed(() => (instrument.value.positions ?? []).filter((x) => !x.kind || x.kind === kind.value)),
  good = (i: number) => isRight(list.value[i], given.value[i], all.value),
  ok = computed(() => list.value.filter((_, i) => good(i)).length),
  wrong = computed(() => list.value.map((_, i) => i).filter((i) => !good(i))),
  pass = computed(() => ok.value >= enough(list.value.length));
watch([at, is], () => top.value?.scrollTo(0, 0));
function begin(how: 'exam' | 'practice') {
  void engine().unlock();
  list.value = how === 'exam' ? one.value!.questions() : [one.value!.another()];
  given.value = list.value.map(() => ({}));
  at.value = 0;
  shown.value = crowned.value = false;
  score.value = { ok: 0, of: 0 };
  is.value = how;
}
async function on() {
  if (is.value === 'exam') {
    if (at.value + 1 < list.value.length) return void at.value++;
    is.value = 'end';
    if (course?.part) crowned.value = await handIn(course.grade, course.part, ok.value, list.value.length);
    else first.value = await keep(one.value!, ok.value, list.value.length);
    return;
  }
  if (!shown.value) return check();
  list.value = [one.value!.another(q.value)];
  given.value = [{}];
  shown.value = false;
  top.value?.scrollTo(0, 0);
}
function check() {
  shown.value = true;
  score.value = { ok: score.value.ok + +good(0), of: score.value.of + 1 };
}
/** Practising, whoever chooses an answer sees at once whether it is right */
function answer(x: Given) {
  given.value = given.value.map((y, i) => (i === at.value ? x : y));
  if (is.value === 'practice' && x.pick !== undefined && !shown.value) check();
}
const ready = computed(() => !!q.value && answered(q.value, given.value[at.value]));

/* ── What is said ── */
const door = computed(() => {
  const r = old.value;
  if (one.value!.topic && passed(r))
    return t('This topic is settled: you have passed its test. You can take it again whenever you like.');
  if (honours(r))
    return t('This one you have without a single mistake. You can take it again whenever you like.');
  if (passed(r))
    return t('You have already passed it. If you want honours, all the answers have to be right.');
  if (r) return t('You were at {0} out of {1}. Practise a little and it is yours.', r.best, r.of);
  return t(
    '{0} questions, and with {1} right ones you pass. There is no hurry: no clock is running.',
    one.value!.long,
    enough(one.value!.long),
  );
});
const verdict = computed<{ text: string; pose: Pose }>(() => {
  const n = profile.value?.name ?? '';
  if (ok.value === list.value.length)
    return { text: t('Perfect, {0}! Not a single mistake.', n), pose: 'clap' };
  if (crowned.value && course)
    return {
      text: t('And with this one, all of it is done: course {0} is yours. Congratulations!', course.grade),
      pose: 'clap',
    };
  if (pass.value) return { text: t('Passed, {0}! Look at the ones that got away.', n), pose: 'clap' };
  return ok.value >= enough(list.value.length) - 2
    ? { text: t('So close! Look at these ones, and take it again whenever you like.'), pose: 'mind' }
    : { text: t('Not yet, and nothing is lost. Read why, practise a little, and come back.'), pose: 'mind' };
});
const diploma = computed(
  () =>
    !!one.value?.subject &&
    whole(results.value, one.value.grade!, here.value ? instrument.value.id : undefined),
);
/** The one that comes after this */
const following = computed<Exam | null>(() => {
  const g = one.value?.grade;
  if (!g || his.value) return null;
  const s = subjects.value.find((y) => !passed(resultOf(idOf(y, g))));
  return s ? ofGrade(s, g) : g < 5 ? ofGrade(subjects.value[0], (g + 1) as Grade) : null;
});
/* ── The works that were played for a mark ── */
const FEW = 5,
  more = ref(false),
  works = computed(() => (more.value ? played.value : played.value.slice(0, FEW))),
  work = shallowRef<Played>();
</script>
<template>
  <CourseExam v-if="course && !course.part" :grade="course.grade" /><PlayingExam
    v-else-if="playing"
    :of="playing"
  />
  <Paper
    v-else-if="course?.part === 'writing' || course?.part === 'dictation'"
    :grade="course.grade"
    :part="course.part"
  />
  <div v-else ref="top" class="screen">
    <div class="mid ex">
      <header>
        <button
          class="btn round soft"
          :aria-label="t('Back')"
          @click="is === 'door' ? back() : (is = 'door')"
        >
          <Icon name="back" />
        </button>
        <h1>{{ one ? one.title : t('Exams') }}</h1>
        <span v-if="is === 'exam'" class="num cnt">{{ at + 1 }}/{{ list.length }}</span
        ><span v-else-if="is === 'practice' && score.of" class="num cnt">{{
          t('{0} of {1}', score.ok, score.of)
        }}</span>
      </header>

      <section v-if="!one && booked" class="pg">
        <template v-if="failed"
          ><p>{{ t('The course could not be brought. Is there a connection?') }}</p>
          <button class="btn main" @click="bring">{{ t('Try again') }}</button></template
        >
      </section>
      <template v-else-if="!one">
        <Teacher
          v-if="here"
          :text="
            t(
              'Here you can see what you already know, by grades, as in a conservatory. Practise as much as you like before each one.',
            )
          "
          :size="104"
        />
        <p v-else class="dim">
          {{
            t(
              'What you already know, by grades, as in a conservatory. Practise as much as you like before each one.',
            )
          }}
        </p>
        <section v-for="x in subjects" :key="x.id" class="panel sb">
          <h2>{{ t(x.name) }}</h2>
          <p class="dim">{{ t(x.says) }}</p>
          <div class="gr">
            <button
              v-for="n in GRADES"
              :key="n"
              class="press"
              :aria-label="[ofGrade(x, n).title, t(STATE[seal(idOf(x, n))])].filter(Boolean).join(', ')"
              @click="go({ exam: idOf(x, n) })"
            >
              <Seal :grade="n" :state="seal(idOf(x, n))" />
              <small v-if="GRADES.some((m) => resultOf(idOf(x, m)))" class="num">{{
                marks(idOf(x, n))
              }}</small>
            </button>
          </div>
        </section>
        <section v-if="trials.length" class="panel sb">
          <h2>{{ t('Playing') }}</h2>
          <p class="dim">
            {{ t('Scales, a study, a work and something at sight: what closes each course.') }}
          </p>
          <button v-for="u in trials" :key="u.id" class="row" @click="go({ exam: trialId(u) })">
            <Seal :grade="u.level" :state="seal(trialId(u))" /><span class="grow"
              ><b>{{ titled(u) }}</b
              ><small>{{ u.trial!.map((x) => x.title).join(' · ') }}</small></span
            ><span v-if="resultIn(u)" class="num dim">{{ marks(trialId(u)) }}</span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section v-if="theirs.length" class="panel sb">
          <h2>{{ here ? t('{0} asks', here.name) : t('Of this instrument') }}</h2>
          <button v-for="x in theirs" :key="x.id" class="row" @click="go({ exam: x.id })">
            <Seal :grade="x.grade ?? ''" :state="seal(x.id)" /><span class="grow"
              ><b>{{ x.title }}</b
              ><small>{{ x.says }}</small></span
            ><span class="num dim">{{ marks(x.id) }}</span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section class="panel sb">
          <h2>{{ t('Works') }}</h2>
          <p class="dim">
            {{
              t(
                'The best exam is a whole work. Play it with the microphone on and the guide off, at 80% of its speed or more, and it gets a mark out of ten.',
              )
            }}
          </p>
          <button v-for="x in works" :key="x.piece" class="row" @click="work = x">
            <span class="mk num" :class="{ ok: x.mark >= PASSED, top: x.mark >= TOP }">{{
              figure(x.mark)
            }}</span><span class="grow"
              ><b>{{ x.title }}</b
              ><small>{{ t(said(x.mark)) }} · {{ dated(x.at) }}</small></span
            ><Icon name="next" :size="20" />
          </button>
          <button v-if="played.length > FEW && !more" class="btn soft wd" @click="more = true">
            {{ t('See all') }}
          </button>
          <button class="btn soft wd" @click="tab('library')">
            <Icon name="library" />{{ t('Choose a work') }}
          </button>
        </section>
        <button class="btn soft wd" @click="go({ prizes: true })">
          <Icon name="progress" />{{ t('Medals and certificates') }}
        </button>
      </template>

      <template v-else-if="is === 'door'">
        <Teacher
          v-if="here || his"
          :text="door"
          :size="128"
          pose="hold"
          :head="his ? 'book' : undefined"
          stage
        />
        <p v-else class="lead">{{ door }}</p>
        <section class="panel in">
          <Seal :grade="one.grade ?? ''" :state="seal(one.id)" />
          <div class="grow">
            <p v-if="one.grade" class="kick">{{ t(LEVELS[one.grade]) }}</p>
            <p>{{ one.says }}{{ /[.!?]$/.test(one.says) ? '' : '.' }}</p>
          </div>
        </section>
        <div class="acts">
          <button class="btn main big" @click="begin('exam')">
            {{ one.topic ? t('Begin the test') : t('Begin the exam') }}</button><button
            v-if="!one.part"
            class="btn soft big"
            @click="begin('practice')"
          >
            {{ t('Practise') }}</button
          ><button v-if="passed(old) && !his" class="btn soft big" @click="paper = true">
            <Icon name="file" />{{ t('Your certificate') }}
          </button>
        </div>
      </template>

      <template v-else-if="is === 'end'">
        <Teacher
          v-if="here || his"
          :text="verdict.text"
          :size="128"
          :pose="verdict.pose"
          :head="his ? (pass ? 'arms' : 'book') : undefined"
          stage
        />
        <p v-else class="lead">{{ verdict.text }}</p>
        <section class="panel in mark" :class="{ pass }">
          <Seal
            :grade="one.grade ?? ''"
            :state="pass ? (ok === list.length ? 'honours' : 'passed') : 'tried'"
          />
          <strong class="num"
            >{{ ok }}<small>/{{ list.length }}</small></strong
          >
          <span class="grow">{{
            pass
              ? one.topic
                ? t('Topic settled')
                : one.part
                  ? t('Part passed')
                  : t('Exam passed')
              : t('{0} right answers are needed', enough(list.length))
          }}</span>
        </section>
        <div class="acts">
          <button v-if="pass && his" class="btn main big" @click="back()">
            {{ t('Go on') }}</button><button v-if="pass && !his" class="btn main big" @click="paper = true">
            <Icon name="file" />{{ t('Your certificate') }}</button
          ><button v-if="pass && following" class="btn soft big" @click="back()">
            {{ t('Another exam') }}</button
          ><button v-if="!pass && !one.part" class="btn main big" @click="begin('practice')">
            {{ t('Practise') }}</button
          ><button v-if="ok < list.length" class="btn soft big" @click="begin('exam')">
            {{ t('Take it again') }}
          </button>
        </div>
        <p v-if="first && diploma" class="lead dp">
          {{
            t(
              'And with this one you have all those of grade {0}: a diploma is waiting for you among your prizes.',
              one.grade,
            )
          }}
          <button class="btn soft" @click="go({ prizes: true })">{{ t('See it') }}</button>
        </p>
        <template v-if="wrong.length">
          <h2>{{ t('What got away') }}</h2>
          <section v-for="i in wrong" :key="i" class="panel">
            <Question :q="list[i]" :grade="one.grade ?? 3" :model-value="given[i]" shown />
          </section>
        </template>
      </template>

      <template v-else-if="q">
        <div v-if="is === 'exam'" class="bar" aria-hidden="true">
          <i v-for="(_, i) in list" :key="i" :class="{ ok: i <= at }" />
        </div>
        <Question
          :key="`${at}${q.topic}${score.of - +shown}`"
          :q="q"
          :grade="one.grade ?? 3"
          :shown="shown"
          :tries="is === 'exam' ? 2 : undefined"
          :model-value="given[at]"
          @update:model-value="answer"
        />
        <footer>
          <p v-if="shown" class="lead" :class="good(0) ? 'yes' : 'no'" role="status">
            {{ good(0) ? t('That is it!') : t('Not this time') }}
          </p>
          <button v-if="is === 'exam' && at" class="btn soft big" @click="at--">
            {{ t('Back') }}</button><button
            v-if="is === 'exam' || shown || q.kind !== 'pick'"
            class="btn main big"
            :disabled="!ready && !(is === 'practice' && shown)"
            @click="on"
          >
            {{
              is === 'practice' && !shown
                ? t('See if it is right')
                : is === 'exam' && at + 1 === list.length
                  ? t('Hand it in')
                  : t('Next')
            }}</button
          ><button v-if="is === 'exam' && !ready" class="btn soft big" @click="on">
            {{ t('I do not know') }}
          </button>
        </footer>
      </template>
      <p v-if="is === 'door' && one" class="dim">
        {{
          t(
            '{0} questions, {1} to pass. It can be taken as many times as you like, and it is never the same.',
            one.long,
            enough(one.long),
          )
        }}
      </p>
    </div>
    <CertificateSheet v-if="paper && one" :of="{ exam: one }" @close="paper = false" />
    <WorkMark v-if="work" :of="work" @close="work = undefined" />
  </div>
</template>
<style scoped>
.ex {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  flex: 1;
  font-size: clamp(22px, 4.5vw, 36px);
}
h2 {
  font-size: 22px;
}
.cnt {
  font-weight: 700;
  color: var(--gold);
  white-space: nowrap;
}
.sb .row {
  width: 100%;
  min-height: 64px;
  padding: 6px 0;
  text-align: left;
}
.row .se {
  flex: none;
  width: 48px;
  height: 48px;
}
.row b,
.row small {
  display: block;
}
.row small {
  color: var(--dim);
}
footer .lead {
  width: 100%;
  margin: 0;
}
.mk {
  display: grid;
  place-items: center;
  flex: none;
  width: 56px;
  height: 44px;
  border-radius: 14px;
  background: var(--card2);
  font: 800 21px var(--display);
}
.mk.ok {
  color: var(--leaf);
}
.mk.top {
  background: #e0ad45;
  color: #3d2706;
}
.sb .wd {
  margin-top: 12px;
}
.gr {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 6px;
  margin-top: 14px;
}
.gr button {
  display: grid;
  justify-items: center;
  gap: 2px;
  min-height: 60px;
}
.gr small {
  color: var(--dim);
  font-size: 14px;
}
.panel {
  margin: 0;
}
.lead {
  font-size: 20px;
  line-height: 1.4;
  text-align: center;
  text-wrap: balance;
}
.in {
  display: flex;
  align-items: center;
  gap: 18px;
}
.in .se {
  flex: none;
  width: 76px;
  height: 76px;
}
.kick {
  color: var(--gold);
  font-weight: 600;
  margin-bottom: 4px;
}
.mark strong {
  font: 800 52px/1 var(--display);
}
.mark small {
  font-size: 0.5em;
  color: var(--dim);
}
.mark span {
  font-weight: 600;
}
.mark.pass span {
  color: var(--leaf);
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn {
  flex: 1 1 200px;
}
.dp .btn {
  margin-left: 10px;
}
.yes {
  color: var(--leaf);
  font-weight: 700;
}
.no {
  color: var(--flame);
  font-weight: 700;
}
.wd {
  width: 100%;
}
.bar {
  display: flex;
  gap: 5px;
}
.bar i {
  flex: 1;
  height: 5px;
  border-radius: 3px;
  background: var(--card2);
}
.bar .ok {
  background: var(--amber);
}
footer {
  position: sticky;
  bottom: 0;
  z-index: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 12px 0 calc(16px + env(safe-area-inset-bottom));
  background: linear-gradient(transparent, var(--bg) 18px);
}
footer .btn {
  flex: 1;
}
footer .main:disabled {
  display: none;
}
</style>
