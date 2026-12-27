<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { NOTES } from '../audio/pitch';
import { t, tone } from '../core/i18n';
import { nameOf, positionsOf } from '../core/notes';
import { instrument, type Hands } from '../core/teachers';
import Attempt from './Attempt.vue';
import Fingers from './Fingers.vue';
import StaffNote from './StaffNote.vue';
import type { Hearing } from './hearing';
/** A note of the instrument: how it is written, where the fingers go, how it sounds, and whether it comes out */
const p = defineProps<{
  midi: number;
  ear: Hearing;
  /** only the note: the position is asked for */ hidden?: boolean;
  /** with the hands drawn; on a keyboard, where they rest */ hands?: Hands | true;
}>();
const emit = defineEmits<{ got: [] }>();
const which = ref(0),
  shown = ref(!p.hidden);
const written = computed(() => p.midi + (instrument.value.transpose ?? 0)),
  all = computed(() => positionsOf(p.midi)),
  pos = computed(() => all.value[which.value] ?? all.value[0]),
  name = (m: number) => tone(NOTES[(m + (instrument.value.transpose ?? 0)) % 12]);
watch(
  () => p.midi,
  () => {
    which.value = 0;
    shown.value = !p.hidden;
  },
);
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
      <Fingers v-if="pos" :of="pos" :hands="hands" />
      <p v-if="pos?.says" class="tip">{{ pos.says }}</p></template
    ><button v-else class="btn soft see" @click="shown = true">{{ t('See the position') }}</button>
    <Attempt :midi="midi" :ear="ear" @got="emit('got')" />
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
.chips {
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
</style>
