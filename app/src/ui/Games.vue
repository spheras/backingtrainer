<script setup lang="ts">
import { t } from '../core/i18n';
import { go } from '../core/nav';
import { lessons } from '../core/notes';
import Icon from './Icon.vue';
/** The way into the games, wherever they are offered. The ones by ear need the notes that a teacher has taught. */
defineProps<{ answer?: boolean }>();
</script>
<template>
  <button class="row" @click="go({ hero: '' })">
    <Icon name="spark" :size="22" /><span class="grow"
      ><b>{{ t('Rain of notes') }}</b
      ><small>{{ t('Tap the melody of a real work, with its band') }}</small></span
    ><Icon name="next" :size="20" />
  </button>
  <button class="row" @click="go({ wind: '' })">
    <Icon name="wind" :size="22" /><span class="grow"
      ><b>{{ t('The score in the wind') }}</b
      ><small>{{ t('Follow a work by ear, and put its torn page together') }}</small></span
    ><Icon name="next" :size="20" />
  </button>
  <button class="row" @click="go({ game: 'beat' })">
    <Icon name="metronome" :size="22" /><span class="grow"
      ><b>{{ t('The machine of rhythms') }}</b
      ><small>{{ t('Read them and tap them, with three lives') }}</small></span
    ><Icon name="next" :size="20" />
  </button>
  <template v-if="lessons.length">
    <button class="row" @click="go({ game: 'echo' })">
      <Icon name="ear" :size="22" /><span class="grow"
        ><b>{{ t('The echo') }}</b
        ><small>{{ t('I play a little tune, and you give it back') }}</small></span
      ><Icon name="next" :size="20" />
    </button>
    <button v-if="answer" class="row" @click="go({ game: 'answer' })">
      <Icon name="ear" :size="22" /><span class="grow"
        ><b>{{ t('Question and answer') }}</b
        ><small>{{ t('I begin a tune, and you invent how it ends') }}</small></span
      ><Icon name="next" :size="20" />
    </button>
  </template>
</template>
<style scoped>
.row {
  width: 100%;
  text-align: left;
}
b,
small {
  display: block;
}
small {
  color: var(--dim);
}
</style>
