<script setup lang="ts">
import { computed } from 'vue';
import { altered } from '../core/filter';
import { plural, t, tone } from '../core/i18n';
import { CLEF, FLAT, SHARP } from './glyphs';
/** The staff with the sharps or flats of a key, for whoever does not know them by heart. `fifths`: sharps, or flats if negative */
const p = defineProps<{ fifths: number }>();
const n = computed(() => Math.abs(p.fifths));
/** The line or space of each one, counted downwards from the top line */
const ROWS = { sharp: [0, 3, -1, 2, 5, 1, 4], flat: [4, 1, 5, 2, 6, 3, 7] };
const marks = computed(() => ROWS[p.fifths > 0 ? 'sharp' : 'flat'].slice(0, n.value));
const wide = computed(() => 940 + n.value * 178);
const says = computed(() =>
  n.value
    ? plural(n.value, p.fifths > 0 ? 'sharp' : 'flat', p.fifths > 0 ? 'sharps' : 'flats')
    : t('No sharps or flats'),
);
</script>
<template>
  <span class="ks">
    <svg :viewBox="`0 0 ${wide} 1500`" :style="{ aspectRatio: `${wide} / 1500` }" aria-hidden="true">
      <path v-for="k in 5" :key="k" class="line" :d="`M0 ${210 + k * 180}H${wide}`" />
      <path :d="CLEF" transform="translate(90 930) scale(.72 -.72)" />
      <path
        v-for="(row, k) in marks"
        :key="`${fifths}.${k}`"
        :d="fifths > 0 ? SHARP : FLAT"
        :transform="`translate(${735 + k * 178} ${390 + row * 90}) scale(.72 -.72)`"
      />
    </svg>
    <span class="says"
      ><b>{{ says }}</b
      ><span v-if="n">{{ altered(fifths).map(tone).join(' ') }}</span></span
    >
  </span>
</template>
<style scoped>
.ks {
  display: flex;
  align-items: center;
  gap: 14px;
}
svg {
  height: 80px;
  margin-left: -4px;
  fill: currentColor;
}
.line {
  stroke: currentColor;
  stroke-width: 15;
  opacity: 0.55;
}
.says {
  display: grid;
  font-size: 15px;
  line-height: 1.35;
  color: var(--dim);
}
.says b {
  font-weight: 600;
}
</style>
