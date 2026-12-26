<script setup lang="ts">
import { t } from '../core/i18n';
defineProps<{ n: number; size?: number; pop?: boolean }>();
</script>
<template>
  <span class="s" role="img" :aria-label="t('{0} de 3 estrellas', n)"
    ><svg
      v-for="k in 3"
      :key="k"
      :width="size ?? 22"
      :height="size ?? 22"
      viewBox="0 0 24 24"
      :class="{ on: k <= n, pop }"
      :style="{ animationDelay: k * 0.22 + 's' }"
      aria-hidden="true"
    >
      <path
        d="M12 2.600l2.700 6 6.500.700-4.900 4.400 1.400 6.400L12 16.800l-5.700 3.300 1.400-6.400L2.800 9.300l6.500-.700z"
        stroke-linejoin="round"
        stroke-width="1.500"
      /></svg
  ></span>
</template>
<style scoped>
.s {
  display: inline-flex;
  gap: 4px;
}
path {
  fill: #0003;
  stroke: #fff6;
}
.kids path {
  fill: #fff;
  stroke: #17324d3d;
}
.kids .on path {
  fill: #ffc02e;
  stroke: #d98a00;
}
.on path {
  fill: var(--amber);
  stroke: #fff;
}
.on.pop {
  animation: pop 0.6s cubic-bezier(0.2, 1.7, 0.4, 1) both;
}
@keyframes pop {
  from {
    transform: scale(0) rotate(-50deg);
    opacity: 0;
  }
}
</style>
