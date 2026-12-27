<script setup lang="ts">
import { onBeforeUnmount, onMounted } from 'vue';
import { t, tone } from '../core/i18n';
/** Seven white keys and five black ones, as wide as the screen: what is asked is which note it is, and in which octave does not matter */
const p = defineProps<{
  /** the one that was touched and was not it, and the one that is */ no?: number;
  lit?: number;
}>();
const emit = defineEmits<{ tap: [pc: number] }>();
const WHITE = [0, 2, 4, 5, 7, 9, 11],
  NAMES = 'CDEFGAB',
  /** each black one, over the line after this white one */ BLACK: [pc: number, after: number][] = [
    [1, 1],
    [3, 2],
    [6, 4],
    [8, 5],
    [10, 6],
  ],
  BLACKS = ['C♯/D♭', 'D♯/E♭', 'F♯/G♭', 'G♯/A♭', 'A♯/B♭'],
  /** the keys of a computer, as they lie on it */ CODES =
    'KeyA KeyW KeyS KeyE KeyD KeyF KeyT KeyG KeyY KeyH KeyU KeyJ'.split(' ');
const how = (pc: number) => ({ no: p.no === pc, lit: p.lit === pc });
const said = (x: string) => x.split('/').map(tone).join(' / ');
function key(e: KeyboardEvent) {
  const pc = CODES.indexOf(e.code);
  if (pc < 0 || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  e.preventDefault();
  emit('tap', pc);
}
onMounted(() => window.addEventListener('keydown', key));
onBeforeUnmount(() => window.removeEventListener('keydown', key));
</script>
<template>
  <div class="ok" role="group" :aria-label="t('Keyboard')" @contextmenu.prevent>
    <button
      v-for="(pc, i) in WHITE"
      :key="pc"
      class="w"
      :class="how(pc)"
      @pointerdown.prevent="emit('tap', pc)"
      @keydown.enter.prevent="emit('tap', pc)"
    >
      {{ tone(NAMES[i]) }}</button><button
      v-for="([pc, k], i) in BLACK"
      :key="pc"
      class="b"
      :class="how(pc)"
      :style="{ left: `${(k * 100) / 7}%` }"
      :aria-label="said(BLACKS[i])"
      @pointerdown.prevent="emit('tap', pc)"
      @keydown.enter.prevent="emit('tap', pc)"
    />
  </div>
</template>
<style scoped>
.ok {
  position: relative;
  display: flex;
  gap: 3px;
  height: clamp(150px, 25vh, 230px);
  padding: 6px 4px 4px;
  border-radius: 18px;
  background: #17171c;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}
.w {
  display: flex;
  flex: 1;
  min-width: 0;
  align-items: flex-end;
  justify-content: center;
  padding-bottom: 12px;
  border-radius: 4px 4px 12px 12px;
  background: linear-gradient(#efe9dc, #fffdf6);
  color: #3a332a;
  font: 700 18px/1 var(--display);
}
.b {
  position: absolute;
  top: 6px;
  width: 11.6%;
  min-width: 40px;
  height: 56%;
  transform: translateX(-50%);
  border-radius: 3px 3px 9px 9px;
  background: linear-gradient(#34343d, #101014);
  box-shadow: 0 5px 8px #0007;
}
.w:active {
  background: #ffd98a;
}
.b:active {
  background: #a9700f;
}
.w.lit {
  background: linear-gradient(#ffe3a6, #ffc247);
}
.b.lit {
  background: linear-gradient(#ffc247, #c67a0b);
}
.w.no {
  background: linear-gradient(#ffb9a6, #ff8a6b);
}
.b.no {
  background: linear-gradient(#d2583a, #8a2f1b);
}
</style>
