<script setup lang="ts">
import { computed } from 'vue';
import { t, tone } from '../../core/i18n';
import { NOTES } from '../../audio/pitch';
import { GLYPHS } from '../ribbon/glyphs';
import { FAIR, tint, type Known } from './stage';
/** The notes that have been held, on a staff, and how much each one leans: which ones of an instrument are always sharp, and which ones flat */
const p = defineProps<{ notes: Known[]; /** the one that sounds now */ now?: number }>();
defineEmits<{ hear: [midi: number] }>();
const GAP = 9,
  WIDE = 62;
const all = computed(() =>
  p.notes.map((n) => {
    const name = NOTES[n.midi % 12],
      step = Math.floor(n.midi / 12 - 1) * 7 + 'CDEFGAB'.indexOf(name[0]) - 30, // 0: the lowest line
      c = Math.round(n.cents);
    return {
      ...n,
      c,
      name,
      step,
      sign: name[1] === '♯' ? 'sharp' : name[1] ? 'flat' : '',
      ledgers: Array.from(
        { length: step < -1 ? Math.floor(-step / 2) : step > 9 ? Math.floor((step - 8) / 2) : 0 },
        (_, i) => (step < 0 ? -2 * (i + 1) : 10 + 2 * i),
      ),
      color: tint(n.cents),
      ok: Math.abs(n.cents) < FAIR,
    };
  }),
);
/** The highest and the lowest, with room for how they lean */
const top = computed(() => Math.max(10, ...all.value.map((n) => n.step)) * (GAP / 2) + 40),
  low = computed(() => Math.min(-2, ...all.value.map((n) => n.step)) * (GAP / 2) - 40),
  tall = computed(() => top.value - low.value),
  y = (step: number) => top.value - (step * GAP) / 2;
/** Up to 34 px for 40 cents */
const lean = (c: number) => Math.max(-34, Math.min(34, c * 0.85));
</script>
<template>
  <div class="staff" :style="{ '--tall': `${tall}px` }">
    <svg class="lines" :height="tall" aria-hidden="true">
      <line v-for="i in 5" :key="i" x1="0" x2="100%" :y1="y(i * 2 - 2)" :y2="y(i * 2 - 2)" />
      <path :d="GLYPHS.clef" :transform="`translate(8 ${y(2)}) scale(${GAP / 250} ${-GAP / 250})`" />
    </svg>
    <ul>
      <li v-for="n in all" :key="n.midi">
        <button
          :class="{ now: n.midi === now }"
          :aria-label="
            n.ok
              ? t('{0}: in tune. Hear it', tone(n.name) + ' ' + (Math.floor(n.midi / 12) - 1))
              : t(
                  n.c > 0 ? '{0}: {1} cents sharp. Hear it' : '{0}: {1} cents flat. Hear it',
                  tone(n.name) + ' ' + (Math.floor(n.midi / 12) - 1),
                  Math.abs(n.c),
                )
          "
          @click="$emit('hear', n.midi)"
        >
          <svg :width="WIDE" :height="tall" aria-hidden="true">
            <line v-for="l in n.ledgers" :key="l" class="led" x1="17" x2="45" :y1="y(l)" :y2="y(l)" />
            <path
              v-if="n.sign"
              class="ink"
              :d="GLYPHS[n.sign as 'sharp' | 'flat']"
              :transform="`translate(9 ${y(n.step)}) scale(${GAP / 250} ${-GAP / 250})`"
            />
            <template v-if="!n.ok">
              <line
                x1="31"
                x2="31"
                :y1="y(n.step)"
                :y2="y(n.step) - lean(n.c)"
                :stroke="n.color"
                stroke-width="5"
                stroke-linecap="round"
              />
              <path
                :d="`M23 ${y(n.step) - lean(n.c)}h16l-8 ${n.c > 0 ? -10 : 10}z`"
                :fill="n.color"
                stroke-linejoin="round"
              />
            </template>
            <circle v-else cx="31" :cy="y(n.step)" r="12" :fill="n.color" opacity=".25" />
            <path
              :d="GLYPHS.black"
              :fill="n.color"
              :transform="`translate(25 ${y(n.step)}) scale(${GAP / 230} ${-GAP / 230})`"
            />
          </svg>
          <b>{{ tone(n.name) }}</b>
          <small class="num">{{ n.ok ? '✓' : (n.c > 0 ? '+' : '−') + Math.abs(n.c) }}</small>
        </button>
      </li>
    </ul>
  </div>
</template>
<style scoped>
.staff {
  position: relative;
  overflow-x: auto;
  padding-left: 40px;
}
.lines {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  min-width: 100%;
  overflow: visible;
}
.lines line,
.led {
  stroke: var(--ink);
  opacity: 0.4;
}
.lines path,
.ink {
  fill: var(--ink);
}
.lines path {
  opacity: 0.75;
}
ul {
  position: relative;
  display: flex;
  margin: 0;
  padding: 0;
  list-style: none;
}
button {
  display: grid;
  justify-items: center;
  width: 62px;
  padding: 0 0 6px;
  border: 0;
  border-radius: 14px;
  background: none;
  color: inherit;
}
button.now {
  background: #ffffff14;
}
small {
  color: var(--dim);
}
</style>
