<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { NOTES } from '../audio/pitch';
import { Ear } from '../audio/ear';
import type { Sung } from '../audio/voice';
import { Echo, ENOUGH, isHome, LONGEST, Notes, PACE, phrase, pool, SHORTEST, type Game } from '../core/echo';
import { t, tone } from '../core/i18n';
import { known, lessons, positionsOf } from '../core/notes';
import { saveTutor, tutorPrefs } from '../core/state';
import { instrument } from '../core/teachers';
import Icon from './Icon.vue';
import NoteCard from './NoteCard.vue';
import Sheet from './Sheet.vue';
import Teacher from './Teacher.vue';
import type { Hearing } from './hearing';
/** The games by ear (docs/design/by-ear.md): the teacher plays a little tune, and one gives it back, or answers it with another one. Without a
 *  microphone it is played all the same, and one says when it is done. */
const p = defineProps<{
  game: Game;
  ear: Hearing;
  /** only with these ones, and home is the first */ notes?: number[];
}>();
/** Milliseconds of silence that end an answer, those of a last note that is held, and those after which one is told where home is */
const REST = 750,
  HELD = 1300,
  AIR = 1800,
  /** the longest silence that is kept inside an answer, in seconds */ GAP = 0.6;

const hand = computed(() => {
  if (p.notes?.length) return { home: p.notes[0], notes: [...p.notes].sort((a, b) => a - b) };
  const of = instrument.value,
    first = lessons.value.find((l) => l.notes)?.notes,
    // Nobody has taught any note yet: five from a C on, which any beginner's book has
    five = [0, 2, 4, 5, 7].map((n) => n + Math.ceil(of.low / 12) * 12);
  return pool(known.value.size > 1 ? [...known.value] : (first ?? five));
});
/** One hand of notes for as long as the page is open: another one would be a new search */
const mine = ref(hand.value);
const name = (m: number) => tone(NOTES[(m + (instrument.value.transpose ?? 0)) % 12]);

type Turn = 'ready' | 'hers' | 'mine' | 'done';
const turn = ref<Turn>('ready'),
  long = ref(Math.max(SHORTEST, Math.min(LONGEST, tutorPrefs.value.echo ?? 3))),
  asked = ref<Sung[]>([]),
  /** which one sounds, while it is being played */ now = ref(-1),
  /** how many have come back */ got = ref(0),
  shown = ref(false),
  hint = ref(''),
  /** the answer: seconds, seconds, height */ reply = ref<Sung[]>([]),
  seen = ref<number | null>(null),
  spoken = ref('');
let heard = 0,
  clean = 0,
  echo: Echo | null = null,
  timers: number[] = [];
const hello = computed(() =>
  p.game === 'echo'
    ? t('I play, and you give it back. Look at nothing: listen. You may sing it first.')
    : t(
        'I ask with a little tune, and you answer with another one of yours. End on {0}, which is home.',
        name(mine.value.home),
      ),
);

const sec = (l: Sung[], from = 0): Sung[] =>
  l.map(([q, d, m]) => [from + (q * 60) / PACE, (d * 60) / PACE, m]);
function still() {
  timers.forEach(clearTimeout);
  timers = [];
  now.value = -1;
}
const after = (ms: number, f: () => void) => timers.push(window.setTimeout(f, Math.max(0, ms)));
/** Plays them, and lights each one in its moment. -> whether it got to the end */
async function play(l: Sung[]): Promise<boolean> {
  still();
  const at = await p.ear.sing(l).catch(() => null);
  if (!at) return false;
  l.forEach(([q], i) => after(at[0] + q * 1000 - performance.now(), () => (now.value = i)));
  return new Promise((ok) =>
    after(at[1] - performance.now(), () => {
      now.value = -1;
      ok(true);
    }),
  );
}
function fresh() {
  asked.value = phrase(
    mine.value,
    p.game === 'answer' ? Math.min(5, long.value) : long.value,
    p.game === 'answer',
  );
  heard = 0;
  shown.value = false;
  void ask();
}
async function ask() {
  heard++;
  turn.value = 'hers';
  hint.value = '';
  spoken.value = '';
  got.value = 0;
  reply.value = [];
  await play(sec(asked.value));
  if (turn.value !== 'hers') return;
  echo = new Echo(asked.value.map((n) => n[2]));
  turn.value = 'mine';
}
function size(by: number) {
  long.value = Math.max(SHORTEST, Math.min(LONGEST, long.value + by));
  clean = 0;
  void saveTutor({ echo: long.value });
  if (turn.value !== 'ready') fresh();
}

/* ── What comes back ── */
const notes = new Notes((midi, at, held) => {
  if (turn.value !== 'mine') return;
  if (p.game === 'answer') {
    if (held) return;
    const l = reply.value,
      z = l[l.length - 1],
      silent = z ? at / 1000 - z[0] - z[1] : 0;
    if (z && silent > GAP) began += (silent - GAP) * 1000;
    if (!z) began = at;
    if (l.length < 24) reply.value = [...l, [(at - began) / 1000, 0.15, midi]];
    hint.value = '';
    return;
  }
  const strays = echo!.strays;
  echo!.hear(midi, held);
  got.value = echo!.at;
  if (echo!.strays > strays)
    hint.value =
      echo!.off > 0
        ? echo!.off > 2
          ? t('Higher')
          : t('A little higher')
        : echo!.off < -2
          ? t('Lower')
          : t('A little lower');
  else if (!held) hint.value = '';
  if (echo!.done) well();
});
let began = 0,
  quiet = 0;
p.ear.follow((midi, at, dt) => {
  if (seen.value !== null) return;
  notes.hear(midi, at, dt);
  if (p.game !== 'answer' || turn.value !== 'mine' || !reply.value.length) return;
  const l = reply.value,
    z = l[l.length - 1];
  if (notes.now === z[2]) {
    quiet = 0;
    z[1] = Math.max(z[1], (at - began) / 1000 - z[0]);
  } else if (midi === null) quiet += dt;
  if (l.length < ENOUGH) return;
  if (isHome(z[2], mine.value)) {
    if (quiet > REST || (!quiet && z[1] * 1000 > HELD)) well();
  } else if (quiet > AIR) hint.value = t('It is still up in the air. Home is {0}.', name(mine.value.home));
});

function well() {
  still();
  turn.value = 'done';
  hint.value = '';
  if (p.game === 'answer') {
    spoken.value = reply.value.length
      ? t('It has come home: it sounds finished. Listen to us both!')
      : t('Nice. Shall I ask you another one?');
    return;
  }
  const alone = !shown.value && heard < 3,
    first = alone && !(p.ear.on.value && echo?.strays);
  got.value = asked.value.length;
  clean = first ? clean + 1 : 0;
  if (clean > 1 && long.value < LONGEST) {
    clean = 0;
    long.value++;
    void saveTutor({ echo: long.value });
    spoken.value = t('Twice in a row! The next one is a little longer.');
  } else
    spoken.value = first
      ? t('Just like mine!')
      : alone
        ? t('You looked for it, and you found it!')
        : t('That is it. Shall we try another one?');
}
/** The question and its answer, one after the other */
function both() {
  const q = sec(asked.value),
    end = q[q.length - 1][0] + q[q.length - 1][1];
  void play([...q, ...reply.value.map(([a, d, m]): Sung => [end + 0.1 + a, d, m])]);
}
async function listen() {
  await p.ear.start();
}
function card(m: number) {
  seen.value = m;
}
function shut() {
  seen.value = null;
  p.ear.wait(null);
}
onBeforeUnmount(() => {
  still();
  p.ear.follow(null);
});

/* ── How it is drawn: each note as wide as it is long, and as high as it sounds once it is known ── */
interface Bead {
  d: number;
  h: number;
  name: string;
  on: boolean;
  lit: boolean;
}
const span = computed(() => {
  const l = [...mine.value.notes, ...reply.value.map((n) => n[2])];
  return [Math.min(...l), Math.max(...l)];
});
const bead = ([, d, m]: Sung, open: boolean, on: boolean, lit: boolean): Bead => {
  const [lo, hi] = span.value;
  return { d, h: open ? (m - lo) / Math.max(1, hi - lo) : 0.5, name: open ? name(m) : '', on, lit };
};
const theirs = computed(() =>
  asked.value.map((n, i) =>
    bead(n, shown.value || (p.game === 'echo' && i < got.value), i < got.value, now.value === i),
  ),
);
const ours = computed(() =>
  reply.value.map((n, i) => bead(n, true, true, now.value === asked.value.length + i)),
);
const says = computed(() => {
  if (turn.value === 'hers') return t('Listen…');
  if (turn.value !== 'mine') return '';
  if (hint.value) return hint.value;
  if (p.game === 'answer')
    return p.ear.on.value ? t('Your turn: I am listening to your answer') : t('Your turn: play your answer');
  return p.ear.on.value ? t('Your turn: I am listening') : t('Your turn: play it');
});
</script>
<template>
  <div class="be">
    <Teacher
      :text="spoken || hello"
      :size="112"
      :pose="turn === 'hers' ? 'play' : turn === 'done' ? 'clap' : turn === 'mine' ? 'mind' : 'hold'"
    />
    <section class="panel">
      <p class="lb">{{ t('With these notes') }}</p>
      <div class="nts">
        <button
          v-for="n in mine.notes"
          :key="n"
          class="nt"
          :class="{ home: n === mine.home }"
          :aria-label="n === mine.home ? t('{0}, home', name(n)) : name(n)"
          @click="card(n)"
        >
          <svg v-if="n === mine.home" viewBox="0 0 24 24" aria-hidden="true">
            <path d="M4 11.5 12 4l8 7.5M6.5 10v9.5h11V10" /></svg
          >{{ name(n) }}
        </button>
      </div>
      <p v-if="says" class="hear" role="status">
        <Icon :name="turn === 'hers' ? 'volume' : ear.on.value ? 'mic' : 'music'" :size="22" />{{ says }}
      </p>
      <div v-if="asked.length" class="row1" :class="{ flat: game === 'answer' && !shown }" aria-hidden="true">
        <span
          v-for="(b, i) in theirs"
          :key="i"
          :class="{ on: b.on, lit: b.lit }"
          :style="{ flexGrow: b.d, '--h': b.h }"
          ><i>{{ b.name }}</i></span
        >
      </div>
      <div v-if="game === 'answer' && ours.length" class="row1 mine" aria-hidden="true">
        <span
          v-for="(b, i) in ours"
          :key="i"
          :class="{ on: b.on, lit: b.lit }"
          :style="{ flexGrow: Math.max(0.2, b.d), '--h': b.h }"
          ><i>{{ b.name }}</i></span
        >
      </div>
      <p v-if="ear.error.value" role="alert" class="er">{{ ear.error.value }}</p>
      <div class="acts">
        <button v-if="turn === 'ready'" class="btn main big" @click="fresh">
          <Icon name="play" :size="26" />{{ t('Begin') }}
        </button>
        <template v-else-if="turn === 'done'">
          <button class="btn main big" @click="fresh">
            {{ game === 'echo' ? t('Another echo') : t('Another question') }}
          </button>
          <button v-if="ours.length" class="btn soft" @click="both">
            <Icon name="volume" />{{ t('Hear us both') }}
          </button>
          <button v-else class="btn soft" @click="play(sec(asked))">
            <Icon name="volume" />{{ t('Hear it again') }}
          </button>
        </template>
        <template v-else>
          <button v-if="turn === 'mine' && !ear.on.value" class="btn main big" @click="well">
            {{ game === 'echo' ? t('It came out') : t('That is my answer') }}
          </button>
          <button class="btn soft" :disabled="turn === 'hers'" @click="ask">
            <Icon name="volume" />{{ t('Hear it again') }}
          </button>
          <button class="btn soft" :disabled="turn === 'hers' || shown" @click="shown = true">
            {{ t('Show me') }}
          </button>
          <button v-if="ear.on.value" class="btn soft" :disabled="turn === 'hers'" @click="fresh">
            {{ t('Another one') }}
          </button>
        </template>
        <button v-if="Ear.possible && !ear.on.value" class="btn soft" @click="listen">
          <Icon name="mic" />{{ t('Listen to me') }}
        </button>
      </div>
      <div v-if="game === 'echo'" class="len">
        <button
          class="btn round soft"
          :aria-label="t('Shorter')"
          :disabled="long <= SHORTEST"
          @click="size(-1)"
        >
          <Icon name="minus" /></button
        ><span class="num">{{ t('{0} notes', long) }}</span
        ><button
          class="btn round soft"
          :aria-label="t('Longer')"
          :disabled="long >= LONGEST"
          @click="size(1)"
        >
          <Icon name="plus" />
        </button>
      </div>
    </section>
    <Sheet v-if="seen !== null" :title="name(seen)" @close="shut">
      <NoteCard v-if="positionsOf(seen).length" :midi="seen" :ear="ear" />
      <button v-else class="btn soft" @click="ear.sound(seen)">
        <Icon name="volume" />{{ t('Hear it') }}
      </button>
    </Sheet>
  </div>
</template>
<style scoped>
.be {
  display: grid;
  gap: 16px;
}
.panel {
  display: grid;
  gap: 16px;
  margin: 0;
}
.lb {
  color: var(--dim);
  text-align: center;
}
.nts,
.acts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
}
.nts {
  margin-top: -8px;
  flex-wrap: nowrap;
  gap: 7px;
}
.nt {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  flex: 1 1 auto;
  min-width: 44px;
  max-width: 96px;
  min-height: 48px;
  padding: 0 4px;
  border-radius: 16px;
  box-shadow: inset 0 0 0 1.5px var(--line);
  font: 700 20px/1 var(--display);
}
.nt svg {
  width: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2.4;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.home {
  color: var(--amber);
}
.row1 {
  display: flex;
  gap: 5px;
  height: 104px;
  padding: 4px 0;
}
.flat {
  --rise: 0px;
  height: 44px;
}
.row1 span {
  position: relative;
  flex: 1 1 0;
  min-width: 0;
}
.row1 i {
  position: absolute;
  left: 0;
  right: 0;
  bottom: calc(var(--h) * var(--rise, 60px));
  height: 36px;
  display: grid;
  place-items: center;
  overflow: hidden;
  border-radius: 18px;
  background: var(--card2);
  font: 700 16px/1 var(--display);
  font-style: normal;
  transition:
    bottom 0.35s var(--ease),
    background-color 0.2s;
}
.row1 .on i {
  background: var(--amber);
  color: var(--on);
}
.mine .on i {
  background: var(--teal);
  color: var(--bg);
}
.row1 .lit i {
  box-shadow: 0 0 0 3px var(--ink);
}
@media (prefers-reduced-motion: reduce) {
  .row1 i {
    transition: none;
  }
}
.hear {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 52px;
  padding: 8px 14px;
  border-radius: 18px;
  background: var(--bg2);
  font-weight: 600;
}
.er {
  color: #ffc4b3;
}
.big {
  flex: 1 1 100%;
}
.len {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
}
.len span {
  min-width: 90px;
  text-align: center;
  font-weight: 600;
}
</style>
