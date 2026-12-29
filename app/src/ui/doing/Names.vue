<script setup lang="ts">
import { tone } from '../../core/i18n';
/** The names of the seven notes, to say which one it is */
defineProps<{ /** the one that is shown, from 0 */ lit?: number }>();
const emit = defineEmits<{ call: [step: number] }>();
const LETTERS = ['C', 'D', 'E', 'F', 'G', 'A', 'B'];
</script>
<template>
  <div class="names">
    <button
      v-for="(l, k) in LETTERS"
      :key="l"
      class="press"
      :class="{ lit: lit === k }"
      @click="emit('call', k)"
    >
      {{ tone(l) }}
    </button>
  </div>
</template>
<style scoped>
.names {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 6px;
}
.names button {
  min-height: 72px;
  border-radius: 16px;
  background: var(--card2);
  font: 700 clamp(18px, 4.6vw, 26px)/1 var(--display);
}
.names .lit {
  background: var(--amber);
  color: var(--on);
}
</style>
