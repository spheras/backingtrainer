<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
import { NEED, type Climb } from '../../core/ladder';
/** How far one is in a rung: whole pages that came out, and on how many days */
const p = defineProps<{ of: Climb }>();
const pages = computed(() => Math.min(p.of.clean, NEED.clean)),
  days = computed(() => Math.min(p.of.days, NEED.days));
</script>
<template>
  <div class="cl">
    <span class="bars" aria-hidden="true"
      ><i v-for="i in NEED.clean" :key="i" :class="{ ok: i <= pages }" /></span
    ><small class="num">{{ t('{0} of {1} clean pages', pages, NEED.clean) }}</small
    ><small class="num">{{ t('on {0} of {1} days', days, NEED.days) }}</small>
  </div>
</template>
<style scoped>
.cl {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 18px;
}
.bars {
  display: flex;
  flex: 1 0 100%;
  gap: 6px;
}
.bars i {
  flex: 1;
  height: 9px;
  border-radius: 5px;
  background: var(--card2);
  box-shadow: inset 0 0 0 1px var(--line);
}
.bars .ok {
  background: var(--teal);
}
small {
  color: var(--dim);
  font-size: 15px;
}
</style>
