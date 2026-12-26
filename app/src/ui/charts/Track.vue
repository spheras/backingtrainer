<script setup lang="ts">
import { computed } from 'vue';
/** A place on the five steps of the levels: the dot, and a tick to compare it with */
const p = defineProps<{ at: number; tick?: number; label: string }>();
const x = (v: number) => Math.min(100, Math.max(0, ((v - 1) / 5) * 100)) + '%',
  step = computed(() => Math.min(5, Math.floor(p.at)));
</script>
<template>
  <span class="tk" role="img" :aria-label="label"
    ><i v-for="k in 5" :key="k" :class="{ on: k === step }" /><em v-if="tick" :style="{ left: x(tick) }" /><b
      :style="{ left: x(at) }"
  /></span>
</template>
<style scoped>
.tk {
  position: relative;
  display: flex;
  gap: 2px;
  height: 20px;
  align-items: center;
}
i {
  flex: 1;
  height: 8px;
  background: color-mix(in srgb, var(--ink) 13%, #0000);
}
i.on {
  background: color-mix(in srgb, var(--ink) 26%, #0000);
}
i:first-child {
  border-radius: 4px 0 0 4px;
}
i:nth-child(5) {
  border-radius: 0 4px 4px 0;
}
b {
  position: absolute;
  width: 16px;
  height: 16px;
  margin-left: -8px;
  border-radius: 50%;
  background: var(--amber);
  box-shadow: 0 0 0 2px var(--on-surface, var(--card));
  transition: left 0.4s var(--ease);
}
em {
  position: absolute;
  width: 3px;
  height: 20px;
  margin-left: -1.5px;
  border-radius: 2px;
  background: var(--ink);
}
</style>
