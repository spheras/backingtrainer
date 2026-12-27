<script lang="ts">
export interface Stop {
  id: string;
  /** the button it is about, as a selector */ at: string;
  name: string;
  says: string;
}
</script>
<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { t } from '../core/i18n';
/** What a button does, told before it is needed: one each time the stand is opened, or all of them if asked for */
const p = defineProps<{ stop: Stop; /** there is another one after this */ more: boolean }>();
defineEmits<{ next: []; close: [] }>();
const box = ref<Record<string, string>>();
function look() {
  const r = document.querySelector(p.stop.at)?.getBoundingClientRect();
  box.value = r?.width
    ? {
        left: `${r.left - 6}px`,
        top: `${r.top - 6}px`,
        width: `${r.width + 12}px`,
        height: `${r.height + 12}px`,
      }
    : undefined;
}
watch(
  () => p.stop,
  () => nextTick(look),
);
let eye: ResizeObserver;
onMounted(() => {
  look();
  eye = new ResizeObserver(look);
  eye.observe(document.body);
});
onBeforeUnmount(() => eye.disconnect());
</script>
<template>
  <div class="tour" role="note">
    <p>
      <b>{{ stop.name }}</b>{{ stop.says }}
    </p>
    <div>
      <button class="btn soft" @click="$emit('close')">{{ t('Got it') }}</button><button
        v-if="more"
        class="btn soft"
        @click="$emit('next')"
      >
        {{ t('And the next one') }}
      </button>
    </div>
    <Teleport to="body"><i v-if="box" class="ring" :style="box" aria-hidden="true" /></Teleport>
  </div>
</template>
<style scoped>
.tour {
  padding: 14px 14px 14px 22px;
}
p {
  margin: 0;
  flex: 1 1 260px;
  max-width: 460px;
  font-weight: 400;
  line-height: 1.45;
}
.tour b {
  display: block;
  font: 700 19px var(--display);
}
div > div {
  display: flex;
  gap: 8px;
}
.ring {
  position: fixed;
  z-index: 7;
  pointer-events: none;
  border-radius: 999px;
  border: 3px solid var(--amber);
  box-shadow: 0 0 0 4px #0003;
}
</style>
