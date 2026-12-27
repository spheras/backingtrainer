<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { told } from '../core/notes';
import { instrument, type Part, type Position } from '../core/teachers';
/** The instrument, with the fingers of a note on it. The drawing and the position come from the library of the teacher. */
const p = defineProps<{ of: Position }>();
const board = computed(() => instrument.value.board),
  r = (x: Part) => ((x.round ?? 0) * Math.min(x.at[2], x.at[3])) / 2,
  how = (x: Part) => (p.of.press.includes(x.id) ? 'on' : p.of.half?.includes(x.id) ? 'half' : ''),
  /** The part that is pressed, of one that is not wholly so: one side of a wide one, and the lower half of the others */
  half = ({ at: [l, t, w, h] }: Part) =>
    w > h * 1.3
      ? `M${l + w / 2} ${t}H${l + h / 2}a${h / 2} ${h / 2} 0 0 0 0 ${h}H${l + w / 2}Z`
      : `M${l} ${t + h / 2}h${w}a${w / 2} ${h / 2} 0 0 1 ${-w} 0Z`,
  hands = computed(() => told(p.of));
</script>
<template>
  <div v-if="board" class="fg" :class="{ tall: board.size[1] > board.size[0] }">
    <svg :viewBox="`0 0 ${board.size[0]} ${board.size[1]}`" aria-hidden="true">
      <defs>
        <linearGradient id="fg-body" x2="0" y2="1">
          <stop offset="0" class="b1" />
          <stop offset=".45" class="b2" />
          <stop offset="1" class="b3" />
        </linearGradient>
      </defs>
      <template v-for="x in board.parts" :key="x.id">
        <rect
          :x="x.at[0]"
          :y="x.at[1]"
          :width="x.at[2]"
          :height="x.at[3]"
          :rx="r(x)"
          :class="[x.look, x.hand, how(x)]"
        />
        <path v-if="how(x) === 'half'" :class="['fill', x.hand]" :d="half(x)" />
      </template>
    </svg>
    <div v-if="hands.length" class="hs1">
      <p v-for="h in hands" :key="h.hand" :class="h.hand">
        <b>{{ h.hand === 'left' ? t('Left hand') : t('Right hand') }}</b> <span>{{ h.says }}</span>
      </p>
    </div>
  </div>
</template>
<style scoped>
.fg {
  display: grid;
  gap: 6px;
}
svg {
  display: block;
  width: 100%;
  max-height: 46vh;
  margin-bottom: 6px;
}
.hs1 {
  display: grid;
  gap: 6px;
}
/* What is tall goes beside the words, and not on top of them */
.tall {
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: 18px;
  max-width: 420px;
  margin-inline: auto;
}
.tall svg {
  width: auto;
  height: min(38vh, 380px);
  margin: 0;
}
.tall .hs1 {
  gap: 18px;
}
.tall p {
  grid-template-columns: 1.1em 1fr;
}
.tall p span {
  grid-column: 2;
}
rect {
  transition: fill 0.2s;
}
.b1 {
  stop-color: #dfe7e6;
}
.b2 {
  stop-color: #9fb1b1;
}
.b3 {
  stop-color: #5b7072;
}
.body {
  fill: url(#fg-body);
}
.hole,
.key {
  fill: #17333a;
  stroke: #e8eeec;
  stroke-width: 3;
}
.white {
  fill: #f7f1e3;
  stroke: #8d8877;
  stroke-width: 2;
}
.black {
  fill: #1c2224;
}
.on,
.fill {
  fill: var(--amber);
}
.on.right,
.fill.right {
  fill: var(--coral);
}
p {
  display: grid;
  grid-template-columns: 1.1em auto 1fr;
  gap: 0 8px;
  align-items: baseline;
  font-size: 16px;
  line-height: 1.35;
}
p::before {
  content: '';
  align-self: center;
  width: 0.8em;
  height: 0.8em;
  border-radius: 50%;
  background: var(--amber);
}
p.right::before {
  background: var(--coral);
}
</style>
