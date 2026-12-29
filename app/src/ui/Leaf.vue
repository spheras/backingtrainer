<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { t } from '../core/i18n';
import type { System } from '../core/doing';
import Icon from './Icon.vue';
import Music from './Music.vue';
/** A page of music: its rows, one under another, on the same paper. On a phone, only those round the one that is being read, and buttons
 *  to look at the rest. */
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
const fits = computed(() => Math.min(p.room ?? Infinity, p.rows.length)),
  last = computed(() => p.rows.length - fits.value),
  /** where the eyes have gone by themselves, until the music goes on */ turned = ref<number>(),
  from = computed(() => Math.max(0, Math.min(turned.value ?? p.row ?? 0, last.value))),
  view = computed(() => p.rows.slice(from.value, from.value + fits.value));
watch(
  () => [p.row, p.at],
  () => (turned.value = undefined),
);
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
    <div v-if="last" class="tn">
      <button :disabled="!from" :aria-label="t('The lines before')" @click="turned = from - fits">
        <Icon name="back" />
      </button>
      <span>{{ t('Lines {0} to {1} of {2}', from + 1, from + fits, rows.length) }}</span>
      <button :disabled="from >= last" :aria-label="t('The lines after')" @click="turned = from + fits">
        <Icon name="next" />
      </button>
    </div>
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
.tn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: #5a5347;
  font-size: 15px;
}
.tn button {
  display: grid;
  place-items: center;
  width: 48px;
  height: 44px;
  border-radius: 14px;
  background: #ece2c8;
  color: #17324d;
}
.tn button:disabled {
  opacity: 0.35;
}
</style>
