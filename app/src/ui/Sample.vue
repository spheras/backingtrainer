<script setup lang="ts">
import { computed } from 'vue';
import { settings } from '../core/state';
import { channels, colours, inkOf, pageStyle, paperOf, toneOf } from '../fx/looks';
/** A piece of score with the look that is being chosen */
const page = computed(() => paperOf(settings.paper)),
  cols = computed(() => colours(settings.hue, page.value));
const NOTES = [0, 1, 2, 3, 4, 5, 6].map((i) => ({ x: 46 + i * 44, y: 62 - i * 5, up: i < 6 }));
</script>
<template>
  <div
    class="sm"
    :style="{
      ...pageStyle(page),
      '--tone': toneOf(settings.tone),
      '--tone-rgb': channels(toneOf(settings.tone)),
      '--lit': inkOf(settings.tone, page),
    }"
    aria-hidden="true"
  >
    <div v-if="!['none', 'frame', 'measure'].includes(settings.cursor)" class="cu" :class="settings.cursor">
      <i v-if="settings.tail" />
    </div>
    <svg
      viewBox="0 0 356 92"
      preserveAspectRatio="xMidYMid meet"
      :class="{ lit: settings.lit && settings.hue === 'none' }"
    >
      <rect v-if="settings.cursor === 'frame'" class="fr" x="32" y="4" width="28" height="68" rx="6" />
      <g v-if="settings.cursor === 'measure'" class="br">
        <rect x="8" y="12" width="168" height="40" />
        <rect x="176" y="12" width="172" height="40" />
      </g>
      <path v-if="settings.cursor === 'measure'" d="M176 12V52M348 12V52" stroke="currentColor" />
      <path v-for="y in [12, 22, 32, 42, 52]" :key="y" :d="`M8 ${y}H348`" stroke="currentColor" />
      <g
        v-for="(n, i) in NOTES"
        :key="i"
        class="n"
        :style="settings.hue === 'none' ? { animationDelay: i * 0.8 + 's' } : { color: cols[i] }"
      >
        <path v-if="!i" d="M36 62H56" stroke="currentColor" />
        <ellipse
          :cx="n.x"
          :cy="n.y"
          rx="6.6"
          ry="4.7"
          :transform="`rotate(-22 ${n.x} ${n.y})`"
          fill="currentColor"
        />
        <path
          :d="n.up ? `M${n.x + 6} ${n.y - 1}V${n.y - 34}` : `M${n.x - 6} ${n.y + 1}V${n.y + 34}`"
          stroke="currentColor"
          stroke-width="1.5"
        />
      </g>
    </svg>
  </div>
</template>
<style scoped>
.sm {
  position: relative;
  overflow: hidden;
  border-radius: 18px;
  height: 112px;
  background: var(--page);
  color: var(--pen);
  isolation: isolate;
}
.sm::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -2;
  background: var(--tile) 0 0/512px;
}
svg {
  display: block;
  width: 100%;
  height: 100%;
  padding: 10px 0;
}
.cu {
  position: absolute;
  z-index: -1;
  left: 50%;
  top: 0;
  height: 100%;
  width: 0;
  animation: go 6s cubic-bezier(0.4, 0.1, 0.6, 0.9) infinite alternate;
}
.cu::before {
  content: '';
  position: absolute;
  inset: 12px auto 14px -15px;
  width: 30px;
  border-radius: 7px;
  background: rgb(var(--tone-rgb) / 62%);
  box-shadow:
    0 0 0 1px rgb(var(--pen-rgb) / 13%),
    0 2px 10px rgb(var(--pen-rgb) / 15%);
}
.cu i {
  position: absolute;
  inset: 12px 15px 14px auto;
  width: 110px;
  background: linear-gradient(270deg, rgb(var(--tone-rgb) / 60%), rgb(var(--tone-rgb) / 22%) 45%, #0000);
}
.cu.block:has(i)::before {
  border-radius: 0 7px 7px 0;
}
.cu.line::before {
  inset-inline-start: -1.5px;
  width: 3px;
  background: var(--tone);
}
.cu.line i {
  right: 0;
}
.cu.glow::before {
  border-radius: 0;
  box-shadow: none;
  inset: 0 auto 0 -22px;
  width: 44px;
  background: radial-gradient(closest-side, rgb(var(--tone-rgb) / 72%), #0000);
}
.cu.glow i {
  right: 0;
  background: radial-gradient(100% 50% at 100% 50%, rgb(var(--tone-rgb) / 40%), #0000);
}
.fr {
  fill: rgb(var(--tone-rgb) / 24%);
  stroke: var(--tone);
  stroke-width: 1.6;
  animation: fr 5.6s steps(7) infinite;
}
.br rect {
  fill: rgb(var(--tone-rgb) / 30%);
  animation: br 5.6s step-end infinite;
}
.br rect + rect {
  animation-delay: -2.8s;
}
.lit .n {
  animation: lit 5.6s step-end infinite;
}
@keyframes fr {
  to {
    transform: translateX(308px);
  }
}
@keyframes br {
  50%,
  to {
    opacity: 0;
  }
}
@keyframes lit {
  0% {
    color: var(--lit);
  }
  14.28%,
  to {
    color: inherit;
  }
}
@keyframes go {
  from {
    transform: translateX(-90px);
  }
  to {
    transform: translateX(90px);
  }
}
</style>
