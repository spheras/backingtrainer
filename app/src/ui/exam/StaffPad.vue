<script setup lang="ts">
import { computed, ref } from 'vue';
import { HIGH, LOW, nameAt, placeOf } from '../../core/exam/course';
import { t, tone } from '../../core/i18n';
import { nameOf, parse, signature, spell } from '../../core/snippet';
import Icon from '../Icon.vue';
import { CLEF, FLAT, SHARP } from '../glyphs';
/** A stave to write on. Each note has its column: it is touched where the note goes, or moved with the buttons, and the sign is put in front of it. */
const p = defineProps<{
  /** as they sound: “F#4”, with the signature or with a sign */ modelValue: (string | null)[];
  fifths: number;
  /** the first ones are there already */ fixed?: number;
  /** there are sharps and flats to be written */ signs?: boolean;
  /** what is written over each column */ over?: string[];
  /** it has been handed in: which ones are right */ each?: boolean[];
}>();
const emit = defineEmits<{ 'update:modelValue': [(string | null)[]] }>();
const NATURAL = 'M0 0V-62L8 -65V-22L34 -30V32L26 35V-8Z M8 -10V18L26 12V-16Z',
  narrow = matchMedia('(max-width: 520px)').matches,
  STEP = 14,
  TOP = 62,
  COLUMN = 64,
  y = (place: number) => TOP + (HIGH - place) * STEP,
  TALL = y(LOW) + 40,
  lines = [30, 32, 34, 36, 38].map(y),
  /** where the signs of the signature go */ ORDER =
    p.fifths > 0 ? [38, 35, 39, 36, 33, 37, 34] : [34, 37, 33, 36, 32, 35, 31],
  own = ORDER.slice(0, Math.abs(p.fifths)),
  left = 98 + own.length * 17,
  /** on a phone, a long one goes in two rows */ per =
    narrow && p.modelValue.length > 6 ? Math.ceil(p.modelValue.length / 2) : p.modelValue.length,
  rows = Array.from({ length: Math.ceil(p.modelValue.length / per) }, (_, i) => i * per),
  WIDE = left + per * COLUMN + 12;
const at = ref(p.fixed ?? 0),
  notes = computed(() => p.modelValue.map((n) => (n === null ? null : parse(n)))),
  now = computed(() => notes.value[at.value]);
/** The sign that has to be seen before a note, given the signature */
const shown = (i: number) => {
  const n = notes.value[i];
  return !n || n.alter === signature(p.fifths, n.step) ? null : n.alter;
};
function put(i: number, place: number, alter?: number) {
  if (p.each || i < (p.fixed ?? 0) || i >= p.modelValue.length) return;
  const x = Math.max(LOW, Math.min(HIGH, place)),
    old = notes.value[i],
    sign = alter ?? (old && shown(i) !== null ? old.alter : signature(p.fifths, x % 7));
  emit(
    'update:modelValue',
    p.modelValue.map((n, k) => (k === i ? spell(nameAt(x, sign)) : n)),
  );
}
let down = -1;
function touch(e: PointerEvent, row: number, begin = false) {
  const box = (e.currentTarget as SVGSVGElement).getScreenCTM();
  if (!box || (!begin && down < 0)) return;
  const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(box.inverse()),
    i = begin ? row + Math.max(0, Math.min(per - 1, Math.floor((q.x - left) / COLUMN))) : down;
  if (i < (p.fixed ?? 0) || i >= p.modelValue.length || p.each) return;
  down = at.value = i;
  put(i, Math.round(HIGH - (q.y - TOP) / STEP));
}
const move = (d: number) => put(at.value, now.value ? placeOf(now.value) + d : 34);
/** The same sign again takes it away */
function sign(alter: number) {
  const n = now.value;
  if (n) put(at.value, placeOf(n), shown(at.value) === alter ? signature(p.fifths, n.step) : alter);
}
const step = (d: number) =>
  (at.value = Math.max(p.fixed ?? 0, Math.min(p.modelValue.length - 1, at.value + d)));
const SIGNS = [
  [-1, '♭', 'flat'],
  [0, '♮', 'natural'],
  [1, '♯', 'sharp'],
] as const;
</script>
<template>
  <div class="sp">
    <div v-for="row in rows" :key="row" class="paper">
      <svg
        :viewBox="`0 0 ${WIDE} ${TALL}`"
        role="group"
        :aria-label="t('The stave where you write')"
        @pointerdown="touch($event, row, true)"
        @pointermove="touch($event, row)"
        @pointerup="down = -1"
        @pointercancel="down = -1"
      >
        <template v-for="i in per" :key="i">
          <rect
            v-if="!each && row + i - 1 === at"
            :x="left + (i - 1) * COLUMN + 3"
            y="4"
            :width="COLUMN - 6"
            :height="TALL - 8"
            rx="10"
            class="now"
          />
          <text v-if="over?.[row + i - 1]" :x="left + (i - 0.5) * COLUMN" y="28" class="nm">
            {{ over[row + i - 1] }}
          </text>
        </template>
        <path v-for="l in lines" :key="l" :d="`M8 ${l}H${WIDE - 8}`" class="ln" />
        <path :d="CLEF" :transform="`translate(18 ${y(32)}) scale(.112 -.112)`" />
        <path
          v-for="(s, i) in own"
          :key="s"
          :d="fifths > 0 ? SHARP : FLAT"
          :transform="`translate(${92 + i * 17} ${y(s)}) scale(.11 -.11)`"
        />
        <template v-for="i in per" :key="`n${i}`">
          <g
            v-if="notes[row + i - 1]"
            :class="{
              ok: each?.[row + i - 1],
              no: each && !each[row + i - 1],
              fixed: row + i <= (fixed ?? 0),
            }"
            :transform="`translate(${left + (i - 0.5) * COLUMN + 6} ${y(placeOf(notes[row + i - 1]!))})`"
          >
            <path
              v-if="placeOf(notes[row + i - 1]!) <= LOW || placeOf(notes[row + i - 1]!) >= HIGH"
              d="M-26 0H26"
              class="ln"
            />
            <path :d="placeOf(notes[row + i - 1]!) < 34 ? 'M15 -3V-84' : 'M-15 3V84'" class="stem" />
            <ellipse rx="17" ry="12" transform="rotate(-20)" />
            <path
              v-if="shown(row + i - 1) !== null"
              :d="shown(row + i - 1) === 0 ? NATURAL : shown(row + i - 1)! > 0 ? SHARP : FLAT"
              :transform="
                shown(row + i - 1) === 0
                  ? 'translate(-42 14) scale(.52 .52)'
                  : 'translate(-42 0) scale(.11 -.11)'
              "
              :fill-rule="shown(row + i - 1) === 0 ? 'evenodd' : undefined"
            />
          </g>
        </template>
      </svg>
    </div>
    <template v-if="!each">
      <p class="say" role="status">
        {{ now ? '' : t('Touch the stave where the note goes') }}
      </p>
      <div class="acts">
        <button class="btn round soft" :aria-label="t('The note before')" @click="step(-1)">
          <Icon name="back" />
        </button>
        <button class="btn round soft" :aria-label="t('One place down')" @click="move(-1)">
          <Icon name="down" />
        </button>
        <template v-if="signs"
          ><button
            v-for="[a, s, n] in SIGNS"
            :key="a"
            class="btn round soft sg"
            :aria-label="t(n)"
            :aria-pressed="!!now && shown(at) === a"
            :disabled="!now"
            @click="sign(a)"
          >
            {{ s }}
          </button></template
        >
        <button class="btn round soft" :aria-label="t('One place up')" @click="move(1)">
          <Icon name="up" />
        </button>
        <button class="btn round soft" :aria-label="t('The next note')" @click="step(1)">
          <Icon name="next" />
        </button>
      </div>
    </template>
    <p v-else class="say">{{ modelValue.map((n) => (n ? tone(nameOf(parse(n))) : '–')).join(' · ') }}</p>
  </div>
</template>
<style scoped>
.sp {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 10px;
}
.paper {
  padding: 6px;
  border-radius: 18px;
  background: #fbf5e6;
}
svg {
  display: block;
}
.paper svg {
  width: 100%;
  max-width: 720px;
  margin: 0 auto;
  fill: #1b1a17;
  cursor: pointer;
  touch-action: none;
}
.ln {
  stroke: #1b1a17;
  stroke-width: 1.8;
}
.stem {
  stroke: #1b1a17;
  stroke-width: 3;
}
.now {
  fill: #e0a43c33;
}
.nm {
  font: 800 23px var(--display);
  text-anchor: middle;
}
.fixed {
  opacity: 0.55;
}
.ok {
  fill: #0d7a5f;
}
.ok .stem {
  stroke: #0d7a5f;
}
.no {
  fill: #c03a2b;
}
.no .stem {
  stroke: #c03a2b;
}
.say {
  min-height: 1.4em;
  text-align: center;
  color: var(--dim);
}
.acts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}
.sg {
  font-size: 26px;
}
/* The seven of them in one row, also on a phone */
@media (max-width: 420px) {
  .acts {
    flex-wrap: nowrap;
    gap: 4px;
  }
  .acts .btn {
    flex: 1 1 40px;
    width: auto;
    min-width: 40px;
    min-height: 48px;
    padding: 0;
  }
}
</style>
