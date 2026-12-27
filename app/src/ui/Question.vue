<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { soundOf, type Given, type Grade, type Question } from '../core/exam';
import { touch, type Held } from '../core/fingers';
import { finger, kind, positionsOf } from '../core/notes';
import { instrument, look, teacherId } from '../core/teachers';
import { tappedWell, type Tapped } from '../core/rhythm';
import Board from './Board.vue';
import Icon from './Icon.vue';
import Music from './Music.vue';
import StaffNote from './StaffNote.vue';
import TapPad from './TapPad.vue';
import { player } from './player';
/** One question of an exam. While it is open, what is answered can be changed; once it is `shown`, the right answer is seen. */
const p = defineProps<{
  q: Question;
  grade: Grade;
  shown?: boolean;
  /** how many times a rhythm may be tapped */ tries?: number;
}>();
const given = defineModel<Given>({ required: true });
const play = player(),
  sounding = ref(false);
let turn = 0;
async function hear() {
  const h = p.q.heard ?? (p.shown ? p.q.after : undefined) ?? (p.q.rhythm && soundOf(p.q.rhythm, p.grade));
  if (!h) return;
  const mine = ++turn;
  sounding.value = true;
  const at = await play.play(h).catch(() => null);
  if (at) await new Promise((ok) => setTimeout(ok, at.to - performance.now() + 200));
  if (mine === turn) sounding.value = false;
}
let first = 0;
onMounted(() => {
  if (p.q.heard && !p.shown) first = window.setTimeout(() => void hear(), 500);
});
onBeforeUnmount(() => clearTimeout(first));
watch(
  () => p.shown,
  (x) => x && !p.q.heard && play.stop(),
);

function pick(i: number) {
  if (!p.shown) given.value = { pick: i };
}
/** The numbers of the keyboard, for whoever has one */
function key(e: KeyboardEvent) {
  const i = +e.key - 1;
  if (e.ctrlKey || e.metaKey || e.altKey || !(i in p.q.options)) return;
  pick(i);
}
onMounted(() => window.addEventListener('keydown', key));
onBeforeUnmount(() => window.removeEventListener('keydown', key));

const all = computed(() =>
    (instrument.value.positions ?? []).filter((x) => !x.kind || x.kind === kind.value),
  ),
  answer = computed(() => (p.q.midi === undefined ? undefined : positionsOf(p.q.midi)[0]));
const held = computed<Held>(() => given.value.held ?? { press: [], half: [] });
function press(id: string) {
  if (!p.shown) given.value = { held: touch(held.value, id, all.value) };
}

const most = computed(() => p.tries ?? Infinity),
  tapped = computed(() => given.value.taps);
/** Of several tries, the best one */
function done(x: Tapped) {
  const old = given.value.taps,
    better = !old || x.ok - x.extra >= old.ok - old.extra;
  given.value = { taps: better ? x : old, tries: (given.value.tries ?? 0) + 1 };
}
const drawing = computed(() => p.q.picture && look(teacherId.value, p.q.picture));
const pictures = computed(() => p.q.options.some((o) => o.music)),
  /** short answers fit two in a row */ short = computed(() =>
    p.q.options.every((o) => !o.music && (o.text ?? '').length < 22),
  );
const state = (i: number) =>
  p.shown ? (i === p.q.right ? 'ok' : i === given.value.pick ? 'ko' : 'off') : '';
</script>
<template>
  <section class="qu">
    <h2>{{ q.ask }}</h2>
    <Music
      v-if="q.music"
      :of="q.music"
      :size="q.kind === 'tap' ? 40 : 52"
      :each="shown ? tapped?.each : undefined"
    />
    <img v-if="drawing" class="dr" :src="drawing" alt="" />
    <button v-if="q.heard" class="btn soft hear" :aria-pressed="sounding" @click="hear">
      <Icon name="volume" />{{ t('Hear it again') }}
    </button>
    <template v-if="q.kind === 'tap' && q.rhythm">
      <TapPad
        v-if="!shown"
        :of="q.rhythm"
        :grade="grade"
        :play="play"
        :over="(given.tries ?? 0) >= most"
        :quiet="most < Infinity"
        @done="done"
      />
      <p v-if="tapped" class="said" role="status">
        {{ t('{0} of {1} in their place', tapped.ok, tapped.of)
        }}{{ tapped.extra ? ` · ${t('{0} too many', tapped.extra)}` : ''
        }}<template v-if="!shown && !tappedWell(tapped) && (given.tries ?? 0) < most">
          · {{ t('Try it once more') }}</template
        >
      </p>
      <button v-if="shown || most === Infinity" class="btn soft hear" @click="hear">
        <Icon name="volume" />{{ t('Hear how it goes') }}
      </button>
    </template>
    <template v-else-if="q.kind === 'press'">
      <div class="note">
        <StaffNote :midi="q.midi! + (instrument.transpose ?? 0)" /><b v-if="grade < 3 || shown">{{
          q.name
        }}</b>
      </div>
      <Board :press="held.press" :half="held.half" :touch="!shown" :call="finger" @tap="press" />
      <template v-if="shown && answer"
        ><p class="said">{{ t('This is how it is:') }}</p>
        <Board :press="answer.press" :half="answer.half"
      /></template>
    </template>
    <Board v-else-if="q.kind === 'place' && answer" :press="answer.press" :half="answer.half" />
    <div
      v-if="q.options.length"
      class="ops"
      :class="{ short, pictures, four: pictures && q.options.length === 4 }"
    >
      <button
        v-for="(o, i) in q.options"
        :key="i"
        class="op"
        :class="state(i)"
        :aria-pressed="given.pick === i"
        :aria-label="o.music ? t('Answer {0}', i + 1) : undefined"
        :disabled="shown"
        @click="pick(i)"
      >
        <Music v-if="o.music" :of="o.music" :size="pictures && q.options.length < 4 ? 44 : 40" /><span
          v-else
          >{{ o.text }}</span
        ><Icon v-if="state(i) === 'ok' || state(i) === 'ko'" :name="state(i) === 'ok' ? 'check' : 'close'" />
      </button>
    </div>
    <button v-if="shown && q.after" class="btn soft hear" :aria-pressed="sounding" @click="hear">
      <Icon name="volume" />{{ t('Hear how it goes') }}
    </button>
    <p v-if="shown && q.why" class="why">{{ q.why }}</p>
  </section>
</template>
<style scoped>
.qu {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
  justify-items: stretch;
}
h2 {
  font-size: clamp(22px, 4.4vw, 30px);
  line-height: 1.2;
  text-wrap: balance;
}
.dr {
  justify-self: center;
  max-width: 100%;
  max-height: 34vh;
  border-radius: 20px;
}
.hear {
  justify-self: center;
}
.note {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  font: 800 clamp(40px, 11vmin, 62px)/1 var(--display);
}
.note :deep(.sn) {
  height: 112px;
}
.said {
  text-align: center;
  font-weight: 600;
}
.ops {
  display: grid;
  gap: 10px;
}
.ops.short {
  grid-template-columns: 1fr 1fr;
}
.op {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 60px;
  padding: 10px 16px;
  border-radius: 20px;
  background: var(--card);
  box-shadow: inset 0 0 0 2px var(--line);
  font-size: 18px;
  font-weight: 600;
  line-height: 1.3;
  text-align: center;
}
.op > .mu {
  flex: 1;
  min-width: 0;
}
.pictures .op {
  padding: 8px;
}
.ops.four {
  grid-template-columns: 1fr 1fr;
}
.op[aria-pressed='true'] {
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--amber);
}
.op:disabled {
  opacity: 1;
}
.op.ok {
  box-shadow: inset 0 0 0 3px var(--teal);
}
.op.ko {
  box-shadow: inset 0 0 0 3px var(--coral);
}
.op.ok > svg {
  color: var(--leaf);
}
.op.ko > svg {
  color: var(--flame);
}
.op.off {
  opacity: 0.45;
}
.why {
  padding: 14px 18px;
  border-radius: 18px;
  background: var(--card2);
  line-height: 1.45;
}
.qu :deep(.tall svg) {
  width: auto;
  height: min(480px, 46vh);
  max-width: 100%;
  margin-inline: auto;
}
</style>
