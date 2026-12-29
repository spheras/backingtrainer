<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { NOTES } from '../../audio/pitch';
import { t, tone } from '../../core/i18n';
import type { Hands, Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import { CLEF } from '../glyphs';
import { useTool } from '../tool';
import { tones } from '../tones';
import Count from './Count.vue';
import Find from './Find.vue';
import Signed from './Signed.vue';
/** A note is said, and one puts it on the stave with a finger. On the keyboard it is the other way round: it is read there, and touched. */
const p = defineProps<{ of: NonNullable<Page['place']>; hands?: Hands }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const LETTERS = 'CDEFGAB',
  WHITE = [0, 2, 4, 5, 7, 9, 11],
  /** the highest line is F5; from A5, over it, to C4, with its little line */ TOP = 40,
  LOW = 28,
  STEP = 14;
const tool = useTool(),
  key = tones(),
  up = tool.value.instrument.transpose ?? 0,
  want = (p.of.notes ?? []).map((n) => n + up),
  step = (m: number) => LETTERS.indexOf(NOTES[m % 12][0]) + 7 * (Math.floor(m / 12) - 1),
  midi = (s: number) => WHITE[s % 7] + 12 * (Math.floor(s / 7) + 1),
  name = (m: number) => tone(NOTES[m % 12]);
const at = ref(0),
  /** the line in the middle, unless it is what is asked for: it would be done already */
  start = () => (want[at.value] !== undefined && step(want[at.value]) % 7 === 34 % 7 ? 32 : 34),
  here = ref(start()),
  won = ref(false),
  told = ref(false),
  y = (s: number) => 40 + (TOP - s) * STEP,
  lines = [30, 32, 34, 36, 38].map(y),
  ledger = computed(() => (here.value <= LOW ? y(28) : here.value >= TOP ? y(40) : null));
const svg = ref<SVGSVGElement>();
let down = false,
  wait = 0;
function move(e: PointerEvent, begin = false) {
  if (begin) down = true;
  if (!down || won.value) return;
  const m = svg.value?.getScreenCTM();
  if (!m) return;
  const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
  set(Math.round(TOP - (q.y - 40) / STEP));
}
function set(s: number) {
  const x = Math.max(LOW, Math.min(TOP, s));
  if (x === here.value) return;
  here.value = x;
  void key.touch(midi(x) - up);
}
function put() {
  if (won.value || at.value >= want.length) return;
  const w = want[at.value];
  // Any of its places is right, unless it is said: the question is which note it is
  const other = here.value % 7 !== step(w) % 7;
  if (other || (p.of.exact && here.value !== step(w))) {
    told.value = true;
    if (!other)
      return emit(
        'say',
        here.value < step(w)
          ? t('That is its name, but this one is higher: look for it further up.')
          : t('That is its name, but this one is lower: look for it further down.'),
      );
    if (p.of.secret)
      return emit('say', t('That is {0}, and it is not the one. Count again.', name(midi(here.value))));
    return emit('say', t('There lives {0}. Look for {1}.', name(midi(here.value)), name(w)));
  }
  won.value = true;
  emit('say', t('That is it!'), true);
  void key.touch(midi(here.value) - up);
  wait = window.setTimeout(() => {
    at.value++;
    won.value = told.value = false;
    here.value = start();
    if (at.value >= want.length) emit('done');
    else emit('say', '');
  }, 1100);
}
onBeforeUnmount(() => clearTimeout(wait));
</script>
<template>
  <Signed
    v-if="of.names"
    :names="of.names"
    :fifths="of.key"
    :secret="of.secret"
    :exact="of.exact"
    @done="emit('done')"
    @say="(x, w) => emit('say', x, w)"
  />
  <Find
    v-else-if="of.on === 'keys'"
    :of="{ notes: of.notes, hidden: true }"
    :hands="hands"
    read
    @done="emit('done')"
    @say="(x, w) => emit('say', x, w)"
  />
  <div v-else class="dg">
    <div class="top1">
      <Count :at="at" :of="want.length" />
      <p v-if="at < want.length" class="asked">
        <b>{{ of.secret ? '?' : name(want[at]) }}</b>
      </p>
    </div>
    <div class="pp">
      <svg
        ref="svg"
        viewBox="0 0 420 250"
        role="slider"
        tabindex="0"
        :aria-label="t('Its place on the stave')"
        :aria-valuenow="here"
        :aria-valuetext="String(here - 29)"
        @pointerdown="move($event, true)"
        @pointermove="move"
        @pointerup="down = false"
        @pointercancel="down = false"
        @keydown.up.prevent="set(here + 1)"
        @keydown.down.prevent="set(here - 1)"
        @keydown.enter="put"
      >
        <path v-for="l in lines" :key="l" :d="`M10 ${l}H410`" class="ln1" />
        <path :d="CLEF" :transform="`translate(24 ${y(32)}) scale(.112 -.112)`" fill="#1b1a17" />
        <path v-if="ledger" :d="`M210 ${ledger}H290`" class="ln1" />
        <!-- where it is, for whoever has gone wrong once -->
        <circle
          v-if="told && !won"
          cx="340"
          :cy="y(want[at] === undefined ? 34 : 28 + (step(want[at]) % 7) + (step(want[at]) % 7 < 2 ? 7 : 0))"
          r="9"
          class="hint"
        />
        <g :class="['nt', { won }]">
          <path
            :d="here < 34 ? `M267 ${y(here) - 3}V${y(here) - 88}` : `M233 ${y(here) + 3}V${y(here) + 88}`"
          />
          <ellipse cx="250" :cy="y(here)" rx="18.5" ry="13" :transform="`rotate(-20 250 ${y(here)})`" />
        </g>
      </svg>
    </div>
    <div class="acts">
      <button class="btn round soft" :aria-label="t('One place up')" @click="set(here + 1)">
        <Icon name="up" />
      </button>
      <button class="btn main" :disabled="won || at >= want.length" @click="put">{{ t('Here') }}</button>
      <button class="btn round soft" :aria-label="t('One place down')" @click="set(here - 1)">
        <Icon name="down" />
      </button>
    </div>
  </div>
</template>
<style scoped>
.pp {
  border-radius: 22px;
  background: #fbf5e6;
}
svg {
  display: block;
}
.pp svg {
  width: 100%;
  max-height: 44vh;
  touch-action: none;
  cursor: pointer;
}
.ln1 {
  stroke: #1b1a17;
  stroke-width: 2.4;
}
.nt {
  fill: #d8481f;
}
.nt path {
  stroke: #d8481f;
  stroke-width: 3.4;
}
.nt.won {
  fill: #1d7f6d;
}
.nt.won path {
  stroke: #1d7f6d;
}
.hint {
  fill: #ffb02e;
}
</style>
