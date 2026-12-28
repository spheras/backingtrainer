<script setup lang="ts">
defineProps<{ modelValue: boolean; label: string; note?: string }>();
defineEmits<{ 'update:modelValue': [v: boolean] }>();
</script>
<template>
  <button
    type="button"
    class="t"
    role="switch"
    :aria-checked="modelValue"
    @click="$emit('update:modelValue', !modelValue)"
  >
    <span class="grow"
      ><b>{{ label }}</b
      ><small v-if="note">{{ note }}</small></span
    ><i :class="{ on: modelValue }" />
  </button>
</template>
<style scoped>
.t {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  min-height: 56px;
  text-align: left;
  padding: 8px 0;
}
b {
  font-weight: 600;
  display: block;
}
small {
  color: var(--dim);
  font-size: 15px;
  display: block;
}
i {
  width: 54px;
  height: 32px;
  border-radius: 16px;
  background: rgb(var(--ink-rgb) / 18%);
  position: relative;
  flex: none;
  transition: background-color 0.2s;
}
i::after {
  content: '';
  position: absolute;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: var(--ink);
  top: 3px;
  left: 3px;
  transition: transform 0.24s var(--ease);
}
i.on {
  background: var(--teal);
}
i.on::after {
  transform: translateX(22px);
}
</style>
