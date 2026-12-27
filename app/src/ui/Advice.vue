<script setup lang="ts">
import { onBeforeUnmount, onMounted } from 'vue';
import { t } from '../core/i18n';
import { hush, say } from '../core/speech';
import { settings } from '../core/state';
import { teacher } from '../core/teachers';
import Face from './Face.vue';
import Icon from './Icon.vue';
/** One thing to have in mind, before beginning to play. It goes away by itself with the first note. */
const p = defineProps<{ text: string }>();
defineEmits<{ close: [] }>();
onMounted(() => say(p.text, settings.speak, teacher.value?.voice));
onBeforeUnmount(hush);
</script>
<template>
  <div class="ad" role="note">
    <Face :size="60" mood="down" />
    <p>{{ text }}</p>
    <button :aria-label="t('Close')" @click="$emit('close')"><Icon name="close" :size="20" /></button>
  </div>
</template>
<style scoped>
.ad {
  display: flex;
  align-items: center;
  gap: 14px;
  text-align: left;
}
p {
  flex: 1;
  min-width: 0;
  line-height: 1.3;
}
button {
  flex: none;
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
}
</style>
