<script setup lang="ts">
import { reactive } from 'vue';
import { t } from '../core/i18n';
import { FACETS, type FacetId, type Option } from '../core/filter';
import { profile } from '../core/state';
import Instrument from './Instrument.vue';
/** Every way of narrowing the catalogue, with what each one would leave */
defineProps<{ options: Record<FacetId, Option[]>; level?: boolean }>();
/** Of a long list, the most frequent ones; the rest, when asked for */
const SOME = 10,
  open = reactive<Partial<Record<FacetId, boolean>>>({}),
  some = (l: Option[], id: FacetId) =>
    open[id] || l.length < SOME + 4 ? l : l.filter((o, i) => i < SOME || o.on);
const emit = defineEmits<{ toggle: [FacetId, string] }>();
</script>
<template>
  <div class="fs">
    <template v-for="(f, id) in FACETS" :key="id"
      ><section
        v-if="(id !== 'level' || level) && !f.quiet && options[id].length > 1"
        :aria-label="t(f.name)"
      >
        <h3>{{ t(f.name) }}</h3>
        <div class="os">
          <button
            v-for="o in some(options[id], id)"
            :key="o.value"
            class="chip o"
            :class="{ zero: !o.n }"
            :aria-pressed="o.on"
            @click="emit('toggle', id, o.value)"
          >
            <Instrument v-if="id === 'instrument'" :name="o.value" :size="24" />{{ t(o.label)
            }}<small v-if="id === 'instrument' && o.value === profile?.instrument">{{ t('el tuyo') }}</small
            ><span class="num">{{ o.n }}</span></button
          ><button
            v-if="some(options[id], id).length < options[id].length"
            class="chip o more"
            @click="open[id] = true"
          >
            {{ t('Ver los {0}', options[id].length) }}
          </button>
        </div>
      </section></template
    >
  </div>
</template>
<style scoped>
section + section {
  margin-top: 22px;
}
h3 {
  font-size: 18px;
  margin-bottom: 10px;
}
.os {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.o {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 14px;
  color: var(--ink);
}
.o svg {
  margin: 0 -2px 0 -4px;
  opacity: 0.85;
}
.o .num {
  color: var(--dim);
  font-weight: 500;
}
.o small {
  font: 600 13px/1 var(--body);
  opacity: 0.65;
}
.more {
  background: none;
  color: var(--amber);
  box-shadow: inset 0 0 0 1.5px var(--line);
}
.o[aria-pressed='true'] {
  color: var(--bg);
}
.o[aria-pressed='true'] .num {
  color: inherit;
  opacity: 0.65;
}
.zero:not([aria-pressed='true']) {
  opacity: 0.45;
}
</style>
