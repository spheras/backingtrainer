<script setup lang="ts">
import { computed, ref } from 'vue';
import { Luck } from '../../core/exam';
import { t } from '../../core/i18n';
import { look, teacherId, type Page } from '../../core/teachers';
/** Cards out of order: the first one is touched first, and so on */
const p = defineProps<{ of: NonNullable<Page['order']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
let l = p.of.map((_, i) => i);
const luck = new Luck(Math.random);
for (let k = 0; k < 20 && l.every((x, i) => x === i); k++) l = luck.mix(l);
const at = ref(0),
  no = ref<number>(),
  all = computed(() => l.map((i) => ({ i, ...p.of[i] }))),
  pic = (x?: string) => x && look(teacherId.value, x);
function pick(i: number) {
  if (i < at.value) return;
  if (i !== at.value) {
    no.value = i;
    return emit('say', at.value ? t('Something else comes before that.') : t('That is not the first thing.'));
  }
  no.value = undefined;
  at.value++;
  const end = at.value >= p.of.length;
  emit('say', end ? t('Everything in its place!') : '', end);
  if (end) emit('done');
}
</script>
<template>
  <div class="dg">
    <p class="dim">{{ t('Touch them in order: what comes first?') }}</p>
    <div class="cs" :class="{ pics: all.some((c) => c.picture) }">
      <button v-for="c in all" :key="c.i" :class="{ ok: c.i < at, no: c.i === no }" @click="pick(c.i)">
        <b aria-hidden="true">{{ c.i < at ? c.i + 1 : '' }}</b>
        <img v-if="pic(c.picture)" :src="pic(c.picture)" alt="" />
        <span>{{ c.says }}</span>
      </button>
    </div>
  </div>
</template>
<style scoped>
.dim {
  text-align: center;
}
.cs {
  display: grid;
  gap: 12px;
}
.pics {
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
}
button {
  display: grid;
  grid-template-columns: 40px 1fr;
  align-items: center;
  gap: 12px;
  min-height: 64px;
  padding: 10px 16px 10px 12px;
  border-radius: 22px;
  background: var(--card);
  box-shadow: inset 0 0 0 2px var(--line);
  text-align: left;
  font-size: 18px;
  font-weight: 600;
  line-height: 1.3;
  transition: background-color 0.2s;
}
.pics button {
  align-content: start;
}
.pics span,
.pics img {
  grid-column: 1 / -1;
}
.pics img {
  width: 100%;
  border-radius: 14px;
}
b {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 20px;
  box-shadow: inset 0 0 0 2px var(--line);
  font: 800 20px/1 var(--display);
}
.ok b {
  background: var(--amber);
  color: var(--on);
  box-shadow: none;
}
.ok {
  background: var(--card2);
}
.no {
  opacity: 0.5;
}
</style>
