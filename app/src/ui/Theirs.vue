<script setup lang="ts">
import { computed, watch } from 'vue';
import { t } from '../core/i18n';
import { foreign, moved, possible } from '../core/instruments';
import { show } from '../core/teachers';
import type { PieceCard } from '../core/types';
import Icon from './Icon.vue';
import { drawn } from './instruments';
/** On a piece that was made for another instrument, the picture of it, and in its corner whether the page is as it was or moved to fit in this one, or cannot be played on it */
const p = defineProps<{ card: PieceCard; part?: 1 | 2 }>(),
  whose = computed(() => foreign(p.card)),
  never = computed(() => !possible(p.card)),
  page = computed(() => moved(p.card, p.part).page),
  title = computed(() => t('For {0}', whose.value?.instrument.title.toLowerCase() ?? ''));
watch(whose, (x) => x && void show(x.id), { immediate: true });
</script>
<template>
  <span v-if="whose" class="theirs" role="img" :aria-label="title" :title="title"
    ><b
      ><img
        v-if="drawn(whose.instrument.id, whose.id)"
        :src="drawn(whose.instrument.id, whose.id)"
        alt="" /></b
    ><i :class="{ page, never }"
      ><Icon :name="never ? 'close' : page > 0 ? 'up' : page < 0 ? 'down' : 'check'" :size="13" /></i
  ></span>
</template>
<style scoped>
.theirs {
  position: relative;
  display: block;
  width: 40px;
  height: 40px;
  flex: none;
}
b {
  display: block;
  height: 100%;
  padding: 5px;
  border-radius: 50%;
  background: #f7f0dd;
}
img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
i {
  position: absolute;
  right: -4px;
  bottom: -4px;
  display: grid;
  place-items: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--teal);
  color: #07161c;
}
i.page {
  background: var(--amber);
}
i.never {
  background: #b3261e;
  color: #fff;
}
</style>
