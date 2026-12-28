<script setup lang="ts">
import { t } from '../../core/i18n';
import type { PieceCard } from '../../core/types';
import Cover from '../Cover.vue';
/** Which work it is that sounds */
defineProps<{ of: PieceCard }>();
</script>
<template>
  <p class="nd">
    <span class="ar"><Cover :card="of" now /></span
    ><span
      ><b>{{ of.title }}</b
      ><small>{{ t(of.composer ?? '') }}</small></span
    >
  </p>
</template>
<style scoped>
.nd {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin: 0;
  text-align: left;
}
.ar {
  flex: none;
  width: 48px;
  height: 48px;
  overflow: hidden;
  border-radius: 12px;
}
.ar :deep(svg),
.ar :deep(img) {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
b,
small {
  display: block;
}
b {
  font: 700 19px/1.2 var(--display);
}
small {
  color: var(--dim);
  font-size: 16px;
}
</style>
