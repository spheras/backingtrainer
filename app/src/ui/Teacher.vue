<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { hush, say, speaks } from '../core/speech';
import { settings } from '../core/state';
import { NAME } from '../core/teacher';
import Face, { type Mood, type Pose } from './Face.vue';
import Icon from './Icon.vue';
/** The teacher and what she says. Touching her, she says it again, or something else (`more`). */
const p = defineProps<{ text: string; size?: number; mood?: Mood; pose?: Pose; mute?: boolean }>();
const emit = defineEmits<{ more: [] }>();
const can = ref(speaks());
watch(
  () => p.text,
  (x) => say(x, settings.speak),
  { immediate: true },
);
onBeforeUnmount(hush);
function toggle() {
  settings.speak = !settings.speak;
  can.value = speaks();
  if (settings.speak) say(p.text, true);
  else hush();
}
</script>
<template>
  <div class="te">
    <button class="who press" :aria-label="NAME" @click="emit('more')">
      <Face :size="size ?? 104" :mood="mood" :pose="pose" />
    </button>
    <div class="say">
      <p :key="text" aria-live="polite">{{ text }}</p>
      <slot />
      <button
        v-if="!mute && (can || settings.speak)"
        class="vo"
        :aria-pressed="settings.speak"
        :aria-label="settings.speak ? t('Do not speak aloud') : t('Speak aloud')"
        @click="toggle"
      >
        <Icon :name="settings.speak ? 'volume' : 'mute'" :size="20" />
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
