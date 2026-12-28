<script setup lang="ts">
/** What one has to do in this page, in so many words: whoever teaches explains the music, and this explains the exercise. It is there all the time, and changes with what comes next. */
import { t } from '../../core/i18n';
import Icon from '../Icon.vue';
defineProps<{ text: string }>();
</script>
<template>
  <p class="td">
    <Icon name="finger" :size="24" /><span
      ><b>{{ t('What to do') }}</b
      >{{ text }}</span
    >
  </p>
</template>
<style scoped>
@media (max-width: 520px) {
  p.td {
    padding: 10px 14px;
    font-size: 16px;
    line-height: 1.35;
  }
}
.td {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin: 0;
  padding: 12px 16px;
  border-radius: 18px;
  background: var(--card);
  text-align: left;
  font-size: 17px;
  line-height: 1.4;
}
.td :deep(svg) {
  flex: none;
  margin-top: 2px;
  color: var(--amber);
}
b {
  display: block;
  font-size: 15px;
  color: var(--amber);
}
</style>
