<script setup lang="ts">
/** The app has a volume of its own, and nobody thinks of it when the device is loud and nothing is heard */
import { computed } from 'vue';
import { t } from '../core/i18n';
import { settings } from '../core/state';
import Icon from './Icon.vue';
const FAINT = 0.4,
  low = computed(() => settings.volAll < FAINT);
</script>
<template>
  <div v-if="low" class="panel fa" role="alert">
    <span class="grow">{{
      t(
        'The overall volume of the app is at {0} %: the music will hardly be heard.',
        Math.round(settings.volAll * 100),
      )
    }}</span><button class="btn soft" @click="settings.volAll = 1">
      <Icon name="volume" />{{ t('Turn it up') }}
    </button>
  </div>
</template>
<style scoped>
.fa {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin: 0;
}
.grow {
  flex: 1 1 200px;
}
</style>
