<script setup lang="ts">
import { t } from '../core/i18n';
import { settings } from '../core/state';
import Icon from './Icon.vue';
/** What everything is in tune with: the tuner, the music, the drone and what the microphone expects. It is said once and kept. */
const to = (d: number) => {
  settings.a4 = Math.min(450, Math.max(430, settings.a4 + d));
};
</script>
<template>
  <div class="row">
    <span class="grow"
      ><b>{{ t('Concert A') }}</b
      ><small class="dim">{{ t('The tuner and the music follow it') }}</small></span
    ><button class="btn round soft" :aria-label="t('Lower')" @click="to(-1)"><Icon name="minus" /></button
    ><b class="num">{{ t('{0} Hz', settings.a4) }}</b
    ><button class="btn round soft" :aria-label="t('Raise')" @click="to(1)"><Icon name="plus" /></button>
  </div>
</template>
<style scoped>
.row {
  gap: 10px;
  margin-top: 16px;
}
.grow b,
small {
  display: block;
}
.num {
  min-width: 66px;
  text-align: center;
}
</style>
