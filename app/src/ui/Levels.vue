<script setup lang="ts">
import { t } from '../core/i18n';
import { computed } from 'vue';
import type { Option } from '../core/filter';
/** How many pieces there are of each level, as bars that can be touched to keep only those */
const p = defineProps<{ options: Option[] }>();
const emit = defineEmits<{ toggle: [string] }>();
const top = computed(() => Math.max(1, ...p.options.map((o) => o.n))),
  some = computed(() => p.options.some((o) => o.on));
</script>
<template>
  <div class="lvs" role="group" :aria-label="t('Level')">
    <button
      v-for="o in options"
      :key="o.value"
      :aria-pressed="o.on"
      :class="{ off: some && !o.on }"
      @click="emit('toggle', o.value)"
    >
      <b class="num">{{ o.n }}</b><i><u :style="{ transform: `scaleY(${o.n / top})` }" /></i
      ><span>{{ t(o.label) }}</span>
    </button>
  </div>
</template>
<style scoped>
.lvs {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: minmax(0, 1fr);
  gap: 8px;
  margin: 18px 0 4px;
  max-width: 620px;
}
button {
  display: grid;
  gap: 5px;
  grid-template-rows: auto 46px 2.3em;
  justify-items: stretch;
  text-align: center;
  transition: opacity 0.2s;
}
.off {
  opacity: 0.45;
}
b {
  font: 700 18px/1 var(--display);
}
i {
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background: var(--veil);
}
u {
  position: absolute;
  inset: 0;
  border-radius: 8px 8px 0 0;
  background: var(--amber);
  opacity: 0.62;
  transform-origin: bottom;
  transition:
    transform 0.45s var(--ease),
    opacity 0.2s;
  min-height: 3px;
}
[aria-pressed='true'] u {
  opacity: 1;
}
[aria-pressed='true'] span {
  color: var(--ink);
}
span {
  font-size: clamp(11.5px, 3.3vw, 15px);
  line-height: 1.15;
  color: var(--dim);
}
</style>
