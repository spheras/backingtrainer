<script setup lang="ts">
import { onBeforeUnmount, onMounted, useTemplateRef } from 'vue';
import type { Ear } from '../audio/ear';

/** A line as long as what comes in by the microphone is loud: whoever plays sees that they are heard. It moves by itself, without drawing the stand again. */
const p = defineProps<{ ear: Ear }>(),
  bar = useTemplateRef<HTMLElement>('bar');
let raf = 0,
  long = 0;
function step() {
  raf = requestAnimationFrame(step);
  const db = 20 * Math.log10(p.ear.level + 1e-9),
    to = Math.min(1, Math.max(0, (db + 60) / 50));
  long += (to - long) * (to > long ? 0.4 : 0.12);
  bar.value!.style.transform = `scaleX(${long.toFixed(3)})`;
}
onMounted(step);
onBeforeUnmount(() => cancelAnimationFrame(raf));
</script>

<template>
  <span class="level" aria-hidden="true"><i ref="bar" /></span>
</template>

<style scoped>
.level {
  position: absolute;
  left: 18px;
  right: 64px;
  bottom: 5px;
  height: 4px;
  border-radius: 2px;
  overflow: hidden;
  background: #8883;
}
.level i {
  display: block;
  height: 100%;
  border-radius: 2px;
  background: currentColor;
  transform: scaleX(0);
  transform-origin: left;
}
</style>
