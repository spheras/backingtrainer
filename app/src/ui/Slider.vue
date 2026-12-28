<script setup lang="ts">
const p = defineProps<{ modelValue: number; min: number; max: number; step?: number; label: string }>();
const emit = defineEmits<{ 'update:modelValue': [n: number]; change: [n: number] }>();
const val = (e: Event) => +(e.target as HTMLInputElement).value;
/**
 * A finger that goes down the page over a slider only wants to go on down the page, but the slider jumps to it as soon as it is touched. So nothing
 * is believed until it is known what the finger does: it goes sideways, or it is lifted where it was. If not, all is as it was.
 */
let finger: { id: number; x: number; y: number; is: 'new' | 'mine' | 'passing' } | null = null;
const SURE = 8;
function down(e: PointerEvent) {
  finger = e.pointerType === 'touch' ? { id: e.pointerId, x: e.clientX, y: e.clientY, is: 'new' } : null;
}
function move(e: PointerEvent) {
  if (finger?.is !== 'new' || e.pointerId !== finger.id) return;
  const x = Math.abs(e.clientX - finger.x),
    y = Math.abs(e.clientY - finger.y);
  if (Math.max(x, y) < SURE) return;
  finger.is = x > y ? 'mine' : 'passing';
  if (finger.is === 'mine') emit('update:modelValue', val(e));
  else back(e);
}
function up(e: PointerEvent) {
  if (finger?.is !== 'new' || e.pointerId !== finger.id) return;
  finger.is = 'mine';
  emit('update:modelValue', val(e));
}
/** The page has taken it to move itself */
function gone(e: PointerEvent) {
  if (finger?.is !== 'new' || e.pointerId !== finger.id) return;
  finger.is = 'passing';
  back(e);
}
function back(e: Event) {
  (e.target as HTMLInputElement).value = String(p.modelValue);
}
function input(e: Event) {
  if (!finger || finger.is === 'mine') emit('update:modelValue', val(e));
  else if (finger.is === 'passing') back(e);
}
function change(e: Event) {
  if (finger?.is === 'passing') back(e);
  else {
    // It is lifted: whatever happened with the finger, this is what was chosen
    if (finger?.is === 'new') emit('update:modelValue', val(e));
    emit('change', val(e));
  }
}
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
    @pointerdown="down"
    @pointermove="move"
    @pointerup="up"
    @pointercancel="gone"
    @keydown="finger = null"
    @input="input"
    @change="change"
  />
</template>
