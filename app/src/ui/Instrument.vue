<script lang="ts">
/** Outlines of the instruments, standing up in a box of 48; most are then laid down on their side */
const D: Record<string, [string, number?]> = {
  Flauta: [
    'M22 3h4q1.500 0 1.500 1.500v39Q27.500 45 26 45h-4q-1.500 0-1.500-1.500v-39Q20.500 3 22 3ZM20.500 14h7M20.500 34h7M24 9.500v.01M24 19v.01M24 23.500v.01M24 28v.01M24 38.500v.01',
    42,
  ],
  'Flauta de pico': [
    'M22 3h4l2 8v26l2 8H18l2-8V11ZM20 15h8M22.500 10.500h3M24 20v.01M24 24v.01M24 28v.01M24 32v.01M24 36v.01',
    42,
  ],
  Oboe: [
    'M24 2v6M22 8h4l1.500 28q.5 5 3 9h-13q2.500-4 3-9ZM20.500 34h7M24 14v.01M24 18.500v.01M24 23v.01M24 27.500v.01',
    42,
  ],
  Clarinete: [
    'M22.800 3h2.400l1.800 9v22q.5 7 6 11H15q5.500-4 6-11V12ZM21 12h6M21 34h6M24 17v.01M24 21.500v.01M24 26v.01M24 30v.01',
    42,
  ],
  Violín: [
    'M24 3v17M21.500 4.500h5M24 16c5.500 0 8 2.500 7.500 6.500-.3 2.500-2.500 3-2.500 5s3.500 3 4 7.500C33.600 41 29.500 45 24 45s-9.600-4-9-10c.5-4.500 4-5.500 4-7.500s-2.200-2.500-2.500-5C16 18.500 18.500 16 24 16ZM19.500 28v5M28.500 28v5M21.500 38h5',
    42,
  ],
  Trompeta: [
    'M3 17v4M3 19h29c6 0 9-3 13-8v16c-4-5-7-8-13-8M12 19a7.500 7.500 0 0 0 0 15h16a7.500 7.500 0 0 0 0-15M15.500 12v16M20.500 12v16M25.500 12v16M13.500 12h4M18.500 12h4M23.500 12h4',
  ],
  'Saxo alto': [
    'M8 11l5-5q2-1.500 5-1 4 .8 4.500 6l1.500 18q.5 5 4 5t4-5l.5-8H28.500M32.500 21l8-3-1.500 13q-1 13-11 13T17 31L15.500 12.500q-.3-2.500-2-1.500l-3 2.500ZM19.700 16v.01M20.200 21v.01M20.700 26v.01',
  ],
};
D['Saxo tenor'] = D['Saxo alto'];
</script>
<script setup lang="ts">
defineProps<{ name: string; size?: number }>();
</script>
<template>
  <svg
    v-if="D[name]"
    :width="size ?? 40"
    :height="size ?? 40"
    viewBox="0 0 48 48"
    aria-hidden="true"
    fill="none"
    stroke="currentColor"
    stroke-width="2.200"
    stroke-linecap="round"
    stroke-linejoin="round"
    style="flex: none"
  >
    <path :d="D[name][0]" :transform="D[name][1] ? `rotate(${D[name][1]} 24 24)` : undefined" />
  </svg>
</template>
