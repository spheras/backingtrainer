<script setup lang="ts">
import { computed } from 'vue';
import { fits, roomIn, written } from '../../core/exam/course';
import { t } from '../../core/i18n';
import { drawn, type Beat, type Rhythm } from '../../core/rhythm';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
/** A rhythm that is written with the figures one knows, one after another */
const p = defineProps<{
  modelValue: Beat[][];
  /** its meter, and how many bars it has */ of: Rhythm;
  cells: Beat[][];
  shown?: boolean;
}>();
const emit = defineEmits<{ 'update:modelValue': [Beat[][]] }>();
const over = computed(() => !roomIn(p.of, p.modelValue)),
  line = computed(() => ({
    ...drawn(written(p.of, p.modelValue)),
    end: over.value ? ('end' as const) : ('plain' as const),
  })),
  figures = p.cells.map((c) => ({
    ...drawn({ ...p.of, bars: [c] }),
    meter: undefined,
    end: 'plain' as const,
  }));
const names = (c: Beat[]) => c.map((b) => `${b.rest ? '–' : ''}${Math.round(b.d * 100) / 100}`).join(' ');
</script>
<template>
  <div class="bp">
    <div class="line">
      <Music v-if="modelValue.length" :of="line" :size="40" />
      <p v-else class="dim">{{ t('Touch the figures in the order that you hear them') }}</p>
    </div>
    <template v-if="!shown">
      <div class="cells">
        <button
          v-for="(c, i) in cells"
          :key="i"
          class="press"
          :disabled="!fits(of, modelValue, c)"
          :aria-label="names(c)"
          @click="emit('update:modelValue', [...modelValue, c])"
        >
          <Music :of="figures[i]" :size="26" />
        </button>
      </div>
      <button
        class="btn soft"
        :disabled="!modelValue.length"
        @click="emit('update:modelValue', modelValue.slice(0, -1))"
      >
        <Icon name="undo" />{{ t('Rub out the last one') }}
      </button>
    </template>
  </div>
</template>
<style scoped>
.bp {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
  justify-items: center;
}
.line {
  display: grid;
  place-items: center;
  width: 100%;
  min-height: 104px;
}
.cells {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(76px, 1fr));
  gap: 8px;
  width: 100%;
}
.cells button {
  display: grid;
  place-items: center;
  min-height: 72px;
  overflow: hidden;
  border-radius: 14px;
  background: #fbf5e6;
}
.cells button:disabled {
  opacity: 0.35;
}
</style>
