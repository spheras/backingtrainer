<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { diary, dropSession, kids, rate } from '../core/state';
import type { PieceCard } from '../core/types';
import { moveName } from '../core/works';
/** What sounded to the end, and nobody said whether it was played: it is asked in its page, or it would wait unseen in the history */
const p = defineProps<{ of: PieceCard[] }>();
const l = computed(() =>
    kids.value
      ? []
      : diary.value.filter((s) => s.unsure && s.completed && p.of.some((c) => c.id === s.piece)),
  ),
  names = computed(() =>
    p.of
      .filter((c) => l.value.some((s) => s.piece === c.id))
      .map(moveName)
      .join(', '),
  );
async function say(played: boolean) {
  for (const s of l.value.slice()) await (played ? rate(s) : dropSession(s));
}
</script>
<template>
  <div v-if="l.length" class="panel q" role="status">
    <p>
      <b>{{
        of.length > 1
          ? t('{0}: it sounded to the end. Did you play it?', names)
          : t('It sounded to the end. Did you play it?')
      }}</b>
      {{ t('Until you say so it does not count.') }}
    </p>
    <div class="row">
      <button class="btn main" @click="say(true)">{{ t('I did play it') }}</button><button
        class="btn soft"
        @click="say(false)"
      >
        {{ t('I was only listening') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.q {
  margin: 0 0 16px;
  padding: 16px 20px;
}
p {
  margin: 0 0 12px;
}
.row {
  flex-wrap: wrap;
  gap: 10px;
}
</style>
