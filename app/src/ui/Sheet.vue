<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref } from 'vue';
/** A panel that slides up over the screen. Closes with the gesture, the backdrop or Escape. */
defineProps<{ title?: string }>();
const emit = defineEmits<{ close: [] }>();
const el = ref<HTMLDialogElement>();
let y0: number | null = null,
  dy = 0;
onMounted(() => el.value!.showModal());
onBeforeUnmount(() => el.value?.close());
function shut() {
  el.value?.classList.add('bye');
  setTimeout(() => emit('close'), 190);
}
function down(e: PointerEvent) {
  y0 = e.clientY;
  (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
}
function move(e: PointerEvent) {
  if (y0 !== null && el.value) {
    dy = Math.max(0, e.clientY - y0);
    el.value.style.translate = `0 ${dy}px`;
  }
}
function up() {
  if (y0 === null || !el.value) return;
  y0 = null;
  if (dy > 90) shut();
  else {
    el.value.style.translate = '';
  }
  dy = 0;
}
defineExpose({ shut });
</script>
<template>
  <Teleport to="body">
    <dialog ref="el" :aria-label="title" @cancel.prevent="shut" @click.self="shut">
      <div class="in">
        <div class="grab" @pointerdown="down" @pointermove="move" @pointerup="up" @pointercancel="up">
          <i />
        </div>
        <h2 v-if="title">{{ title }}</h2>
        <slot />
      </div>
    </dialog>
  </Teleport>
</template>
<style scoped>
dialog {
  position: fixed;
  inset: auto 0 0;
  margin: 0 auto;
  width: min(640px, 100%);
  max-width: none;
  max-height: calc(100vh - 24px - var(--st));
  max-height: calc(100dvh - 24px - var(--st));
  padding: 0;
  border: 0;
  border-radius: 28px 28px 0 0;
  background: var(--bg2);
  color: var(--ink);
  overflow: auto;
  overscroll-behavior: contain;
  animation: up 0.34s var(--ease);
  transition: translate 0.2s var(--ease);
}
.in {
  padding: 0 22px calc(24px + var(--sb));
}
h2 {
  font-size: 26px;
  margin-bottom: 16px;
}
.grab {
  height: 30px;
  display: grid;
  place-items: center;
  touch-action: none;
  margin: 0 -22px;
  cursor: grab;
}
.grab i {
  width: 44px;
  height: 5px;
  border-radius: 3px;
  background: rgb(var(--ink-rgb) / 25%);
}
dialog::backdrop {
  background: #04101599;
  animation: fade 0.25s;
}
dialog.bye {
  animation: dn 0.2s ease-in both;
}
dialog.bye::backdrop {
  opacity: 0;
  transition: opacity 0.2s;
}
@keyframes up {
  from {
    transform: translateY(100%);
  }
}
@keyframes dn {
  to {
    transform: translateY(100%);
  }
}
@keyframes fade {
  from {
    opacity: 0;
  }
}
@media (min-width: 700px) and (min-height: 600px) {
  dialog {
    inset: 0;
    margin: auto;
    height: fit-content;
    border-radius: 28px;
    animation-name: pop;
  }
  dialog.bye {
    animation-name: unpop;
  }
}
@keyframes pop {
  from {
    transform: translateY(30px) scale(0.97);
    opacity: 0;
  }
}
@keyframes unpop {
  to {
    transform: translateY(20px);
    opacity: 0;
  }
}
</style>
