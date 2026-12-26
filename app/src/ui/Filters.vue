<script setup lang="ts">
import { t } from '../core/i18n'
import { FACETS, type FacetId, type Option } from '../core/filter'
import { profile } from '../core/state'
import Instrument from './Instrument.vue'
/** Every way of narrowing the catalogue, with what each one would leave */
defineProps<{ options: Record<FacetId, Option[]>; level?: boolean }>()
const emit = defineEmits<{ toggle: [FacetId, string] }>()
</script>
<template>
  <div class="fs">
    <template v-for="(f, id) in FACETS" :key="id"><section v-if="(id !== 'level' || level) && options[id].length > 1" :aria-label="t(f.name)"><h3>{{ t(f.name) }}</h3>
      <div class="os"><button v-for="o in options[id]" :key="o.value" class="chip o" :class="{ zero: !o.n }" :aria-pressed="o.on" @click="emit('toggle', id, o.value)"><Instrument v-if="id === 'instrument'" :name="o.value" :size="24" />{{ t(o.label) }}<small v-if="id === 'instrument' && o.value === profile?.instrument">{{ t('el tuyo') }}</small><span class="num">{{ o.n }}</span></button></div></section></template>
  </div>
</template>
<style scoped>
section+section{margin-top:22px}h3{font-size:18px;margin-bottom:10px}.os{display:flex;flex-wrap:wrap;gap:8px}
.o{display:inline-flex;align-items:center;gap:8px;padding:0 14px;color:var(--ink)}.o svg{margin:0 -2px 0 -4px;opacity:.85}.o .num{color:var(--dim);font-weight:500}.o small{font:600 13px/1 var(--body);opacity:.65}
.o[aria-pressed=true]{color:var(--bg)}.o[aria-pressed=true] .num{color:inherit;opacity:.65}.zero:not([aria-pressed=true]){opacity:.45}
</style>
