<script setup lang="ts">
import { computed } from 'vue'
import { settings } from '../core/state'
import { EFFECTS } from '../fx'
import Toggle from './Toggle.vue'
/** How the stand looks while playing. The same controls in the settings and on the stand. */
defineProps<{ brief?: boolean }>()
const QUALITY = [['auto', 'Automática'], ['low', 'Alto rendimiento'], ['mid', 'Equilibrada'], ['high', 'Máxima']] as const
const CURSOR = [['trail', 'Con estela'], ['soft', 'Suave'], ['line', 'Línea fina'], ['none', 'Ninguno']] as const
const all = [{ id: 'none', name: 'Ninguno', note: 'Solo la partitura' }, ...EFFECTS], note = computed(() => all.find(e => e.id === settings.fx)?.note ?? '')
const why = computed(() => ({ auto: 'Empieza al máximo y baja sola si a este aparato le cuesta.', low: 'Efectos con menos detalle. Para móviles modestos o para ahorrar batería.', mid: 'Un poco menos de detalle, casi igual de bonito.', high: 'Todo el detalle siempre, aunque vaya justo.' })[settings.quality])
</script>
<template>
  <h3>Efecto de las notas</h3><div class="ch"><button v-for="e in all" :key="e.id" class="chip" :aria-pressed="settings.fx === e.id" @click="settings.fx = e.id">{{ e.name }}</button></div><p class="dim small">{{ note }}</p>
  <h3>Cursor</h3><div class="ch"><button v-for="[k, n] in CURSOR" :key="k" class="chip" :aria-pressed="settings.cursor === k" @click="settings.cursor = k">{{ n }}</button></div>
  <h3>Fondo</h3><div class="ch"><button class="chip" :aria-pressed="settings.paper === 'paper'" @click="settings.paper = 'paper'">Papel</button><button class="chip" :aria-pressed="settings.paper === 'night'" @click="settings.paper = 'night'">Noche</button></div>
  <template v-if="settings.fx !== 'none'"><h3>Calidad</h3><div class="ch"><button v-for="[k, n] in QUALITY" :key="k" class="chip" :aria-pressed="settings.quality === k" @click="settings.quality = k; settings.detail = 1">{{ n }}</button></div><p class="dim small">{{ why }}</p></template>
  <Toggle v-if="!brief" v-model="settings.fps" label="Ver los fotogramas por segundo" note="Un número en la esquina mientras tocas" />
</template>
<style scoped>
h3{font-size:18px;margin:16px 0 8px}.ch{display:flex;flex-wrap:wrap;gap:8px}p{margin:8px 0 0}
</style>
