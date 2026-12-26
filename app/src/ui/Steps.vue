<script setup lang="ts">
import { t } from '../core/i18n';
import Icon from './Icon.vue';
/** What to do, one thing after another, each with the picture of what has to be found */
defineProps<{ list: string[][] }>();
</script>
<template>
  <ol>
    <li v-for="[icon, text] in list" :key="text">
      <i><Icon :name="icon" /></i>{{ t(text) }}
    </li>
  </ol>
</template>
<style scoped>
ol {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 16px;
}
li {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 18px;
}
li i {
  display: grid;
  place-items: center;
  flex: none;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--card2);
  color: var(--amber);
}
</style>
