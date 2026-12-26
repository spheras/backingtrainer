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
    ['share', 'Tap the share button in Safari'],
    ['plus', 'Choose “Add to Home Screen”'],
    ['check', 'Tap “Add”, and open it from its icon'],
  ],
  mac: [
    ['file', 'Open the File menu in Safari'],
    ['plus', 'Choose “Add to Dock”'],
    ['check', 'Tap “Add”, and open it from its icon'],
  ],
  menu: [
    ['more', 'Open the menu of the browser'],
    ['download', 'Choose “Install” or “Add to Home Screen”'],
    ['check', 'Tap “Add”, and open it from its icon'],
  ],
};
async function go() {
  if (!(await install())) steps.value = true;
}
</script>
<template>
  <template v-if="$slots.default"><slot v-if="way" :go="go" /></template>
  <aside v-else-if="inviting" class="inv" :aria-label="t('Install the app')">
    <img :src="'./icons/icon-192.png'" alt="" width="58" height="58" />
    <div class="say">
      <b>{{ t('Better as an app') }}</b>
      <p>
        {{ t('The full screen for the score, its own icon, and your progress better kept.') }}
      </p>
    </div>
    <div class="do">
      <button class="btn main" @click="go">{{ t('Install') }}</button><button
        class="btn soft"
        @click="putOff"
      >
        {{ t('Not now') }}
      </button>
    </div>
  </aside>
  <Sheet v-if="steps && way && way !== 'ask'" :title="t('Install the app')" @close="steps = false">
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
