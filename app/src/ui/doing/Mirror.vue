<script setup lang="ts">
import { ref } from 'vue';
import { t } from '../../core/i18n';
import Icon from '../Icon.vue';
/** What one looks at oneself, in a mirror or with somebody, and ticks */
const p = defineProps<{ of: string[] }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const on = ref<number[]>([]);
function tick(i: number) {
  on.value = on.value.includes(i) ? on.value.filter((x) => x !== i) : [...on.value, i];
  if (on.value.length < p.of.length) return;
  emit('say', t('All of it! That is how it is done.'), true);
  emit('done');
}
</script>
<template>
  <div class="dg">
    <button v-for="(x, i) in of" :key="i" role="checkbox" :aria-checked="on.includes(i)" @click="tick(i)">
      <i><Icon v-if="on.includes(i)" name="check" :size="24" /></i><span>{{ x }}</span>
    </button>
  </div>
</template>
<style scoped>
button {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 66px;
  padding: 10px 18px 10px 14px;
  border-radius: 22px;
  background: var(--card);
  box-shadow: inset 0 0 0 2px var(--line);
  text-align: left;
  font-size: 19px;
  font-weight: 600;
  line-height: 1.3;
}
i {
  flex: none;
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 14px;
  box-shadow: inset 0 0 0 2.5px var(--dim);
}
[aria-checked='true'] i {
  background: var(--teal);
  color: #082019;
  box-shadow: none;
}
</style>
