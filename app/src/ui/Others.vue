<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { t } from '../core/i18n';
import { foreign, possible } from '../core/instruments';
import { settings } from '../core/state';
import { show } from '../core/teachers';
import type { PieceCard } from '../core/types';
import Icon from './Icon.vue';
import { drawn } from './instruments';
import Sheet from './Sheet.vue';
import Toggle from './Toggle.vue';
/** Each instrument has its own works. Here one chooses of which others they are shown too, if they can be played on the one at hand. */
const p = defineProps<{ pieces: PieceCard[] }>(),
  open = ref(false),
  all = computed(() => {
    const m = new Map<string, { id: string; by: string; title: string; pic?: string; n: number }>();
    for (const c of p.pieces) {
      const x = foreign(c);
      if (!x || !possible(c)) continue;
      const { id, title } = x.instrument,
        y = m.get(id) ?? { id, by: x.id, title, pic: drawn(id, x.id), n: 0 };
      y.n++;
      m.set(id, y);
    }
    return [...m.values()];
  }),
  on = computed(() => all.value.filter((x) => settings.beyond.includes(x.id)));
watch(all, (l) => l.forEach((x) => void show(x.by)), { immediate: true });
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
          'Each instrument has its own works. Of the others, only those that can be played on yours are shown, each with the picture of its instrument.',
        )
      }}
    </p>
    <div v-for="x in all" :key="x.id" class="one">
      <i><img v-if="x.pic" :src="x.pic" alt="" /></i
      ><Toggle
        :model-value="settings.beyond.includes(x.id)"
        :label="x.title"
        :note="x.n === 1 ? t('1 work that you can play') : t('{0} works that you can play', x.n)"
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
