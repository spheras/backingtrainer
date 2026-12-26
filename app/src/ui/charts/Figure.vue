<script setup lang="ts">
import type { Figure } from '../../core/stats';
/** A note or a rest on a stave whose lines are 6 apart, the first one at 13 */
defineProps<{ name: Figure }>();
const stem = 'M27.2 24.200V5.500';
</script>
<template>
  <svg viewBox="0 0 44 48" width="44" height="48" aria-hidden="true">
    <g v-if="name === 'rest'" fill="currentColor">
      <path
        d="M19.500 14.200l6.300 7.300c-2.700 2.400-2.600 4.500.6 8.200l-.6.700c-3.500-1.500-5.400.4-2.600 4l-.6.500c-5.100-4-3.700-8 1-6.700l-5.100-5.900c3-2.600 2.900-4.400.4-7.500z"
      />
    </g>
    <g v-else-if="name === 'whole'">
      <ellipse cx="22" cy="25.500" rx="7.200" ry="4.500" fill="currentColor" />
      <ellipse
        cx="22"
        cy="25.500"
        rx="3"
        ry="3.900"
        fill="var(--hole, var(--card))"
        transform="rotate(-30 22 25.500)"
      />
    </g>
    <g v-else-if="name !== 'none'">
      <path :d="stem" stroke="currentColor" stroke-width="1.800" stroke-linecap="round" />
      <path
        v-if="name === 'eighth'"
        d="M27.200 5.500c.4 5.200 7.300 6.300 4.700 14.500 1-5-1.900-7.300-4.700-8.300z"
        fill="currentColor"
      />
      <g transform="rotate(-22 22 25.500)">
        <ellipse cx="22" cy="25.500" rx="5.700" ry="4.200" fill="currentColor" />
        <ellipse
          v-if="name === 'half'"
          cx="22"
          cy="25.500"
          rx="4.500"
          ry="1.900"
          fill="var(--hole, var(--card))"
        />
      </g>
    </g>
  </svg>
</template>
