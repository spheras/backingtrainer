<script setup lang="ts">
import { computed } from 'vue';
import type { System } from '../core/doing';
import Music from './Music.vue';
/** A page of music: its rows, one under another, on the same paper. On a phone, only those round the one that is being read. */
const p = defineProps<{
  rows: System[];
  size: number;
  /** the row where the eyes are, and how many there is room for */ row?: number;
  room?: number;
  at?: number;
  got?: number;
  light?: number[];
  sign?: 'clef' | 'key' | 'meter';
  how?: string[];
  touch?: boolean | 'bar';
  /** how each bar went */ each?: Record<number, 'ok' | 'no' | 'light'>;
}>();
const emit = defineEmits<{ tap: [note: number] }>();
/** the bars before each row, for those that are touched */
const before = (s: System) => p.rows.slice(0, p.rows.indexOf(s)).reduce((a, r) => a + r.of.bars.length, 0);
const view = computed(() => {
  const room = p.room ?? Infinity;
  if (p.rows.length <= room) return p.rows;
  const from = Math.max(0, Math.min(p.row ?? 0, p.rows.length - room));
  return p.rows.slice(from, from + room);
});
</script>
<template>
  <div class="lf">
    <Music
      v-for="s in view"
      :key="s.from"
      bare
      :of="s.of"
      :size="size"
      :at="at === undefined || at < s.from || at >= s.to ? -1 : at - s.from"
      :got="got === undefined ? undefined : got - s.from"
      :light="light?.map((x) => x - s.from)"
      :sign="sign"
      :how="how?.slice(s.from, s.to)"
      :touch="touch"
      :bars="each && Object.fromEntries(Object.entries(each).map(([k, v]) => [+k - before(s), v]))"
      @tap="emit('tap', $event + (touch === 'bar' ? before(s) : s.from))"
    />
  </div>
</template>
<style scoped>
.lf {
  display: grid;
  gap: 2px;
  padding: 10px 8px;
  border-radius: 18px;
  background: #fbf5e6;
}
</style>
