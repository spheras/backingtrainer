<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue';
import { Ear } from '../../audio/ear';
import { Breath, HeldNote, wanted } from '../../core/doing';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Count from './Count.vue';
import Todo from './Todo.vue';
import type { Hearing } from '../hearing';
/** A boat that sails while the sound holds; or the note itself, drawn while it sounds: how loud it goes, or how well in tune. Without a microphone,
 *  nobody has a hand left while they play: it counts to three, goes by itself for as long as the note has to last, and asks. Only without the
 *  instrument is a finger held on the screen while one blows. */
const p = defineProps<{ of: NonNullable<Page['blow']>; ear: Hearing }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const b = reactive(new Breath(p.of.seconds * 1000, p.of.times ?? 3)),
  held = ref(false),
  /** it has just got there, and rests before the next one */ rest = ref(false);
const seen = computed(() => !!p.of.shape || !!p.of.tuned),
  note = ref(new HeldNote(p.of.shape ?? null)),
  /** with both, a soft note that does not go down */ height = ref(new HeldNote(null)),
  /** what is asked for, and what is heard */ line = (v: [number, number][]) =>
    v
      .map(([x, y], i) => `${i ? 'L' : 'M'}${(16 + x * 368).toFixed(1)} ${(154 - y * 138).toFixed(1)}`)
      .join('');
const ask = computed(() =>
    line(Array.from({ length: 21 }, (_, i) => [i / 20, p.of.shape ? wanted(p.of.shape, i / 20) : 0.5])),
  ),
  got = computed(() => line(note.value.drawn));
const SAID = {
  low: () => t('In its place it is a little higher: yours was low.'),
  high: () => t('In its place it is a little lower: yours was high.'),
  waves: () =>
    t('It got there, but it went up and down. Look at the line: once more, with the air all equal.'),
  falls: () => t('It got there, but the end was softer than the beginning. Keep some air for the end.'),
  rises: () => t('It got there, but the end was louder than the beginning. Let the air out as it began.'),
  flat: () => t('It got there, but it was almost all the same. The difference has to be heard: more of it.'),
};
/* By oneself: with the hands on the instrument */
type Alone = 'ready' | 'count' | 'sail' | 'ask';
const alone = ref<Alone>('ready'),
  /** ms, of the count or of the note */ gone = ref(0),
  COUNT = 3000,
  far = computed(() => (alone.value === 'sail' || alone.value === 'ask' ? sailed.value : b.far)),
  sailed = computed(() => Math.min(1, gone.value / b.need));
function begin(to: Alone) {
  gone.value = 0;
  alone.value = to;
}
function sails(dt: number) {
  if (alone.value !== 'count' && alone.value !== 'sail') return;
  gone.value += dt;
  if (alone.value === 'count' && gone.value >= COUNT) begin('sail');
  else if (alone.value === 'sail' && gone.value >= b.need) alone.value = 'ask';
}
function lasted(yes: boolean) {
  begin('ready');
  if (yes) blown(true, b.need);
  else
    emit('say', t('Rest a moment, and take the air low down. It does not matter if it takes several days.'));
}
let frame = 0,
  last = 0,
  /** ms in another octave */ away = 0,
  wait = 0;
function blown(on: boolean, dt: number) {
  if (rest.value || !b.hear(on, dt)) return;
  rest.value = true;
  held.value = false;
  const first = seen.value && p.ear.on.value ? note.value.told : 'well',
    how = first === 'well' && p.of.tuned && p.ear.on.value ? height.value.told : first;
  if (how !== 'well') emit('say', SAID[how]());
  else if (seen.value && p.ear.on.value)
    emit('say', p.of.tuned ? t('In tune.') : t('That is how it goes: look at the line.'), true);
  else emit('say', b.done ? t('What a long breath!') : t('It got there! Breathe, and once more.'), true);
  if (b.done) return emit('done');
  wait = window.setTimeout(() => (rest.value = false), 1600);
}
function tick(now: number) {
  const dt = Math.min(60, now - last);
  if (p.of.air) blown(held.value, dt);
  else if (!p.ear.on.value) sails(dt);
  last = now;
  frame = requestAnimationFrame(tick);
}
onMounted(() => {
  frame = requestAnimationFrame(tick);
  if (p.of.air) return;
  p.ear.follow((m, _, dt, cents, db) => {
    // Any octave: what is trained is the air, unless it is the jump itself
    const { note: n, exact } = p.of,
      same = m !== null && (n === undefined || m % 12 === n % 12),
      well = same && (!exact || m === n);
    if (seen.value && well && !rest.value && !b.done) {
      if (!b.had) {
        note.value = new HeldNote(p.of.shape ?? null);
        height.value = new HeldNote(null);
      }
      height.value.add(b.far, cents);
      note.value.add(b.far, p.of.shape ? db : cents);
    }
    blown(well, dt);
    away = same && !well ? away + dt : 0;
    if (away > 700 && n !== undefined && !rest.value) {
      away = -4000; // once is enough for a while
      emit(
        'say',
        m! < n ? t('That is the same note, but the low one.') : t('That is the same note, but the high one.'),
      );
    }
  });
});
onBeforeUnmount(() => {
  cancelAnimationFrame(frame);
  clearTimeout(wait);
  p.ear.follow(null);
});
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        of.air
          ? t(
              'Without the instrument: hold a finger on the button while you blow, and lift it when your air is over. The boat has to get to the island.',
            )
          : of.shape
            ? t(
                'Play the note and hold it. The thick line is what is asked for, louder the higher it goes; the thin one is you. Without the microphone, touch the button, take your instrument, and play while the dot goes along.',
              )
            : of.tuned
              ? t(
                  'Play the note and hold it. The thick line is where it is in tune; the thin one is you: above it, too high; under it, too low. Without the microphone, touch the button, take your instrument, and play while the dot goes along.',
                )
              : t(
                  'Play the note and hold it: the boat goes on for as long as it sounds, and has to get to the island. Without the microphone, touch the button, take your instrument, and play while the boat goes.',
                )
      "
    />
    <Count :at="b.times" :of="b.of" />
    <div v-if="seen" class="seen" aria-hidden="true">
      <svg viewBox="0 0 400 170">
        <path :d="ask" class="wish" />
        <path v-if="ear.on.value" :d="got" class="mine" />
        <circle v-else :cx="16 + far * 368" cy="160" r="6" class="dot" />
      </svg>
    </div>
    <div v-else class="sea" :class="{ blows: b.had > 0 || alone === 'sail' }" aria-hidden="true">
      <svg viewBox="0 0 400 170">
        <rect width="400" height="170" fill="#bfe9ff" />
        <circle cx="52" cy="38" r="20" fill="#ffd25e" />
        <path d="M330 128q10-34 34-36t44 38z" fill="#f0d08a" />
        <path
          d="M366 96V56M366 58q-20-8-26 8M366 58q18-10 28 6M366 58q-4-16-20-14"
          fill="none"
          stroke="#2c8a57"
          stroke-width="6"
          stroke-linecap="round"
        />
        <g :style="{ transform: `translateX(${(rest ? 1 : far) * 262}px)` }" class="boat">
          <g class="bob">
            <path
              d="M44 108V46L78 98H48z"
              fill="#fff"
              stroke="#17324d"
              stroke-width="2.5"
              stroke-linejoin="round"
            />
            <path
              d="M40 104V60L18 98h22z"
              fill="#ff7a59"
              stroke="#17324d"
              stroke-width="2.5"
              stroke-linejoin="round"
            />
            <path
              d="M8 110h78l-13 24H22z"
              fill="#c9573a"
              stroke="#17324d"
              stroke-width="2.5"
              stroke-linejoin="round"
            />
          </g>
        </g>
        <path
          class="wv"
          d="M-40 132q10-9 20 0t20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0V190H-40z"
          fill="#3e9fd8"
        />
      </svg>
    </div>
    <p v-if="ear.error.value" role="alert" class="er">{{ ear.error.value }}</p>
    <p v-if="ear.on.value && !of.air" class="ls1" role="status">
      <Icon name="mic" />{{ t('Blow: I am listening') }}
    </p>
    <template v-else>
      <template v-if="!of.air">
        <div v-if="alone === 'ask'" class="acts" role="group">
          <button class="btn main" @click="lasted(true)">
            <Icon name="check" />{{ t('It lasted to the end') }}
          </button>
          <button class="btn soft" @click="lasted(false)">{{ t('Not yet') }}</button>
        </div>
        <button
          v-else
          class="pad"
          :class="{ held: alone === 'sail' }"
          :disabled="b.done"
          @click="begin(alone === 'ready' ? 'count' : 'ready')"
        >
          <span aria-live="polite">{{
            alone === 'count'
              ? Math.ceil((COUNT - gone) / 1000)
              : alone === 'sail'
                ? t('Now: play and hold it')
                : t('Touch here, and get ready to play')
          }}</span>
        </button>
      </template>
      <button
        v-else
        class="pad"
        :class="{ held }"
        :disabled="b.done"
        @pointerdown="held = true"
        @pointerup="held = false"
        @pointercancel="held = false"
        @pointerleave="held = false"
        @keydown.space.prevent="held = true"
        @keyup.space="held = false"
        @contextmenu.prevent
      >
        {{ t('Hold your finger here while you blow') }}
      </button>
      <button v-if="Ear.possible && !b.done && !of.air" class="btn soft mid1" @click="ear.start()">
        <Icon name="mic" />{{ t('Listen to me') }}
      </button>
    </template>
  </div>
</template>
<style scoped>
.sea {
  overflow: hidden;
}
svg {
  display: block;
}
.sea > svg {
  width: min(100%, 620px);
  height: auto;
  margin-inline: auto;
  border-radius: 24px;
}
.seen > svg {
  width: min(100%, 620px);
  height: auto;
  margin-inline: auto;
  border-radius: 24px;
  background: var(--card2);
}
.seen path {
  fill: none;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.wish {
  stroke: var(--line);
  stroke-width: 26;
}
.mine {
  stroke: var(--teal);
  stroke-width: 5;
}
.dot {
  fill: var(--teal);
}
.boat {
  transition: transform 0.12s linear;
}
.bob {
  animation: bob 2.6s ease-in-out infinite;
}
.wv {
  animation: wv 3s linear infinite;
}
@keyframes bob {
  50% {
    transform: translateY(5px);
  }
}
@keyframes wv {
  to {
    transform: translateX(-40px);
  }
}
@media (prefers-reduced-motion: reduce) {
  .bob,
  .wv {
    animation: none;
  }
}
.pad {
  min-height: 96px;
  padding: 12px 18px;
  border-radius: 28px;
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--line);
  touch-action: none;
  user-select: none;
  font: 700 20px/1.25 var(--display);
}
.held {
  background: var(--teal);
  color: #082019;
}
</style>
