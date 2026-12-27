<script setup lang="ts">
import { onBeforeUnmount, watch } from 'vue';
import { t } from '../core/i18n';
import { hush, say } from '../core/speech';
import { settings } from '../core/state';
import { teacher } from '../core/teachers';
import Face from './Face.vue';
import Icon from './Icon.vue';
/** In class, whenever nothing sounds: what the teacher says that comes now, and one large button that does it */
const p = defineProps<{
  says: string;
  label: string;
  icon: string;
  /** what comes next in the class, for whoever wants to leave this */ next?: string;
}>();
defineEmits<{ go: []; on: [] }>();
watch(
  () => p.says,
  (x) => say(x, settings.speak, teacher.value?.voice),
  { immediate: true },
);
onBeforeUnmount(hush);
</script>
<template>
  <div class="ld" role="status">
    <div class="w">
      <Face :size="56" mood="down" />
      <div>
        <small class="how"><slot /></small>
        <p>{{ says }}</p>
      </div>
    </div>
    <div class="b">
      <button class="btn main" @click="$emit('go')"><Icon :name="icon" />{{ label }}</button
      ><slot name="more" /><button v-if="next" class="btn soft" @click="$emit('on')">
        <Icon name="class" /><span class="nx">{{ t('Next: {0}', next) }}</span>
      </button>
    </div>
  </div>
</template>
<style scoped>
.ld {
  flex-direction: column;
  flex-wrap: nowrap;
  gap: 8px;
  padding: 12px 14px;
}
.w {
  display: flex;
  align-items: center;
  gap: 14px;
  text-align: left;
}
.w > div {
  min-width: 0;
}
p {
  margin: 0;
  line-height: 1.3;
  max-width: 480px;
}
.how {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px 12px;
  font-size: 15px;
}
.how:empty {
  display: none;
}
.b {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}
.btn {
  min-height: 48px;
  max-width: 100%;
}
.nx {
  max-width: 230px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  display: block !important;
}
@media (max-height: 480px) {
  .ld {
    flex-direction: row;
    padding-block: 6px;
  }
  .b {
    flex-wrap: nowrap;
  }
  .nx {
    max-width: 120px;
  }
}
</style>
