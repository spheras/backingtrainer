<script setup lang="ts">
import { computed, ref } from 'vue';
import { LEVELS } from '../../core/dance';
import { times, TOP, towards, type How, type News } from '../../core/hero';
import { t } from '../../core/i18n';
import type { Spot } from './road';
/** What is won, over the road: how each note was, beside it; the row and what it multiplies by; and what deserves a cheer. Nothing here can be touched. */
const p = defineProps<{
  streak: number;
  top: number;
  /** with one lane all the notes come by the middle: what is said goes at its sides, and covers none */
  single: boolean;
}>();
const SAID: Record<How, string> = {
  perfect: 'Spot on!',
  good: 'Good!',
  early: 'A little early',
  late: 'A little late',
};
const words = ref<(Spot & { id: number; text: string; how: How | 'whole'; points: number })[]>([]),
  cheer = ref<{ id: number; big: string; small: string }>(),
  many = computed(() => times(p.streak)),
  /** the ring around it, to the next one */ round = computed(() => towards(p.streak)),
  /** the row that has just been lost */ broken = ref(0);
let id = 0,
  until = 0;
function word(at: Spot, how: How | 'whole', points: number) {
  words.value = [
    // Two in the same place could not be read
    ...words.value.filter((w) => w.x !== at.x || (w.how === 'whole') !== (how === 'whole')).slice(-5),
    { id: ++id, ...at, how, points, text: t(how === 'whole' ? 'Held to the end!' : SAID[how]) },
  ];
}
function place(w: Spot & { how: How | 'whole' }) {
  if (!p.single) return { left: `${w.x}px`, top: `${w.y}px` };
  const free = w.x - w.r * 1.15 - 8;
  return {
    [w.how === 'whole' ? 'right' : 'left']: `calc(100% - ${free}px)`,
    maxWidth: `${free}px`,
    top: `${w.y}px`,
  };
}
function say(big: string, small: string) {
  cheer.value = { id: ++id, big, small };
  until = performance.now() + 1700;
}
/** `at`: where a lane is tapped */
function tell(n: News, at: (lane: number) => Spot) {
  if (n.is === 'whole') {
    // Over what is said of the next one, which may be in the same lane
    const s = at(n.gem.lane);
    word(p.single ? s : { ...s, y: s.y - 46 }, 'whole', n.points);
  } else if (n.is === 'phrase') say(t('The whole phrase!'), `+${n.points}`);
  else if (n.is === 'level')
    say(t('Level {0}', n.level), t(n.level > LEVELS.length ? 'Faster and faster' : 'It gets harder'));
  else
    say(
      `×${n.times}`,
      n.times === TOP ? t('Everything is worth four times as much') : t('{0} in a row', n.row),
    );
}
function lost(streak: number) {
  if (streak >= 5) broken.value = ++id;
}
/** Each picture: what was said goes away */
function move() {
  if (cheer.value && performance.now() > until) cheer.value = undefined;
}
const gone = (i: number) => (words.value = words.value.filter((w) => w.id !== i));
defineExpose({ word, tell, lost, move });
</script>
<template>
  <div class="ta" aria-hidden="true">
    <div
      v-if="streak > 1"
      :key="`b${broken}`"
      class="co"
      :class="{ top: many === TOP }"
      :style="{ top: `${top + 12}px` }"
    >
      <svg viewBox="0 0 80 80">
        <circle cx="40" cy="40" r="35" class="bk" />
        <circle
          cx="40"
          cy="40"
          r="35"
          class="ar"
          pathLength="100"
          :stroke-dasharray="`${round * 100} 100`"
          transform="rotate(-90 40 40)"
        />
      </svg>
      <b :key="streak" class="num">{{ streak }}</b>
      <span :key="`x${many}`" class="num">×{{ many }}</span>
    </div>
    <Transition name="ch"
      ><p v-if="cheer" :key="cheer.id" class="ch" :style="{ top: `${top + 14}px` }">
        <b class="num">{{ cheer.big }}</b><small class="num">{{ cheer.small }}</small>
      </p></Transition
    >
    <p
      v-for="w in words"
      :key="w.id"
      class="wo"
      :class="[w.how, { side: single }]"
      :style="place(w)"
      @animationend.self="gone(w.id)"
    >
      <b>{{ w.text }}</b><small class="num">+{{ w.points }}</small>
    </p>
  </div>
</template>
<style scoped>
.ta {
  position: absolute;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  color: #fff8e6;
}
/* The row: a medal, with its ring that fills up to the next multiplication */
.co {
  position: absolute;
  left: calc(12px + var(--sl));
  width: clamp(64px, 11vh, 88px);
  aspect-ratio: 1;
  display: grid;
  place-content: center;
  justify-items: center;
  border-radius: 50%;
  background: radial-gradient(circle at 40% 30%, #24323f, #0a1218 75%);
  box-shadow:
    0 6px 18px #000a,
    inset 0 0 0 1px #ffffff1f;
  animation: come 0.25s var(--ease);
}
.co svg {
  position: absolute;
  inset: 0;
}
circle {
  fill: none;
  stroke-width: 6;
}
.bk {
  stroke: #ffffff1c;
}
.ar {
  stroke: #ffc45c;
  stroke-linecap: round;
  transition: stroke-dasharray 0.2s;
}
.co b {
  font: 800 clamp(23px, 4vh, 32px)/1 var(--display);
  color: #ffe2a6;
  animation: beat 0.16s;
}
.co span {
  margin-top: 2px;
  font: 800 15px/1.2 var(--display);
  color: #ffc45c;
  animation: bump 0.45s var(--ease);
}
.co.top {
  background: radial-gradient(circle at 40% 28%, #ffe6a8, #d9902c 58%, #8a4d10);
}
.co.top b,
.co.top span {
  color: #2b1503;
}
.co.top .ar {
  stroke: #fff2cd;
}
/* Beside the note */
.wo {
  position: absolute;
  margin: 0;
  display: grid;
  justify-items: center;
  width: max-content;
  text-align: center;
  text-shadow:
    0 2px 6px #000d,
    0 0 2px #000;
  animation: rise 0.75s cubic-bezier(0.2, 0.8, 0.3, 1) forwards;
}
.wo b {
  font: 800 clamp(16px, 2.6vh, 22px)/1.1 var(--display);
}
.wo small {
  font-weight: 700;
  font-size: 15px;
}
.side {
  animation-name: beside;
}
.perfect b,
.whole b {
  color: #ffd777;
}
.whole b {
  font-size: clamp(18px, 3vh, 26px);
}
.early b,
.late b {
  color: #cfe0ea;
  font-size: 15px;
}
.ch {
  position: absolute;
  /* beside the medal, and in the middle */
  left: calc(clamp(64px, 11vh, 88px) + 20px + var(--sl));
  right: calc(clamp(64px, 11vh, 88px) + 20px + var(--sr));
  margin: 0;
  text-align: center;
  text-shadow: 0 3px 14px #000d;
}
.ch b,
.ch small {
  display: block;
}
.ch b {
  font: 800 clamp(26px, min(7vh, 7.4vw), 58px)/1.05 var(--display);
  color: #ffd777;
}
.ch small {
  font: 700 18px var(--display);
}
.ch-enter-active {
  transition:
    transform 0.4s cubic-bezier(0.2, 1.7, 0.4, 1),
    opacity 0.2s;
}
.ch-leave-active {
  transition:
    transform 0.35s,
    opacity 0.35s;
}
.ch-enter-from {
  transform: scale(0.5);
  opacity: 0;
}
.ch-leave-to {
  transform: translateY(-14px);
  opacity: 0;
}
@keyframes rise {
  from {
    transform: translate(-50%, -110%) scale(0.7);
    opacity: 0;
  }
  18% {
    transform: translate(-50%, -165%) scale(1.06);
    opacity: 1;
  }
  60% {
    opacity: 1;
  }
  to {
    transform: translate(-50%, -235%);
    opacity: 0;
  }
}
@keyframes beside {
  from {
    transform: translateY(-20%) scale(0.7);
    opacity: 0;
  }
  18% {
    transform: translateY(-60%) scale(1.06);
    opacity: 1;
  }
  60% {
    opacity: 1;
  }
  to {
    transform: translateY(-110%);
    opacity: 0;
  }
}
@keyframes come {
  from {
    transform: scale(0.6);
    opacity: 0;
  }
}
@keyframes bump {
  from {
    transform: scale(1.7);
  }
}
@keyframes beat {
  50% {
    transform: scale(1.25);
  }
}
@media (prefers-reduced-motion: reduce) {
  .co,
  .co b,
  .co span {
    animation: none;
  }
}
</style>
