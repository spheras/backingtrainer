<script setup lang="ts">
import { computed, ref } from 'vue';
import { signed } from '../core/catalog';
import { playable } from '../core/games';
import { t } from '../core/i18n';
import { kids, pieces, states } from '../core/state';
import { mmss } from '../core/time';
import type { PieceCard } from '../core/types';
import Icon from './Icon.vue';
import Level from './Level.vue';
import Stars from './Stars.vue';
/** Which work to play a game with */
const props = defineProps<{
  /** stars won with it */ won: (c: PieceCard) => number;
  /** the ones to begin with, in order */ first?: string[];
}>();
defineEmits<{ choose: [c: PieceCard] }>();
const FEW = 24,
  search = ref(''),
  plain = (s: string) => s.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase(),
  /** What one has played goes first, and then what is easy and short */
  all = computed(() =>
    pieces.value
      .filter((c) => playable(c) && (!kids.value || c.kids))
      .map((c) => {
        const at = props.first?.indexOf(c.id) ?? -1;
        return {
          c,
          n:
            at >= 0
              ? at - 100
              : (states[c.id]?.plays ? 0 : 10) + c.level + (c.kids ? 0 : 1) + c.duration / 240,
        };
      })
      .sort((a, b) => a.n - b.n)
      .map((x) => x.c),
  ),
  list = computed(() => {
    const q = plain(search.value.trim());
    return (q ? all.value.filter((c) => plain(`${c.title} ${t(c.composer)}`).includes(q)) : all.value).slice(
      0,
      FEW,
    );
  });
</script>
<template>
  <label class="sr"
    ><Icon name="search" /><input v-model="search" type="search" :placeholder="t('Search')"
  /></label>
  <div class="panel ls">
    <button v-for="c in list" :key="c.id" class="row" @click="$emit('choose', c)">
      <i
        class="dot"
        :style="{ background: `linear-gradient(135deg, ${c.palette[0]}, ${c.palette[2]})` }"
      /><span class="grow"
        ><b>{{ c.title }}</b
        ><small>{{ [t(signed(c)), mmss(c.duration)].filter(Boolean).join(' · ') }}</small></span
      ><Stars v-if="won(c)" :n="won(c)" :size="18" /><Level v-else :n="c.level" />
    </button>
    <p v-if="!list.length" class="dim">{{ t('There is nothing with that name') }}</p>
  </div>
</template>
<style scoped>
.sr {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 16px;
  min-height: 52px;
  border-radius: 18px;
  background: var(--card);
}
.sr input {
  flex: 1;
  min-width: 0;
  min-height: 50px;
  background: none;
  border: 0;
  outline: 0;
  color: inherit;
  font: inherit;
}
.panel {
  margin: 0;
  padding: 6px 14px;
}
.dot {
  flex: none;
  width: 42px;
  height: 42px;
  border-radius: 13px;
}
.row {
  width: 100%;
  min-height: 60px;
  text-align: left;
}
b,
small {
  display: block;
}
small {
  color: var(--dim);
}
</style>
