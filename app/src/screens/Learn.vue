<script setup lang="ts">
import { POSITIONS } from '../core/exam/positions';
import { idOf } from '../core/honours';
import { computed, onBeforeUnmount, ref, watch } from 'vue';
import { NOTES } from '../audio/pitch';
import { t, tone } from '../core/i18n';
import type { Game } from '../core/echo';
import { back, go, route, swap } from '../core/nav';
import { doingOf } from '../core/doing';
import { isKeyboard } from '../core/hands';
import { finish, kinds, known, learnt, lessons, ordered, positionsOf, range } from '../core/notes';
import { pitch, teaching } from '../core/teacher';
import { nextItem, start } from '../core/agenda';
import { openBook, wanting, type Chapter } from '../core/theory';
import { kids, tutorPrefs } from '../core/state';
import { dress, instrument, openPages, stepsOf, teacher, type Page as Step } from '../core/teachers';
import ByEar from '../ui/ByEar.vue';
import Explorer from '../ui/Explorer.vue';
import Games from '../ui/Games.vue';
import Icon from '../ui/Icon.vue';
import Kinds from '../ui/Kinds.vue';
import LessonPage from '../ui/LessonPage.vue';
import Needs from '../ui/Needs.vue';
import NoteCard from '../ui/NoteCard.vue';
import Teacher from '../ui/Teacher.vue';
import { hearing } from '../ui/hearing';
import { walk } from '../ui/walk';
import '../ui/lesson.css';
/** The instrument itself: a lesson, one page after another, or, with no lesson asked for, the map of all its notes (docs/design/notes.md) */
const ear = hearing();
const lesson = computed(() => lessons.value.find((l) => l.id === route.learn)),
  who = teacher.value;
if (who) void dress(who.id);

/* ── The lesson ── */
type Page =
  | { is: 'needs'; of: Chapter[] }
  | { is: 'kind' }
  | { is: 'step'; of: Step }
  | { is: 'note'; midi: number }
  | { is: 'ask' }
  | { is: 'game'; game: Game; notes?: number[] }
  | { is: 'end' };
/** What theory it takes for granted and is not known yet: it is said before beginning, and not in the middle */
let asked: Chapter[] = [];
const ready = ref(false),
  failed = ref(false);
function bring() {
  failed.value = false;
  if (who && lesson.value) openPages(who.id, lesson.value).catch(() => (failed.value = true));
}
bring();
void openBook()
  .catch(() => {})
  .then(() => {
    asked = wanting(lesson.value?.needs);
    ready.value = true;
  });
/** Which of the instruments that look alike one has: asked once, before the first note */
const unsure = kinds.value.length > 0 && !tutorPrefs.value.kind;
const pages = computed<Page[]>(() => {
  const l = lesson.value,
    steps = l && stepsOf(l);
  if (!l || !steps || (l.needs && !ready.value)) return [];
  const notes = (l.notes ?? []).filter((n) => positionsOf(n).length);
  return [
    ...(asked.length ? [{ is: 'needs' as const, of: asked }] : []),
    ...(unsure && l.notes ? [{ is: 'kind' as const }] : []),
    ...steps.map((s) => ({ is: 'step' as const, of: s })),
    ...notes.map((midi) => ({ is: 'note' as const, midi })),
    ...(notes.length ? [{ is: 'ask' as const }] : []),
    ...(l.game ? [{ is: 'game' as const, game: l.game.is, notes: l.game.notes }] : []),
    { is: 'end' as const },
  ];
});
let wait = 0;
const at = ref(0),
  page = computed(() => pages.value[at.value]);
const top = ref<HTMLElement>();
const way = walk(
    () => lesson.value?.id,
    () => pages.value.map((x) => (x.is === 'step' ? x.of : undefined)),
    at,
  ),
  { from, part } = way;
/** The hands on the notes of this lesson: on a keyboard, only if it says where they rest */
const resting = computed(
  () => lesson.value?.hands ?? (isKeyboard(instrument.value.board?.parts ?? []) ? undefined : true),
);
/* Whether what is done in a page is finished. Nobody is kept in: one can always go on. */
const did = ref(false),
  doing = computed(() => (page.value?.is === 'step' ? doingOf(page.value.of) : undefined)),
  /** there is something left to do here */ left = computed(
    () => !!doing.value && doing.value !== 'show' && !did.value,
  );
watch(at, () => {
  did.value = false;
  clearTimeout(wait);
  top.value?.scrollTo(0, 0);
});

/* Without looking: the new notes, among those of before, each one twice and never two alike in a row */
const quiz = ref<number[]>([]),
  turn = ref(0),
  right = ref(false);
watch(
  () => page.value?.is,
  (is) => {
    if (is === 'end' && lesson.value) void finish(lesson.value.id);
    if (is !== 'ask') return;
    const fresh = lesson.value!.notes!.filter((n) => positionsOf(n).length),
      old = [...known.value].filter((n) => !fresh.includes(n)).sort(() => Math.random() - 0.5);
    let l = [...fresh, ...fresh, ...old.slice(0, Math.max(1, 6 - fresh.length * 2))];
    for (let i = 0; i < 60; i++) {
      l = l.sort(() => Math.random() - 0.5);
      if (l.every((n, k) => n !== l[k - 1])) break;
    }
    quiz.value = l;
    turn.value = 0;
    right.value = false;
  },
);
function on() {
  clearTimeout(wait);
  right.value = false;
  if (turn.value + 1 < quiz.value.length) turn.value++;
  else at.value++;
}
function got() {
  right.value = true;
  wait = window.setTimeout(on, 900);
}
onBeforeUnmount(() => clearTimeout(wait));
/** The one that follows, if it is of the same unit */
const following = computed(() => {
  if (kids.value) return undefined; // the class says what comes next
  const u = teacher.value?.course.find((x) => x.lessons?.includes(route.learn!)),
    l = u?.lessons ?? [];
  return lessons.value.find((x) => x.id === l[l.indexOf(route.learn!) + 1]);
});

/** In class it is the class that goes on */
const then = computed(() => (teaching.value && !kids.value && route.lesson ? nextItem.value : null));
/* ── The map ── */
/** The note that the instrument shows: one that is known, to begin with */
const seen = ref<number | null>(
  [...known.value].sort((a, b) => a - b)[0] ??
    ordered.value.find((l) => l.notes)?.notes![0] ??
    range.value[0] ??
    null,
);
const hands = ref<HTMLElement>();
function see(n: number) {
  seen.value = n;
  hands.value?.scrollIntoView({ block: 'start', behavior: 'smooth' });
}
const name = (midi: number) => tone(NOTES[(midi + (instrument.value.transpose ?? 0)) % 12]);
const octave = (midi: number) => Math.floor((midi + (instrument.value.transpose ?? 0)) / 12) - 1;
/** By octaves, as they are written: from C to B */
const rows = computed(() => {
  const m = new Map<number, number[]>();
  for (const n of range.value) {
    const o = octave(n);
    m.set(o, [...(m.get(o) ?? []), n]);
  }
  return [...m.values()];
});
function openLesson(id: string) {
  void swap({ learn: id });
}
</script>
<template>
  <div ref="top" class="screen">
    <div class="mid ln">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ lesson ? lesson.title : instrument.title }}</h1>
      </header>
      <template v-if="lesson && page">
        <div class="bar" aria-hidden="true">
          <i v-for="(_, i) in pages" :key="i" :class="{ ok: i <= at }" />
        </div>
        <h2 v-if="part && page.is === 'step'" class="part">
          <small>{{ part.n }}/{{ part.of }}</small> {{ part.says }}
        </h2>
        <section v-if="page.is === 'needs'" class="pg">
          <Teacher
            :text="
              t(
                'This lesson is built on something that Maestro Tutti explains. If you know it already, tick it and let us go on. If not, go to him first: here I take it for granted.',
              )
            "
            pose="hold"
          />
          <div class="panel"><Needs :of="page.of" /></div>
        </section>
        <section v-else-if="page.is === 'kind'" class="pg"><Kinds /></section>
        <LessonPage
          v-else-if="page.is === 'step'"
          :key="at"
          :page="page.of"
          :n="at"
          :hands="lesson.hands"
          :ear="ear"
          @done="did = true"
          @leap="way.leap"
        />
        <section v-else-if="page.is === 'note'" :key="page.midi" class="pg">
          <NoteCard :midi="page.midi" :ear="ear" :hands="resting" />
        </section>
        <section v-else-if="page.is === 'ask'" class="pg">
          <p class="kick">{{ t('Without looking: {0} of {1}', turn + 1, quiz.length) }}</p>
          <NoteCard :key="turn" :midi="quiz[turn]" :ear="ear" :hands="resting" hidden @got="got" />
        </section>
        <section v-else-if="page.is === 'game'" class="pg">
          <ByEar :game="page.game" :notes="page.notes" :ear="ear" />
        </section>
        <section v-else class="pg">
          <Teacher
            :text="
              lesson.notes
                ? t('Now these notes are yours. You will find them in what comes next.')
                : t('That is all. Come back to this lesson whenever you like.')
            "
            pose="clap"
            stage
          />
        </section>
        <footer :class="{ col: page.is === 'end' }">
          <button v-if="from !== null" class="btn main big" @click="way.back()">
            {{ t('Back to the question') }}
          </button>
          <button v-if="at && page.is !== 'end' && from === null" class="btn soft" @click="at--">
            {{ t('Back') }}
          </button>
          <template v-if="page.is === 'ask'"
            ><button class="btn main" @click="on">
              {{ right || ear.on.value ? t('Next') : t('It came out') }}
            </button></template
          ><template v-else-if="page.is === 'end' && then"
            ><button class="btn main big" @click="start(then, true)">
              {{ t('Go on with the class: {0}', then.title) }}</button
            ><button class="btn soft" @click="back()">{{ t('Back to class') }}</button></template
          ><template v-else-if="page.is === 'end'"
            ><button
              v-if="following && !learnt(following)"
              class="btn main big"
              @click="openLesson(following.id)"
            >
              {{ t('Next: {0}', following.title) }}</button
            ><button
              class="btn big"
              :class="following && !learnt(following) ? 'soft' : 'main'"
              @click="back()"
            >
              {{ kids ? t('Go on') : t('Finish') }}
            </button></template
          ><button v-else-if="from === null" class="btn big" :class="left ? 'soft' : 'main'" @click="at++">
            {{ left ? t('Skip it') : t('Next') }}
          </button>
        </footer>
      </template>
      <section v-else-if="lesson" class="pg">
        <template v-if="failed"
          ><p>{{ t('The lesson could not be brought. Is there a connection?') }}</p>
          <button class="btn main" @click="bring">{{ t('Try again') }}</button></template
        >
      </section>
      <template v-else>
        <div v-if="range.length" ref="hands" class="hands">
          <Explorer v-model="seen" :ear="ear" @lesson="openLesson" />
        </div>
        <Kinds v-if="kinds.length" />
        <section v-if="rows.length" class="panel">
          <h2>{{ t('The notes') }}</h2>
          <p class="dim">
            {{ t('You know {0} of {1}. Touch one to see where the fingers go.', known.size, range.length) }}
          </p>
          <div v-for="(l, i) in rows" :key="i" class="oct">
            <button
              v-for="n in l"
              :key="n"
              :class="{ ok: known.has(n) }"
              :aria-label="`${pitch(n)}${known.has(n) ? ', ' + t('you know it') : ''}`"
              :aria-current="n === seen || undefined"
              @click="see(n)"
            >
              {{ name(n) }}<sub>{{ octave(n) }}</sub>
            </button>
          </div>
        </section>
        <section v-if="range.length > 1" class="panel ls">
          <button class="row" @click="go({ exam: idOf(POSITIONS, 1) })">
            <Icon name="pencil" :size="22" /><span class="grow"
              ><b>{{ t('Do you know the positions?') }}</b
              ><small>{{ t('Practise them without looking, or take the exam') }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </section>
        <section class="panel ls">
          <h2>{{ t('Games') }}</h2>
          <Games answer />
        </section>
        <section v-if="lessons.length" class="panel ls">
          <h2>{{ t('Lessons') }}</h2>
          <button v-for="l in ordered" :key="l.id" class="row" @click="openLesson(l.id)">
            <Icon :name="learnt(l) ? 'check' : 'music'" :size="22" :class="{ ok: learnt(l) }" /><span
              class="grow"
              ><b>{{ l.title }}</b
              ><small v-if="l.notes">{{ l.notes.map(name).join(' · ') }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </section>
      </template>
    </div>
  </div>
</template>
<style scoped>
.panel h2 {
  font-size: 22px;
}
.kick {
  color: var(--gold);
  font-weight: 600;
  text-align: center;
}
.wd {
  width: 100%;
  height: auto;
  min-height: 52px;
  margin-top: 18px;
  padding-block: 10px;
  white-space: normal;
}
sub {
  font-size: 0.68em;
  font-weight: 500;
  opacity: 0.7;
}
.oct {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(58px, 1fr));
  gap: 8px;
  margin-top: 14px;
}
.oct button {
  min-height: 48px;
  border-radius: 14px;
  box-shadow: inset 0 0 0 1.5px var(--line);
  font-weight: 700;
}
.oct [aria-current] {
  outline: 3px solid var(--teal);
  outline-offset: 2px;
}
.hands {
  scroll-margin-top: 12px;
}
.oct .ok {
  background: var(--amber);
  color: var(--bg);
  box-shadow: none;
}
.ls .row {
  width: 100%;
  min-height: 56px;
  text-align: left;
}
.ls small {
  display: block;
  color: var(--dim);
}
.ls svg.ok {
  color: var(--leaf);
}
</style>
