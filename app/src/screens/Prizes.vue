<script setup lang="ts">
import { back } from '../core/nav';
import { t } from '../core/i18n';
import Awards from '../ui/stats/Awards.vue';
import Icon from '../ui/Icon.vue';
/** The medals and the certificates, from wherever they are mentioned. They are in the page of the progress too. */
</script>
<template>
  <div class="screen">
    <div class="wide">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('Prizes') }}</h1>
      </header>
      <Awards />
    </div>
  </div>
</template>
<style scoped>
header {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 18px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
}
</style>
