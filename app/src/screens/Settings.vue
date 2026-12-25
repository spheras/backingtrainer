<script setup lang="ts">
import { computed, ref } from 'vue'
import type { Profile } from '../core/types'
import { enter, kids, offline, pieces, profile, profiles, removeProfile, saveProfile, settings, speaker, toast } from '../core/state'
import { backup, checkBackup, restore } from '../core/db'
import { canStore, download } from '../core/content'
import { tab } from '../core/nav'
import { installable, install, standalone } from '../core/pwa'
import Icon from '../ui/Icon.vue'
import Sheet from '../ui/Sheet.vue'
import Toggle from '../ui/Toggle.vue'
import Slider from '../ui/Slider.vue'
import ProfileForm from '../ui/ProfileForm.vue'
import SpeakerSheet from '../ui/SpeakerSheet.vue'
const sheet = ref<'' | 'new' | 'edit' | 'speaker' | 'drop' | 'credits'>(''), getting = ref(''), stopIt = ref(false), file = ref<HTMLInputElement>()
const left = computed(() => pieces.value.filter(p => !offline.value.has(p.id))), mb = computed(() => Math.round(left.value.reduce((a, p) => a + p.size, 0) / 1e6))
async function change(p: Profile) { await enter(p); tab('library') }
async function getAll() {
  stopIt.value = false; const l = left.value
  for (let i = 0; i < l.length && !stopIt.value; i++) { getting.value = `${i + 1} de ${l.length}`; try { await download(l[i]); offline.value = new Set([...offline.value, l[i].id]) } catch { toast('Se ha cortado la descarga. Lo que ya está se conserva.'); break } }
  getting.value = ''
}
async function save() {
  const b = new Blob([JSON.stringify(await backup())], { type: 'application/json' }), name = `backingtrainer-${new Date().toISOString().slice(0, 10)}.json`, f = new File([b], name, { type: b.type })
  if (matchMedia('(pointer:coarse)').matches && navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); return } catch (x) { if ((x as Error).name === 'AbortError') return } }
  if (window.top !== window) return toast('En esta página de prueba no se pueden guardar archivos. En la app instalada sí.')
  const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000)
}
async function load(e: Event) {
  const f = (e.target as HTMLInputElement).files?.[0]; if (!f) return
  try { const b = checkBackup(JSON.parse(await f.text())); await restore(b); for (const p of b.profiles) await saveProfile(p); await enter(profiles.value.find(p => p.id === profile.value?.id) ?? profiles.value[0]); toast('Copia recuperada') } catch (x) { toast(x instanceof SyntaxError ? 'Ese archivo no es una copia de BackingTrainer' : (x as Error).message) }
  (e.target as HTMLInputElement).value = ''
}
async function full() { try { if (document.fullscreenElement) await document.exitFullscreen(); else await document.documentElement.requestFullscreen({ navigationUI: 'hide' }) } catch { toast('Este navegador no permite la pantalla completa') } }
</script>
<template>
  <div class="screen"><div class="mid">
    <h1>Ajustes</h1>
    <section class="panel"><h2>Quién toca</h2><div class="ps"><button v-for="p in profiles" :key="p.id" class="p press" :aria-pressed="p.id === profile?.id" @click="p.id === profile?.id ? (sheet = 'edit') : change(p)"><i :style="{ background: p.color }">{{ p.name[0]?.toUpperCase() }}</i><b>{{ p.name }}</b><small>{{ p.id === profile?.id ? 'Editar' : p.kids ? 'Infantil' : 'Cambiar' }}</small></button><button class="p press" @click="sheet = 'new'"><i class="add"><Icon name="plus" /></i><b>Otra persona</b><small>&nbsp;</small></button></div></section>
    <section class="panel"><h2>Sonido</h2><button class="it" @click="sheet = 'speaker'"><Icon name="speaker" /><span class="grow"><b>Altavoz: {{ speaker.name }}</b><small>{{ speaker.delay === null ? 'Retardo automático. Ajústalo si usas Bluetooth.' : `Retardo de ${Math.round(speaker.delay * 1000)} ms` }}</small></span></button>
      <Toggle v-model="settings.keepAwake" label="No apagar la pantalla mientras suena" /></section>
    <section class="panel"><h2>Partitura</h2><label class="vol">Tamaño de las notas<Slider label="Tamaño de las notas" :min="70" :max="170" :step="10" :model-value="Math.round(settings.zoom * 100)" @update:model-value="settings.zoom = $event / 100" /></label>
      <h3>Efectos</h3><div class="ch"><button v-for="(n, i) in ['Ninguno', 'Suaves', 'Espectaculares']" :key="n" class="chip" :aria-pressed="settings.fx === i" @click="settings.fx = i as 0 | 1 | 2">{{ n }}</button></div><Toggle v-if="!kids" v-model="settings.names" label="Nombres de las notas" /></section>
    <section class="panel"><h2>En este dispositivo</h2>
      <button v-if="installable" class="it" @click="install()"><Icon name="download" /><span class="grow"><b>Instalar la app</b><small>Con su icono y a pantalla completa</small></span></button>
      <button v-if="!standalone" class="it" @click="full"><Icon name="full" /><span class="grow"><b>Pantalla completa</b></span></button>
      <template v-if="canStore()"><button v-if="getting" class="it" @click="stopIt = true"><Icon name="close" /><span class="grow"><b class="num">Descargando {{ getting }}</b><small>Toca para parar</small></span></button><button v-else-if="left.length" class="it" @click="getAll"><Icon name="download" /><span class="grow"><b>Descargar todas las piezas</b><small>{{ mb }} MB, para tocar sin conexión</small></span></button><div v-else class="it"><Icon name="check" /><span class="grow"><b>Todas las piezas están descargadas</b></span></div></template>
      <button class="it" @click="save"><Icon name="file" /><span class="grow"><b>Guardar una copia de tu progreso</b><small>Los datos solo están en este dispositivo</small></span></button>
      <button class="it" @click="file?.click()"><Icon name="loop" /><span class="grow"><b>Recuperar una copia</b></span></button><input ref="file" type="file" accept="application/json,.json" hidden @change="load"></section>
    <button class="btn soft cr" @click="sheet = 'credits'">Créditos y licencias</button>
  </div>
    <Sheet v-if="sheet === 'new'" title="Otra persona" @close="sheet = ''"><ProfileForm @done="sheet = ''; tab('library')" /></Sheet>
    <Sheet v-if="sheet === 'edit' && profile" title="Tu perfil" @close="sheet = ''"><ProfileForm :edit="profile" @done="sheet = ''" /><button v-if="profiles.length > 1" class="btn soft" style="width:100%;margin-top:10px" @click="sheet = 'drop'">Borrar este perfil</button></Sheet>
    <Sheet v-if="sheet === 'drop' && profile" :title="`¿Borrar a ${profile.name}?`" @close="sheet = ''"><p>Se pierden sus minutos, sus estrellas y sus velocidades. No se puede deshacer.</p><div class="row" style="margin-top:18px"><button class="btn soft grow" @click="sheet = ''">Conservar</button><button class="btn main grow" @click="removeProfile(profile.id); sheet = ''">Borrar</button></div></Sheet>
    <SpeakerSheet v-if="sheet === 'speaker'" @close="sheet = ''" />
    <Sheet v-if="sheet === 'credits'" title="Créditos y licencias" @close="sheet = ''"><div class="cred"><p>BackingTrainer es software libre, con licencia GPL-3.0.</p><p><b>Piano:</b> Salamander Grand Piano V3, de Alexander Holm, con licencia CC BY 3.0.</p><p><b>Orquesta:</b> VSCO 2 Community Edition, de Versilian Studios (CC0).</p><p><b>Partituras:</b> dibujadas con Verovio, de RISM Digital Center (LGPL-3.0).</p><p><b>Cambio de velocidad:</b> Signalsmith Stretch, de Geraint Luff (MIT).</p><p><b>Letras:</b> Gabarito y Figtree (SIL Open Font License).</p><p>Las obras son de dominio público. Los arreglos son propios, salvo donde la pieza indica otra cosa.</p></div></Sheet>
  </div>
</template>
<style scoped>
h1{font-size:clamp(28px,5vw,40px);margin-bottom:20px}h2{font-size:21px;margin-bottom:10px}h3{font-size:17px;margin:8px 0}section{margin-bottom:12px}.ps{display:flex;flex-wrap:wrap;gap:16px}.p{width:92px;text-align:center}.p i{display:grid;place-items:center;width:68px;height:68px;border-radius:50%;margin:0 auto 8px;color:#1b0d08;font:800 28px var(--display)}.p .add{background:var(--card2);color:var(--ink)}.p[aria-pressed=true] i{box-shadow:0 0 0 3px var(--card),0 0 0 6px var(--ink)}.p b{display:block;overflow:hidden;text-overflow:ellipsis;font-weight:600;line-height:1.2}.p small{color:var(--dim);font-size:15px}
.it{display:flex;align-items:center;gap:16px;width:100%;min-height:60px;text-align:left;padding:8px 0}.it b{display:block;font-weight:600}.it small{color:var(--dim);font-size:15px;display:block}.vol{font-weight:600}.ch{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}.ch .chip{background:var(--card2);color:var(--ink)}.ch .chip[aria-pressed=true]{background:var(--ink);color:var(--bg)}.cr{width:100%}.cred p{margin-bottom:12px}
</style>
