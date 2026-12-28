<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { foreign, possible } from '../core/instruments';
import { settings } from '../core/state';
import { instrument, show, teachers } from '../core/teachers';
import type { PieceCard } from '../core/types';
import Icon from './Icon.vue';
import { drawn } from './instruments';
import Sheet from './Sheet.vue';
import Toggle from './Toggle.vue';
/** Each instrument has its own works. Here one chooses of which others they are shown too, if they can be played on the one at hand. */
const p = defineProps<{ pieces: PieceCard[] }>(),
  open = ref(false),
  /** All those that somebody teaches, with or without a class with them, and also without works yet: a list that left some out seemed broken */
  all = computed(() => {
    const m = new Map<
      string,
      { id: string; by: string; title: string; pic?: string; n: number; own: number }
    >();
    for (const { id: by, instrument: i } of teachers.value)
      if (i.id !== instrument.value.id && !m.has(i.id))
        m.set(i.id, { id: i.id, by, title: i.title, pic: drawn(i.id, by), n: 0, own: 0 });
    for (const c of p.pieces) {
      const y = m.get(foreign(c)?.instrument.id ?? '');
      if (!y) continue;
      y.own++;
      if (possible(c)) y.n++;
    }
    return [...m.values()].sort((a, b) => b.n - a.n);
  }),
  on = computed(() => all.value.filter((x) => settings.beyond.includes(x.id)));
watch(all, (l) => l.forEach((x) => void show(x.by)), { immediate: true });
const says = ({ n, own }: { n: number; own: number }) =>
  n === 1
    ? t('1 work that you can play')
    : n
      ? t('{0} works that you can play', n)
      : own
        ? t('None of its works can be played on yours')
        : t(
            'It has no works of its own yet: it plays the ones that are for everybody, which you already see',
          );
const set = (id: string, yes: boolean) =>
  (settings.beyond = [...settings.beyond.filter((x) => x !== id), ...(yes ? [id] : [])]);
</script>
<template>
  <button v-if="all.length" class="o press" @click="open = true">
    <i v-for="x in on.length ? on : all" :key="x.id" :class="{ off: !on.length }"
      ><img v-if="x.pic" :src="x.pic" alt=""
    /></i>
    <span class="grow"
      ><b>{{ t('Works for other instruments') }}</b
      ><small>{{
        on.length ? on.map((x) => `${x.title} (${x.n})`).join(', ') : t('They are not shown')
      }}</small></span
    ><Icon name="next" :size="18" />
  </button>
  <Sheet v-if="open" :title="t('Works for other instruments')" @close="open = false">
    <p class="dim">
      {{
        t(
          'Each instrument has its own works. Tick the others that you want to see too, even without a class in them: only what can be played on yours will come, each work with the picture of its instrument.',
        )
      }}
    </p>
    <div v-for="x in all" :key="x.id" class="one">
      <i><img v-if="x.pic" :src="x.pic" alt="" /></i
      ><Toggle
        :model-value="settings.beyond.includes(x.id)"
        :label="x.title"
        :note="says(x)"
        @update:model-value="set(x.id, $event)"
      />
    </div>
  </Sheet>
</template>
<style scoped>
.o {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 56px;
  margin-bottom: 12px;
  padding: 6px 16px 6px 8px;
  border-radius: 20px;
  background: var(--card);
  text-align: left;
}
.o b,
.o small {
  display: block;
}
.o b {
  font-weight: 600;
}
.o small {
  color: var(--dim);
  font-size: 15px;
}
img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
i {
  width: 44px;
  height: 44px;
  padding: 5px;
  border-radius: 50%;
  background: #f7f0dd;
  flex: none;
}
.off {
  opacity: 0.55;
}
.one {
  display: flex;
  align-items: center;
  gap: 14px;
}
p {
  margin: 0 0 12px;
}
</style>
