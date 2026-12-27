<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { NOTES } from '../audio/pitch';
import { t, tone } from '../core/i18n';
import { nameOf, positionsOf } from '../core/notes';
import { instrument } from '../core/teachers';
import { Ear } from '../audio/ear';
import Fingers from './Fingers.vue';
import Icon from './Icon.vue';
import StaffNote from './StaffNote.vue';
import type { Hearing } from './hearing';
/** A note of the instrument: how it is written, where the fingers go, how it sounds, and whether it comes out */
const p = defineProps<{
  midi: number;
  ear: Hearing;
  /** only the note: the position is asked for */ hidden?: boolean;
}>();
const emit = defineEmits<{ got: [] }>();
const which = ref(0),
  shown = ref(!p.hidden),
  got = ref(false);
const written = computed(() => p.midi + (instrument.value.transpose ?? 0)),
  all = computed(() => positionsOf(p.midi)),
  pos = computed(() => all.value[which.value] ?? all.value[0]),
  name = (m: number) => tone(NOTES[(m + (instrument.value.transpose ?? 0)) % 12]);
function ask() {
  p.ear.wait(p.midi, () => {
    got.value = true;
    emit('got');
  });
}
watch(
  () => p.midi,
  () => {
    which.value = 0;
    shown.value = !p.hidden;
    got.value = false;
    ask();
  },
  { immediate: true },
);
async function attempt() {
  got.value = false;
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
  <div class="nc">
    <div class="hd">
      <StaffNote :midi="written" />
      <h2>{{ name(midi) }}</h2>
    </div>
    <template v-if="shown">
      <div v-if="all.length > 1" class="chips" role="group" :aria-label="t('Fingerings')">
        <button v-for="(x, i) in all" :key="i" class="chip" :aria-pressed="i === which" @click="which = i">
          {{ nameOf(x) || t('Usual') }}
        </button>
      </div>
      <Fingers v-if="pos" :of="pos" />
      <p v-if="pos?.says" class="tip">{{ pos.says }}</p></template
    ><button v-else class="btn soft see" @click="shown = true">{{ t('See the position') }}</button>
    <div class="acts">
      <button class="btn soft" @click="ear.sound(midi)"><Icon name="volume" />{{ t('Hear it') }}</button
      ><button v-if="Ear.possible && !ear.on.value" class="btn soft" @click="attempt">
        <Icon name="mic" />{{ t('Try it') }}</button
      ><button v-else-if="got" class="btn soft" @click="attempt">{{ t('Once more') }}</button>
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
.nc {
  display: grid;
  gap: 16px;
}
.hd {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 26px;
}
h2 {
  font: 800 clamp(48px, 14vmin, 84px)/1 var(--display);
}
.chips,
.acts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
}
.see {
  justify-self: center;
}
.tip {
  font-size: 17px;
  line-height: 1.45;
}
.hear {
  position: relative;
  overflow: hidden;
  border-radius: 18px;
  background: var(--card);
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
