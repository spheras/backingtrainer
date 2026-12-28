<script setup lang="ts">
import { computed, ref } from 'vue';
import { lang, t } from '../../core/i18n';
import type { Session } from '../../core/types';
import { day } from '../../core/practice';
import { cardOf, hm } from '../../core/coach';
import { diary } from '../../core/state';
import { csv, minutes } from '../../core/stats';
import { saveFile } from '../../core/save';
import Icon from '../Icon.vue';
import SessionRow from '../SessionRow.vue';
/** Every session, by days, to put it right or take it away */
const emit = defineEmits<{ session: [Session]; add: [] }>();
const PAGE = 14,
  piece = ref(''),
  shown = ref(PAGE);
const title = (id: string) => cardOf(id)?.title ?? diary.value.find((s) => s.piece === id)?.title;
const played = computed(() =>
  [...new Set(diary.value.map((s) => s.piece))]
    .filter(Boolean)
    .map((id) => ({ id, title: title(id) || id }))
    .sort((a, b) => a.title.localeCompare(b.title, lang.value)),
);
const list = computed(() => diary.value.filter((s) => !piece.value || s.piece === piece.value));
const days = computed(() => {
  const m = new Map<string, Session[]>();
  for (const s of [...list.value].sort((a, b) => b.at - a.at)) {
    const k = day(s.at);
    m.set(k, [...(m.get(k) ?? []), s]);
  }
  return [...m].map(([key, l]) => ({ key, list: l, at: new Date(l[0].at) }));
});
const name = (d: Date) => {
  const k = Math.round((new Date().setHours(12, 0, 0, 0) - new Date(d).setHours(12, 0, 0, 0)) / 864e5),
    far = d.getFullYear() !== new Date().getFullYear();
  if (k === 0 || k === 1) return t(k ? 'Yesterday' : 'Today');
  const s = d.toLocaleDateString(lang.value, {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    ...(far ? { year: 'numeric' } : {}),
  });
  return s[0].toUpperCase() + s.slice(1);
};
const table = () =>
  saveFile(
    `tutti-${day(Date.now())}.csv`,
    // The mark at the beginning tells Excel that the accents are UTF-8
    '\ufeff' +
      csv(
        list.value.filter((s) => !s.unsure),
        cardOf,
        t,
        lang.value === 'es',
      ),
    'text/csv',
  );
</script>
<template>
  <div class="hi">
    <div class="tools">
      <button class="btn main" @click="emit('add')"><Icon name="plus" />{{ t('Add by hand') }}</button
      ><button class="btn soft" :aria-label="t('Save as a spreadsheet')" @click="table">
        <Icon name="download" />CSV
      </button>
      <select v-model="piece" :aria-label="t('Which work')" @change="shown = PAGE">
        <option value="">{{ t('Every work') }}</option>
        <option v-for="p in played" :key="p.id" :value="p.id">{{ p.title }}</option>
      </select>
    </div>
    <section v-for="d in days.slice(0, shown)" :key="d.key" class="panel">
      <h2>
        <span class="grow">{{ name(d.at) }}</span><span v-if="d.list.length > 1" class="num dim">{{
          hm(minutes(d.list.filter((s) => !s.unsure)))
        }}</span>
      </h2>
      <SessionRow v-for="s in d.list" :key="s.id" :session="s" @open="emit('session', s)" />
    </section>
    <button v-if="days.length > shown" class="btn soft more" @click="shown += PAGE">
      {{ t('Show earlier') }}
    </button>
  </div>
</template>
<style scoped>
.hi {
  max-width: 760px;
  margin-inline: auto;
}
.tools {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
}
.tools .main {
  flex: 1;
  padding: 0 12px;
  white-space: nowrap;
}
.tools select {
  flex: 1 1 220px;
  min-width: 0;
}
section {
  margin-bottom: 12px;
  padding-block: 16px 8px;
}
h2 {
  display: flex;
  align-items: baseline;
  gap: 12px;
  font-size: 19px;
}
h2 .num {
  font: 400 16px var(--body, inherit);
}
.more {
  width: 100%;
}
</style>
