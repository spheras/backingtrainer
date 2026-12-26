<script setup lang="ts">
const p = defineProps<{ modelValue: number; min: number; max: number; step?: number; label: string }>();
const emit = defineEmits<{ 'update:modelValue': [n: number]; change: [n: number] }>();
const val = (e: Event) => +(e.target as HTMLInputElement).value;
</script>
<template>
  <input
    type="range"
    :min="p.min"
    :max="p.max"
    :step="p.step ?? 1"
    :value="p.modelValue"
    :aria-label="p.label"
    :style="{ '--p': ((p.modelValue - p.min) / (p.max - p.min)) * 100 + '%' }"
    @input="emit('update:modelValue', val($event))"
    @change="emit('change', val($event))"
  />
</template>
