<script setup lang="ts">
import { ref } from 'vue';
import { t } from '../core/i18n';
import { install, inviting, putOff, way } from '../core/pwa';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
/** The advice to install the app: a card on the first page, or whatever is put inside, for as long as it can be installed */
const steps = ref(false);
const STEPS = {
  ios: [
    ['share', 'Toca el botón de compartir de Safari'],
    ['plus', 'Elige «Añadir a pantalla de inicio»'],
    ['check', 'Toca «Añadir» y ábrela desde su icono'],
  ],
  mac: [
    ['file', 'Abre el menú Archivo de Safari'],
    ['plus', 'Elige «Añadir al Dock»'],
    ['check', 'Toca «Añadir» y ábrela desde su icono'],
  ],
  menu: [
    ['more', 'Abre el menú del navegador'],
    ['download', 'Elige «Instalar» o «Añadir a pantalla de inicio»'],
    ['check', 'Toca «Añadir» y ábrela desde su icono'],
  ],
};
async function go() {
  if (!(await install())) steps.value = true;
}
</script>
<template>
  <template v-if="$slots.default"><slot v-if="way" :go="go" /></template>
  <aside v-else-if="inviting" class="inv" :aria-label="t('Instalar la app')">
    <img :src="'./icons/icon.svg'" alt="" width="58" height="58" />
    <div class="say">
      <b>{{ t('Instálala, gana mucho') }}</b>
      <p>
        {{ t('Pantalla completa para la partitura, su propio icono, y tu progreso queda mejor guardado.') }}
      </p>
    </div>
    <div class="do">
      <button class="btn main" @click="go">{{ t('Instalar') }}</button><button
        class="btn soft"
        @click="putOff"
      >
        {{ t('Ahora no') }}
      </button>
    </div>
  </aside>
  <Sheet v-if="steps && way && way !== 'ask'" :title="t('Instalar la app')" @close="steps = false">
    <ol>
      <li v-for="[icon, text] in STEPS[way]" :key="text">
        <i><Icon :name="icon" /></i>{{ t(text) }}
      </li>
    </ol>
  </Sheet>
</template>
<style scoped>
.inv {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 14px 16px;
  align-items: center;
  padding: 18px;
  margin-bottom: 20px;
  border-radius: 24px;
  background: linear-gradient(120deg, #2c7a7b66, #1c414b);
}
.inv img {
  border-radius: 14px;
}
.say b {
  font: 700 20px/1.15 var(--display);
}
.say p {
  margin-top: 4px;
  font-size: 16px;
  line-height: 1.35;
  color: #cfe0e2;
}
.do {
  grid-column: 1/-1;
  display: flex;
  gap: 10px;
}
.do .main {
  flex: 1;
}
@media (min-width: 760px) {
  .inv {
    grid-template-columns: auto 1fr auto;
  }
  .do {
    grid-column: auto;
  }
}
ol {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 16px;
}
li {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 18px;
}
li i {
  display: grid;
  place-items: center;
  flex: none;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--card2);
  color: var(--amber);
}
</style>
