<script setup lang="ts">
import { t } from '../../core/i18n';
/** The lives that are left. The one that goes shrinks and falls, without a flash; and the last one beats. */
defineProps<{ n: number; of: number }>();
</script>
<template>
  <span class="hs" role="img" :aria-label="t('{0} lives', n)"
    ><svg
      v-for="k in of"
      :key="k"
      viewBox="0 0 24 24"
      :class="{ on: k <= n, last: n === 1 }"
      aria-hidden="true"
    >
      <path
        class="bk"
        d="M12 20.500S3 15.200 3 8.900A4.900 4.900 0 0 1 12 6.200a4.900 4.900 0 0 1 9 2.700c0 6.300-9 11.600-9 11.600z"
      />
      <path
        class="fu"
        d="M12 20.500S3 15.200 3 8.900A4.900 4.900 0 0 1 12 6.200a4.900 4.900 0 0 1 9 2.700c0 6.300-9 11.600-9 11.600z"
      /></svg
  ></span>
</template>
<style scoped>
.hs {
  display: inline-flex;
  gap: 2px;
}
svg {
  width: 23px;
  height: 23px;
  overflow: visible;
}
.bk {
  fill: #0a1218b3;
  stroke: #ffffff59;
  stroke-width: 1.3;
}
.fu {
  fill: #f0455c;
  stroke: #ffc9cf;
  stroke-width: 1.1;
  transform-origin: 12px 13px;
  transform: translateY(16px) rotate(35deg) scale(0.3);
  opacity: 0;
  transition:
    transform 0.45s cubic-bezier(0.5, 0, 0.9, 0.5),
    opacity 0.45s;
}
.on .fu {
  transform: none;
  opacity: 1;
  transition: transform 0.35s cubic-bezier(0.3, 1.6, 0.5, 1);
}
.on.last .fu {
  animation: beat 0.8s ease-in-out infinite;
}
@keyframes beat {
  30% {
    transform: scale(1.22);
  }
}
@media (prefers-reduced-motion: reduce) {
  .fu,
  .on .fu {
    transition: none;
    animation: none !important;
  }
}
</style>
