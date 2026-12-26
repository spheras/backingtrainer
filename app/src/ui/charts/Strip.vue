<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
/** A work from its first bar to its last, brighter where mistakes were heard. A long one goes on several lines, as its score does. */
const p = defineProps<{ bad: number[] }>();
const sel = defineModel<[number, number] | null>({ required: true });
const PER = 4,
  top = computed(() => Math.max(1, ...p.bad));
/** Bars are too narrow for a finger one by one: they are chosen four by four, as a phrase */
const groups = computed(() =>
  Array.from({ length: Math.ceil(p.bad.length / PER) }, (_, g) => ({
    a: g * PER,
    z: Math.min(p.bad.length, (g + 1) * PER) - 1,
    bars: p.bad.slice(g * PER, (g + 1) * PER),
  })),
);
</script>
<template>
  <div class="sp">
    <button
      v-for="g in groups"
      :key="g.a"
      :aria-pressed="sel?.[0] === g.a"
      :aria-label="`${t('Bars {0}–{1}', g.a + 1, g.z + 1)}: ${t(
        '{0} mistakes heard',
        g.bars.reduce((a, x) => a + x, 0),
      )}`"
      @click="sel = [g.a, g.z]"
    >
      <span class="b"
        ><i
          v-for="(n, k) in g.bars"
          :key="k"
          :style="{ '--k': n ? 25 + (75 * n) / top + '%' : '0%' }" /></span
      ><small class="num">{{ g.a + 1 }}</small>
    </button>
  </div>
</template>
<style scoped>
.sp {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(62px, 1fr));
  gap: 4px 2px;
}
button {
  min-height: 48px;
  display: grid;
  align-content: center;
  gap: 3px;
  text-align: left;
  border-radius: 8px;
}
.b {
  display: flex;
  gap: 2px;
  height: 22px;
}
i {
  flex: 1;
  border-radius: 2px;
  max-width: 15px;
  background: color-mix(in srgb, var(--coral) var(--k), color-mix(in srgb, var(--ink) 12%, var(--card)));
}
small {
  font-size: 13px;
  line-height: 1;
  color: var(--dim);
}
[aria-pressed='true'] {
  background: color-mix(in srgb, var(--ink) 12%, #0000);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--ink) 12%, #0000);
}
</style>
