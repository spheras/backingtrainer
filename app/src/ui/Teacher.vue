<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { hush, say, speaks } from '../core/speech';
import { aloud } from '../core/state';
import { HEAD, NAME } from '../core/teacher';
import { teacher, type Teacher } from '../core/teachers';
import Face, { type Mood, type Pose } from './Face.vue';
import Icon from './Icon.vue';
import Maestro, { type Bearing } from './Maestro.vue';
/** The teacher and what they say. Touched, they say it again, or something else (`more`). */
const p = defineProps<{
  text: string;
  size?: number;
  mood?: Mood;
  pose?: Pose;
  mute?: boolean;
  stage?: boolean;
  /** it is the head of the academy who speaks, and how he stands */ head?: Bearing;
  /** it is not the teacher at hand */ who?: Teacher;
}>();
const emit = defineEmits<{ more: [] }>();
const can = ref(speaks()),
  by = () => (p.head ? { who: 'man' as const, pitch: 0.95 } : (p.who ?? teacher.value)?.voice),
  name = computed(() => (p.head ? HEAD : (p.who?.name ?? NAME.value)));
watch(
  () => p.text,
  (x) => say(x, aloud.value, by()),
  { immediate: true },
);
onBeforeUnmount(hush);
function toggle() {
  aloud.value = !aloud.value;
  can.value = speaks();
  if (aloud.value) say(p.text, true, by());
  else hush();
}
</script>
<template>
  <div class="te" :class="{ stage }">
    <button class="who press" :aria-label="name" @click="emit('more')">
      <Maestro v-if="head" :pose="head" :style="stage ? undefined : { width: `${size ?? 104}px` }" />
      <Face v-else :who="who?.id" :size="size ?? 104" :mood="mood" :pose="pose" :stage="stage" />
    </button>
    <div class="say">
      <b v-if="stage" class="nm">{{ name }}</b>
      <p :key="text" aria-live="polite">{{ text }}</p>
      <slot />
      <button
        v-if="!mute && (can || aloud)"
        class="vo"
        :aria-pressed="aloud"
        :aria-label="aloud ? t('Do not speak aloud') : t('Speak aloud')"
        @click="toggle"
      >
        <Icon :name="aloud ? 'volume' : 'mute'" :size="20" />
      </button>
    </div>
  </div>
</template>
<style scoped>
.te {
  display: flex;
  align-items: flex-end;
  gap: 18px;
}
.who {
  flex: none;
}
.say {
  position: relative;
  flex: 1;
  min-width: 0;
  min-height: 72px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 12px;
  padding: 14px 56px 14px 18px;
  border-radius: 24px 24px 24px 6px;
  background: var(--ink);
  color: var(--bg);
  margin-bottom: 6px;
}
.say::before {
  content: '';
  position: absolute;
  left: -11px;
  bottom: 14px;
  border: 7px solid #0000;
  border-right: 12px solid var(--ink);
  border-left: 0;
}
p {
  font-size: 18px;
  line-height: 1.35;
  animation: in 0.45s var(--ease);
}
.vo {
  position: absolute;
  right: 6px;
  top: 6px;
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  border-radius: 22px;
  color: inherit;
  opacity: 0.6;
}
.vo[aria-pressed='true'] {
  opacity: 1;
}
/* Standing behind what she says, as large as there is room for: `--fig`, how tall */
.te.stage {
  flex-direction: column;
  align-items: center;
  gap: 0;
}
.stage .who {
  width: min(66vw, calc(var(--fig, 38vh) * 0.884), 400px);
}
.stage .say {
  align-self: stretch;
  margin-top: -14px;
  padding: 22px 56px 18px 22px;
  border-radius: 24px;
  box-shadow: 0 14px 34px #0006;
}
.stage .say::before {
  display: none;
}
.stage p {
  font-size: 20px;
}
.nm {
  position: absolute;
  left: 18px;
  top: -15px;
  padding: 5px 14px 6px;
  border-radius: 15px;
  background: var(--amber);
  color: var(--on);
  font: 700 17px/1.1 var(--display);
}
@media (max-width: 520px) {
  .te {
    gap: 14px;
  }
  .say {
    padding: 12px 46px 12px 15px;
  }
  .say p {
    font-size: 17px;
  }
}
@keyframes in {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
}
</style>
