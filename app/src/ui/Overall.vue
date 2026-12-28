<script setup lang="ts">
/** The volume of all that the app plays. It is never nothing: to be silent there is the one of the device, and nobody would look for the fault here. */
import { t } from '../core/i18n';
import { SOFTEST, settings } from '../core/state';
import Slider from './Slider.vue';
</script>
<template>
  <label class="ov"
    >{{ t('Overall volume')
    }}<Slider
      :label="t('Overall volume')"
      :min="SOFTEST * 100"
      :max="100"
      :model-value="Math.round(settings.volAll * 100)"
      @update:model-value="settings.volAll = $event / 100"
  /></label>
</template>
<style scoped>
.ov {
  display: block;
  width: 100%;
  margin-bottom: 4px;
  font-weight: 600;
}
</style>
