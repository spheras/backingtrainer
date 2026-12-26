<script setup lang="ts">
import { computed, ref } from 'vue';
import { t } from '../core/i18n';
import { STEPS } from '../core/install';
import { install, installed, refuse, way } from '../core/pwa';
import { profile } from '../core/state';
import Icon from '../ui/Icon.vue';
import Steps from '../ui/Steps.vue';
/** Before anything else, on a phone or a tablet: better as an app. Once, and with a way out as large as the way in. */
const GOOD = [
  ['full', 'The whole screen for the score'],
  ['music', 'It opens from its own icon'],
  ['check', 'It works without a connection, and your progress is better kept'],
];
const tablet = Math.min(screen.width, screen.height) >= 600,
  tried = ref(false);
/** Safari has no question to ask: the steps are there from the beginning. Elsewhere, only if the browser does not ask. */
const steps = computed(() => {
  const w = way.value;
  return w === 'ios' || (w === 'menu' && tried.value) ? STEPS[w] : null;
});
async function go() {
  if (!(await install())) tried.value = true;
}
</script>
<template>
  <main class="screen as">
    <div class="in">
      <img :src="'./icons/icon-512.png'" alt="" width="132" height="132" />
      <template v-if="installed">
        <h1>{{ t('Done: open it from its icon') }}</h1>
        <p class="dim">{{ t('You will find it among your apps. It may take a few seconds to appear.') }}</p>
        <button class="btn soft big" @click="refuse">{{ t('Go on in the browser') }}</button>
      </template>
      <template v-else>
        <h1>{{ tablet ? t('Install it on your tablet') : t('Install it on your phone') }}</h1>
        <p>{{ t('BackingTrainer is much better as an app. It is free, and takes a moment.') }}</p>
        <Steps v-if="steps" class="st" :list="steps" />
        <template v-else
          ><ul>
            <li v-for="[icon, text] in GOOD" :key="text"><Icon :name="icon" />{{ t(text) }}</li>
          </ul>
          <button class="btn main big" @click="go">
            <Icon name="download" />{{ t('Install') }}
          </button></template
        >
        <p v-if="way === 'ios' && profile" class="dim">
          {{
            t(
              'On this device the app begins from nothing. To take your progress there, save a copy in Settings and open it in the app.',
            )
          }}
        </p>
        <button class="btn soft" @click="refuse">{{ t('Not now, go on in the browser') }}</button>
        <p class="dim">{{ t('If you change your mind, it is in Settings.') }}</p>
      </template>
    </div>
  </main>
</template>
<style scoped>
.as {
  display: grid;
  place-items: center;
}
.in {
  display: grid;
  gap: 16px;
  width: min(460px, 100%);
  text-align: center;
  animation: a 0.5s var(--ease);
}
img {
  justify-self: center;
  border-radius: 30px;
  box-shadow: 0 14px 34px #0006;
}
h1 {
  font-size: 32px;
  margin-top: 6px;
}
p {
  line-height: 1.4;
}
ul {
  list-style: none;
  display: grid;
  gap: 12px;
  margin: 4px 0 8px;
  padding: 18px;
  border-radius: 24px;
  background: var(--bg2);
  text-align: left;
}
li {
  display: flex;
  align-items: center;
  gap: 14px;
  line-height: 1.3;
}
li :deep(svg) {
  flex: none;
  color: var(--amber);
}
.st {
  margin: 4px 0 8px;
  text-align: left;
}
/* Lying down, the picture goes beside the words */
@media (max-height: 520px) and (min-width: 640px) {
  .in {
    width: min(760px, 100%);
    grid-template-columns: auto 1fr;
    column-gap: 34px;
  }
  .in > * {
    grid-column: 2;
  }
  .in > img {
    grid-area: 1 / 1 / span 5;
    align-self: start;
  }
}
@keyframes a {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
}
</style>
