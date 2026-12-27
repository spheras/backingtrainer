<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { NOTES } from '../audio/pitch';
import { t, tone } from '../core/i18n';
import { instrument } from '../core/teachers';
import { Ear } from '../audio/ear';
import Icon from './Icon.vue';
import type { Hearing } from './hearing';
/** A note is played for them, and the microphone listens whether it comes back */
const p = defineProps<{ midi: number; ear: Hearing }>();
const emit = defineEmits<{ got: [] }>();
const got = ref(false);
const name = (m: number) => tone(NOTES[(m + (instrument.value.transpose ?? 0)) % 12]);
function ask() {
  got.value = false;
  p.ear.wait(p.midi, () => {
    got.value = true;
    emit('got');
  });
}
watch(() => p.midi, ask, { immediate: true });
async function attempt() {
  ask();
  await p.ear.start();
}
const says = computed(() => {
  const o = p.ear.off.value;
  if (got.value) return t('That is it!');
  if (o === null) return t('I am listening: play it and hold it');
  if (!o) return t('Hold it…');
  if (Math.abs(o) === 12)
    return o > 0 ? t('The same note, an octave higher') : t('The same note, an octave lower');
  return t('That is {0}', name(p.ear.note.value!));
});
</script>
<template>
  <div class="at">
    <div class="acts">
      <button class="btn soft" @click="ear.sound(midi)"><Icon name="volume" />{{ t('Hear it') }}</button
      ><button v-if="Ear.possible && !ear.on.value" class="btn soft" @click="attempt">
        <Icon name="mic" />{{ t('Try it') }}</button
      ><button v-else-if="got" class="btn soft" @click="attempt">{{ t('Once more') }}</button><slot />
    </div>
    <p v-if="ear.error.value" role="alert" class="er">{{ ear.error.value }}</p>
    <p v-if="ear.on.value" class="hear" :class="{ got }" role="status">
      <i :style="{ transform: `scaleX(${got ? 1 : ear.held.value})` }" /><span
        ><Icon :name="got ? 'check' : 'mic'" :size="22" />{{ says }}</span
      >
    </p>
  </div>
</template>
<style scoped>
.at {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
}
.acts :deep(.btn) {
  max-width: 100%;
  white-space: normal;
}
.hear {
  position: relative;
  overflow: hidden;
  border-radius: 18px;
  background: var(--card2);
}
.hear i {
  position: absolute;
  inset: 0;
  background: #1f5f55;
  transform-origin: 0 0;
  transition: transform 0.12s linear;
}
.hear span {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 52px;
  padding: 8px 14px;
  font-weight: 600;
}
.er {
  color: #ffc4b3;
}
</style>
