<script lang="ts">
const P: Record<string, string> = {
  play: 'M8 5.2v13.6c0 .9 1 1.5 1.8 1L20.4 13a1.2 1.2 0 0 0 0-2L9.8 4.200c-.8-.5-1.8.1-1.8 1Z',
  pause: 'M7 5h3.400v14H7zM13.600 5H17v14h-3.400z',
};
const L: Record<string, string> = {
  back: 'M15 5l-7 7 7 7',
  close: 'M6 6l12 12M18 6L6 18',
  search: 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14ZM16.200 16.200L21 21',
  library: 'M4 5v14M8.500 5v14M13 5.500l5.500 13.200M13 5.500l3-1.100 5.200 13.200-3 1.100',
  progress: 'M5 20v-6M12 20V4M19 20v-9',
  tuner: 'M4 17a9 9 0 0 1 16 0M12 17l3.500-7M12 17h.01',
  settings:
    'M4 7h9M18 7h2M4 17h2M11 17h9M15.500 9.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5ZM8.500 19.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5Z',
  heart:
    'M12 20s-7.500-4.600-7.500-10A4.300 4.300 0 0 1 12 7.300 4.300 4.300 0 0 1 19.500 10c0 5.400-7.500 10-7.500 10Z',
  swap: 'M8 20V4M4 8l4-4 4 4M16 4v16M12 16l4 4 4-4',
  follow: 'M3 12h11M10 7.500l4.500 4.500-4.500 4.500M19.500 5v14',
  loop: 'M17 3l3 3-3 3M4 11V9a3 3 0 0 1 3-3h13M7 21l-3-3 3-3M20 13v2a3 3 0 0 1-3 3H4',
  volume: 'M4 10v4h3.500L12 18V6L7.500 10H4ZM16 9a4.500 4.500 0 0 1 0 6M18.500 6.500a8 8 0 0 1 0 11',
  mute: 'M4 10v4h3.500L12 18V6L7.500 10H4ZM16 9.500l5 5M21 9.500l-5 5',
  class:
    'M4 5h16v11H11l-4 4v-4H4zM9 12.500V8.500l5-1v4M9 12.500a1 1 0 1 1-2 0 1 1 0 0 1 2 0ZM14 11.500a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z',
  metronome: 'M9 3h6l4 18H5L9 3ZM7 14h10M12 14l6-9',
  spark: 'M12 3v5M12 16v5M3 12h5M16 12h5M6 6l3 3M15 15l3 3M18 6l-3 3M9 15l-3 3',
  start: 'M18 6v12l-8-6 8-6ZM6 6v12',
  speaker: 'M7 3h10v18H7zM12 17a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM12 7h.01',
  speed: 'M4 18a9 9 0 1 1 16 0M12 15l4-6',
  plus: 'M12 5v14M5 12h14',
  minus: 'M5 12h14',
  check: 'M5 12.500l4.500 4.500L19 7.500',
  ear: 'M7 10a5 5 0 0 1 10 0c0 3.500-3.500 4-3.500 7a2.800 2.800 0 0 1-5.200 1.400M10 10a2 2 0 0 1 4 0',
  download: 'M12 4v11M7.500 11l4.500 4.500 4.500-4.500M5 20h14',
  trash: 'M5 7h14M9 7V4h6v3M7 7l1 13h8l1-13',
  user: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM4.500 20a7.500 7.500 0 0 1 15 0',
  music:
    'M9 18V6l10-2v12M9 18a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0ZM19 16a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0Z',
  mic: 'M12 15a3 3 0 0 0 3-3V6a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3ZM5.500 12a6.500 6.500 0 0 0 13 0M12 18.500V22',
  filter: 'M4 6h16M7 12h10M10 18h4',
  next: 'M9 5l7 7-7 7',
  finger:
    'M9 12V5a1.7 1.7 0 0 1 3.4 0v5.500l5 1.100a2.300 2.300 0 0 1 1.800 2.600l-.7 4.200A3.200 3.200 0 0 1 15.300 21h-3.200a4 4 0 0 1-3-1.400L4.800 14.600a1.500 1.500 0 0 1 2.200-2L9 14.500',
  nomusic: 'M9 14V6l10-2v9M9 18a2.500 2.500 0 1 1-5 0 2.500 2.500 0 0 1 5 0ZM9 18v-1M4 4l16 16',
  pencil: 'M4 20l1-4.5L16 4.5a2.1 2.1 0 0 1 3 0l.5.5a2.1 2.1 0 0 1 0 3L8.5 19 4 20ZM14 6.5l3.5 3.5',
  undo: 'M9 5L4 10l5 5M4 10h10a5.5 5.5 0 0 1 0 11h-3',
  redo: 'M15 5l5 5-5 5M20 10H10a5.5 5.5 0 0 0 0 11h3',
  text: 'M5 7V5h14v2M12 5v14M9 19h6',
  moon: 'M20 14.500A8.500 8.500 0 0 1 9.500 4a8.500 8.500 0 1 0 10.500 10.500Z',
  file: 'M6 3h8l4 4v14H6zM14 3v4h4',
  more: 'M5 12h.01M12 12h.01M19 12h.01',
  share: 'M12 15V3M8 6.500L12 3l4 3.500M7 10H5v11h14V10h-2',
  up: 'M12 20V4M5.500 10.500L12 4l6.500 6.500',
  down: 'M12 4v16M5.500 13.500L12 20l6.500-6.500',
  fork: 'M12 14v8M8 2v7.500a4 4 0 0 0 8 0V2',
  full: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',
};
</script>
<script setup lang="ts">
defineProps<{ name: string; size?: number; fill?: boolean }>();
</script>
<template>
  <svg
    :width="size ?? 24"
    :height="size ?? 24"
    viewBox="0 0 24 24"
    aria-hidden="true"
    :fill="P[name] || fill ? 'currentColor' : 'none'"
    :stroke="P[name] ? 'none' : 'currentColor'"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    style="flex: none"
  >
    <path :d="P[name] ?? L[name]" />
  </svg>
</template>
