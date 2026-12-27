<script setup lang="ts">
import { t } from '../core/i18n';
import { go } from '../core/nav';
import type { Ladder } from '../core/ladder';
import { LEVELS } from '../core/practice';
import { practice } from '../core/training';
import type { PieceCard } from '../core/types';
import Cover from './Cover.vue';
import Icon from './Icon.vue';
/** A few works, one under another, to be opened, or to be read at once with a finger (`read`: for which rung) */
const p = defineProps<{ of: PieceCard[]; read?: { ladder: Ladder; rung: number } }>();
const open = (piece: string) => void go(p.read ? practice(p.read.ladder, p.read.rung, { piece }) : { piece });
</script>
<template>
  <button v-for="c in of" :key="c.id" class="row wr" @click="open(c.id)">
    <span class="ar"><Cover :card="c" now /></span
    ><span class="grow"
      ><b>{{ c.title }}</b
      ><small>{{ [c.composer, t(LEVELS[c.level])].filter(Boolean).join(' · ') }}</small></span
    ><Icon name="next" :size="20" />
  </button>
</template>
<style scoped>
.wr {
  width: 100%;
  min-height: 64px;
  text-align: left;
}
.ar {
  flex: none;
  width: 48px;
  height: 48px;
  overflow: hidden;
  border-radius: 12px;
}
.ar :deep(svg) {
  width: 100%;
  height: 100%;
}
b,
small {
  display: block;
}
b {
  font-weight: 600;
}
small {
  color: var(--dim);
  font-size: 15px;
}
svg {
  flex: none;
}
</style>
