<script setup lang="ts">
import { computed } from 'vue';
import { figure, type Mark } from '../core/audition';
import { t } from '../core/i18n';
/** What a mark is made of: the notes, their moment, and the speed */
const p = defineProps<{ of: Mark }>();
const rows = computed(() => [
  { name: t('The notes'), at: p.of.notes / 10, says: figure(p.of.notes) },
  ...(p.of.time === null
    ? []
    : [{ name: t('In their moment'), at: p.of.time / 10, says: figure(p.of.time) }]),
  { name: t('Speed'), at: Math.min(1, p.of.rate), says: `${Math.round(p.of.rate * 100)} %` },
]);
</script>
<template>
  <dl class="mb">
    <div v-for="r in rows" :key="r.name">
      <dt>{{ r.name }}</dt>
      <dd class="num">{{ r.says }}</dd>
      <i aria-hidden="true"><i :style="{ transform: `scaleX(${r.at})` }" /></i>
    </div>
  </dl>
</template>
<style scoped>
.mb {
  display: grid;
  gap: 12px;
  margin: 18px 0 0;
}
div {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 5px 10px;
}
dd {
  margin: 0;
  font-weight: 700;
}
i {
  display: block;
  grid-column: 1 / -1;
  height: 7px;
  border-radius: 4px;
  background: var(--card2);
  overflow: hidden;
}
i i {
  height: 100%;
  background: var(--teal);
  transform-origin: left;
}
</style>
