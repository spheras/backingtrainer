<script setup lang="ts">
import { lang, t } from '../core/i18n';
import { computed, ref } from 'vue';
import type { Profile } from '../core/types';
import {
  childish,
  enter,
  kids,
  offline,
  pieces,
  profile,
  profiles,
  removeProfile,
  saveProfile,
  settings,
  speaker,
  toast,
} from '../core/state';
import { backup, checkBackup, restore } from '../core/db';
import { canStore, download } from '../core/content';
import { tab } from '../core/nav';
import { PAINTERS } from '../core/portraits';
import { standalone } from '../core/pwa';
import Icon from '../ui/Icon.vue';
import Install from '../ui/Install.vue';
import Sheet from '../ui/Sheet.vue';
import Toggle from '../ui/Toggle.vue';
import Slider from '../ui/Slider.vue';
import ProfileForm from '../ui/ProfileForm.vue';
import Graphics from '../ui/Graphics.vue';
import SpeakerSheet from '../ui/SpeakerSheet.vue';
const sheet = ref<'' | 'new' | 'edit' | 'speaker' | 'drop' | 'credits'>(''),
  getting = ref(''),
  stopIt = ref(false),
  file = ref<HTMLInputElement>();
const left = computed(() => pieces.value.filter((p) => !offline.value.has(p.id))),
  mb = computed(() => Math.round(left.value.reduce((a, p) => a + p.size, 0) / 1e6));
async function change(p: Profile) {
  await enter(p);
  tab('library');
}
async function getAll() {
  stopIt.value = false;
  const l = left.value;
  for (let i = 0; i < l.length && !stopIt.value; i++) {
    getting.value = t('{0} de {1}', i + 1, l.length);
    try {
      await download(l[i]);
      offline.value = new Set([...offline.value, l[i].id]);
    } catch {
      toast(t('Se ha cortado la descarga. Lo que ya está se conserva.'));
      break;
    }
  }
  getting.value = '';
}
async function save() {
  const b = new Blob([JSON.stringify(await backup())], { type: 'application/json' }),
    name = `backingtrainer-${new Date().toISOString().slice(0, 10)}.json`,
    f = new File([b], name, { type: b.type });
  if (matchMedia('(pointer:coarse)').matches && navigator.canShare?.({ files: [f] })) {
    try {
      await navigator.share({ files: [f] });
      return;
    } catch (x) {
      if ((x as Error).name === 'AbortError') return;
    }
  }
  if (window.top !== window)
    return toast(t('En esta página de prueba no se pueden guardar archivos. En la app instalada sí.'));
  const a = document.createElement('a');
  a.href = URL.createObjectURL(b);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
async function load(e: Event) {
  const f = (e.target as HTMLInputElement).files?.[0];
  if (!f) return;
  try {
    const b = checkBackup(JSON.parse(await f.text()));
    await restore(b);
    for (const p of b.profiles) await saveProfile(p);
    await enter(profiles.value.find((p) => p.id === profile.value?.id) ?? profiles.value[0]);
    toast(t('Copia recuperada'));
  } catch (x) {
    toast(
      x instanceof SyntaxError ? t('Ese archivo no es una copia de BackingTrainer') : (x as Error).message,
    );
  }
  (e.target as HTMLInputElement).value = '';
}
async function full() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
  } catch {
    toast(t('Este navegador no permite la pantalla completa'));
  }
}
</script>
<template>
  <div class="screen">
    <div class="mid">
      <h1>{{ t('Ajustes') }}</h1>
      <section class="panel">
        <h2>{{ t('Quién toca') }}</h2>
        <div class="ps">
          <button
            v-for="p in profiles"
            :key="p.id"
            class="p press"
            :aria-pressed="p.id === profile?.id"
            @click="p.id === profile?.id ? (sheet = 'edit') : change(p)"
          >
            <i :style="{ background: p.color }">{{ p.name[0]?.toUpperCase() }}</i><b>{{ p.name }}</b
            ><small>{{
              p.id === profile?.id ? t('Editar') : p.kids ? t('Infantil') : t('Cambiar')
            }}</small></button
          ><button class="p press" @click="sheet = 'new'">
            <i class="add"><Icon name="plus" /></i><b>{{ t('Otra persona') }}</b
            ><small>&nbsp;</small>
          </button>
        </div>
      </section>
      <section class="panel">
        <Toggle
          :model-value="kids"
          :label="t('Modo infantil')"
          :note="t('Botones grandes, estrellas y nombres de las notas')"
          @update:model-value="childish($event)"
        />
      </section>
      <section class="panel">
        <h2>{{ t('Sonido') }}</h2>
        <button class="it" @click="sheet = 'speaker'">
          <Icon name="speaker" /><span class="grow"
            ><b>{{ t('Altavoz: {0}', t(speaker.name)) }}</b
            ><small>{{
              speaker.delay === null
                ? t('Retardo automático. Ajústalo si usas Bluetooth.')
                : t('Retardo de {0} ms', Math.round(speaker.delay * 1000))
            }}</small></span
          >
        </button>
        <Toggle
          v-model="settings.ear"
          :label="t('Escucharme al tocar')"
          :note="t('Con el micrófono, para decirte qué notas han salido. Nada sale de este dispositivo.')"
        />
        <Toggle v-model="settings.keepAwake" :label="t('No apagar la pantalla mientras suena')" />
      </section>
      <section class="panel">
        <h2>{{ t('Partitura') }}</h2>
        <label class="vol"
          >{{ t('Tamaño de las notas')
          }}<Slider
            :label="t('Tamaño de las notas')"
            :min="70"
            :max="170"
            :step="10"
            :model-value="Math.round(settings.zoom * 100)"
            @update:model-value="settings.zoom = $event / 100" /></label
        ><Toggle v-if="!kids" v-model="settings.names" :label="t('Nombres de las notas')" />
      </section>
      <section class="panel gfx">
        <h2>{{ lang === 'es' ? 'Idioma' : 'Language · Idioma' }}</h2>
        <div class="row" style="flex-wrap: wrap; gap: 8px">
          <button
            v-for="[k, n] in [
              ['auto', t('El del navegador')],
              ['es', 'Español'],
              ['en', 'English'],
            ] as const"
            :key="k"
            class="chip"
            :aria-pressed="settings.lang === k"
            @click="settings.lang = k"
          >
            {{ n }}
          </button>
        </div>
      </section>
      <section class="panel gfx">
        <h2>{{ t('Aspecto y rendimiento') }}</h2>
        <Graphics />
      </section>
      <section class="panel">
        <h2>{{ t('En este dispositivo') }}</h2>
        <Install v-slot="{ go }">
          <button class="it" @click="go">
            <Icon name="download" /><span class="grow"
              ><b>{{ t('Instalar la app') }}</b
              ><small>{{ t('Con su icono y a pantalla completa') }}</small></span
            >
          </button>
        </Install>
        <button v-if="!standalone" class="it" @click="full">
          <Icon name="full" /><span class="grow"
            ><b>{{ t('Pantalla completa') }}</b></span
          >
        </button>
        <template v-if="canStore()"
          ><button v-if="getting" class="it" @click="stopIt = true">
            <Icon name="close" /><span class="grow"
              ><b class="num">{{ t('Descargando {0}', getting) }}</b
              ><small>{{ t('Toca para parar') }}</small></span
            ></button
          ><button v-else-if="left.length" class="it" @click="getAll">
            <Icon name="download" /><span class="grow"
              ><b>{{ t('Descargar todas las piezas') }}</b
              ><small>{{ t('{0} MB, para tocar sin conexión', mb) }}</small></span
            >
          </button>
          <div v-else class="it">
            <Icon name="check" /><span class="grow"
              ><b>{{ t('Todas las piezas están descargadas') }}</b></span
            >
          </div></template
        >
        <button class="it" @click="save">
          <Icon name="file" /><span class="grow"
            ><b>{{ t('Guardar una copia de tu progreso') }}</b
            ><small>{{ t('Los datos solo están en este dispositivo') }}</small></span
          >
        </button>
        <button class="it" @click="file?.click()">
          <Icon name="loop" /><span class="grow"
            ><b>{{ t('Recuperar una copia') }}</b></span
          ></button
        ><input ref="file" type="file" accept="application/json,.json" hidden @change="load" />
      </section>
      <button class="btn soft cr" @click="sheet = 'credits'">{{ t('Créditos y licencias') }}</button>
    </div>
    <Sheet v-if="sheet === 'new'" :title="t('Otra persona')" @close="sheet = ''"
      ><ProfileForm
        @done="
          sheet = '';
          tab('library');
        "
    /></Sheet>
    <Sheet v-if="sheet === 'edit' && profile" :title="t('Tu perfil')" @close="sheet = ''"
      ><ProfileForm :edit="profile" @done="sheet = ''" /><button
        v-if="profiles.length > 1"
        class="btn soft"
        style="width: 100%; margin-top: 10px"
        @click="sheet = 'drop'"
      >
        {{ t('Borrar este perfil') }}
      </button></Sheet
    >
    <Sheet v-if="sheet === 'drop' && profile" :title="t('¿Borrar a {0}?', profile.name)" @close="sheet = ''"
      ><p>{{ t('Se pierden sus minutos, sus estrellas y sus velocidades. No se puede deshacer.') }}</p>
      <div class="row" style="margin-top: 18px">
        <button class="btn soft grow" @click="sheet = ''">{{ t('Conservar') }}</button><button
          class="btn main grow"
          @click="
            removeProfile(profile.id);
            sheet = '';
          "
        >
          {{ t('Borrar') }}
        </button>
      </div></Sheet
    >
    <SpeakerSheet v-if="sheet === 'speaker'" @close="sheet = ''" />
    <Sheet v-if="sheet === 'credits'" :title="t('Créditos y licencias')" @close="sheet = ''"
      ><div class="cred">
        <p>{{ t('BackingTrainer es software libre, con licencia GPL-3.0.') }}</p>
        <p>
          <b>{{ t('Piano:') }}</b>
          {{ t('Salamander Grand Piano V3, de Alexander Holm, con licencia CC BY 3.0.') }}
        </p>
        <p>
          <b>{{ t('Orquesta:') }}</b> {{ t('VSCO 2 Community Edition, de Versilian Studios (CC0).') }}
        </p>
        <p>
          <b>{{ t('Partituras:') }}</b> {{ t('dibujadas con Verovio, de RISM Digital Center (LGPL-3.0).') }}
        </p>
        <p>
          <b>{{ t('Cambio de velocidad:') }}</b> {{ t('Signalsmith Stretch, de Geraint Luff (MIT).') }}
        </p>
        <p>
          <b>{{ t('Letras:') }}</b> {{ t('Gabarito y Figtree (SIL Open Font License).') }}
        </p>
        <p>
          <b>{{ t('Ilustraciones infantiles:') }}</b> {{ t('Fluent Emoji, de Microsoft (MIT).') }}
        </p>
        <p>
          <b>{{ t('Retratos:') }}</b>
          {{
            t(
              'obras de dominio público, de Wikimedia Commons, recortadas y teñidas. Son de {0} y autores desconocidos.',
              PAINTERS,
            )
          }}
        </p>
        <p>
          <b>{{ t('Ilustraciones de las piezas:') }}</b>
          {{ t('hechas para esta app con Gemini, de Google.') }}
        </p>
        <p>
          {{
            t(
              'Las obras son de dominio público. Los arreglos son propios, salvo donde la pieza indica otra cosa.',
            )
          }}
        </p>
      </div></Sheet
    >
  </div>
</template>
<style scoped>
h1 {
  font-size: clamp(28px, 5vw, 40px);
  margin-bottom: 20px;
}
h2 {
  font-size: 21px;
  margin-bottom: 10px;
}
section {
  margin-bottom: 12px;
}
.ps {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}
.p {
  width: 92px;
  text-align: center;
}
.p i {
  display: grid;
  place-items: center;
  width: 68px;
  height: 68px;
  border-radius: 50%;
  margin: 0 auto 8px;
  color: #1b0d08;
  font: 800 28px var(--display);
}
.p .add {
  background: var(--card2);
  color: var(--ink);
}
.p[aria-pressed='true'] i {
  box-shadow:
    0 0 0 3px var(--card),
    0 0 0 6px var(--ink);
}
.p b {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 600;
  line-height: 1.2;
}
.p small {
  color: var(--dim);
  font-size: 15px;
}
.it {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  min-height: 60px;
  text-align: left;
  padding: 8px 0;
}
.it b {
  display: block;
  font-weight: 600;
}
.it small {
  color: var(--dim);
  font-size: 15px;
  display: block;
}
.vol {
  font-weight: 600;
}
.gfx :deep(.chip) {
  background: var(--card2);
  color: var(--ink);
}
.gfx :deep(.chip[aria-pressed='true']) {
  background: var(--ink);
  color: var(--bg);
}
.cr {
  width: 100%;
}
.cred p {
  margin-bottom: 12px;
}
</style>
