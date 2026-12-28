<script setup lang="ts">
/** Where the sound comes out: asked to whoever has a speaker that is late, when the app is opened and when something is plugged in or out */
import { t } from '../core/i18n';
import { asking, fitting, settings } from '../core/state';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
function choose(id: string) {
  settings.speaker = id;
  asking.value = false;
}
</script>
<template>
  <Sheet :title="t('Where does it sound?')" @close="asking = false">
    <p class="dim">
      {{
        t('The score, the lights and the games wait for the speaker. With another one, they go out of time.')
      }}
    </p>
    <div class="ls">
      <button
        v-for="s in settings.speakers"
        :key="s.id"
        class="btn big"
        :class="s.id === settings.speaker ? 'main' : 'soft'"
        @click="choose(s.id)"
      >
        <Icon :name="s.id === 'device' ? 'volume' : 'speaker'" />{{ t(s.name)
        }}<small v-if="s.delay" class="num">{{ t('{0} ms', Math.round(s.delay * 1000)) }}</small>
      </button>
    </div>
    <button
      class="btn quiet"
      @click="
        asking = false;
        fitting = true;
      "
    >
      {{ t('Set it by ear') }}
    </button>
  </Sheet>
</template>
<style scoped>
.ls {
  display: grid;
  gap: 10px;
  margin: 16px 0 10px;
}
.ls .btn,
.quiet {
  width: 100%;
}
small {
  opacity: 0.75;
}
</style>
