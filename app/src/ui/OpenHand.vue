<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { numberOf, open, type Side } from '../core/hands';
import { useTool } from './tool';
import HandShape from './HandShape.vue';
/** A hand on the table, as one sees one's own, whose fingers can be touched */
const p = defineProps<{ side: Side; blank?: boolean; touch?: boolean; wave?: number; no?: number[] }>();
const emit = defineEmits<{ tap: [finger: number] }>();
const tool = useTool(),
  hand = computed(() => open(p.side, tool.value.instrument.numbers)),
  view = computed(() => {
    const [l, up, r, b] = hand.value.box;
    return [l - 4, up - 3, r - l + 8, b - up + 2].join(' ');
  }),
  NAMES = ['thumb', 'index finger', 'middle finger', 'ring finger', 'little finger'],
  say = (k: number) => [t(NAMES[k]), numberOf(p.side, k, tool.value.instrument.numbers)].join(' ');
</script>
<template>
  <div class="oh">
    <svg :viewBox="view" :aria-label="side === 'left' ? t('Left hand') : t('Right hand')" role="img">
      <HandShape
        :of="hand"
        :blank="blank"
        :wave="wave"
        :touch="touch"
        :no="no"
        flat
        @tap="emit('tap', $event)"
      />
    </svg>
    <!-- The same, for whoever does not use a pointer -->
    <div v-if="touch" class="alt">
      <button v-for="k in 5" :key="k" @click="emit('tap', k - 1)">{{ say(k - 1) }}</button>
    </div>
  </div>
</template>
<style scoped>
.oh {
  position: relative;
}
svg {
  display: block;
  width: 100%;
  height: min(46vh, 420px);
  touch-action: manipulation;
}
.alt {
  position: absolute;
  inset: auto 0 0;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
  opacity: 0;
  pointer-events: none;
}
.alt:focus-within {
  opacity: 1;
}
.alt button {
  min-height: 40px;
  padding: 4px 12px;
  border-radius: 14px;
  background: var(--card2);
}
</style>
