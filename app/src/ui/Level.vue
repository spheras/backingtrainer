<script setup lang="ts">
import { t } from '../core/i18n';
import { LEVELS } from '../core/practice';
defineProps<{ n: number; text?: boolean }>();
</script>
<template>
  <span class="lv" :title="t(LEVELS[n])"
    ><i v-for="k in 5" :key="k" :class="{ on: k <= n }" /><b v-if="text">{{ t(LEVELS[n]) }}</b
    ><span v-else class="sr">{{ t('Nivel {0} de 5', n) }}</span></span
  >
</template>
<style scoped>
.lv {
  display: inline-flex;
  align-items: flex-end;
  gap: 3px;
  height: 16px;
}
.lv i {
  width: 4px;
  border-radius: 2px;
  background: currentColor;
  opacity: 0.28;
}
.lv i.on {
  opacity: 1;
}
.lv i:nth-child(1) {
  height: 5px;
}
.lv i:nth-child(2) {
  height: 7.5px;
}
.lv i:nth-child(3) {
  height: 10px;
}
.lv i:nth-child(4) {
  height: 12.5px;
}
.lv i:nth-child(5) {
  height: 15px;
}
b {
  font-weight: 600;
  line-height: 1;
  margin-left: 6px;
}
.sr {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
</style>
