<script setup lang="ts">
import { t } from '../core/i18n';
import { settings } from '../core/state';
/** What the library shows: what goes with the player, everything, or the exercises */
defineProps<{ whole: boolean; n: number }>();
const emit = defineEmits<{ show: [whole: boolean] }>();
function show(whole: boolean) {
  settings.drills = false;
  emit('show', whole);
}
</script>
<template>
  <div class="two" role="group" :aria-label="t('What is shown')">
    <button :aria-pressed="!settings.drills && !whole" @click="show(false)">{{ t('For you') }}</button><button
      :aria-pressed="!settings.drills && whole"
      @click="show(true)"
    >
      {{ t('All') }} <span class="num">{{ n }}</span></button
    ><button :aria-pressed="settings.drills" @click="settings.drills = true">{{ t('Exercises') }}</button>
  </div>
</template>
<style scoped>
.two {
  display: grid;
  grid-template-columns: 1fr 1fr 1.15fr;
  gap: 4px;
  padding: 4px;
  border-radius: 27px;
  background: var(--bg2);
  margin-bottom: 18px;
  max-width: 480px;
}
button {
  min-height: 46px;
  border-radius: 23px;
  font: 700 clamp(16px, 4.6vw, 18px) var(--display);
  color: var(--dim);
  white-space: nowrap;
  transition:
    background-color 0.2s,
    color 0.2s;
}
[aria-pressed='true'] {
  background: var(--ink);
  color: var(--bg);
}
span {
  opacity: 0.65;
  font-weight: 600;
  margin-left: 2px;
}
</style>
