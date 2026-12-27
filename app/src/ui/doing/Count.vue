<script setup lang="ts">
import { t } from '../../core/i18n';
/** How many are done, in stars */
defineProps<{ at: number; of: number }>();
</script>
<template>
  <div class="ct" role="img" :aria-label="t('{0} of {1}', Math.min(at, of), of)">
    <i v-for="k in of" :key="k" :class="{ on: k <= at }">★</i>
  </div>
</template>
<style scoped>
.ct {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 4px;
}
i {
  font: normal 26px/1 var(--display);
  color: var(--line);
  transition:
    color 0.3s,
    transform 0.3s var(--ease);
}
.on {
  color: var(--amber);
  transform: scale(1.12);
}
</style>
