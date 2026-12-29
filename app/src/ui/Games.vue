<script setup lang="ts">
import { t } from '../core/i18n';
import { go } from '../core/nav';
import { lessons } from '../core/notes';
import GameCards from './GameCards.vue';
import Icon from './Icon.vue';
/** The way into the games, wherever they are offered. The ones by ear need the notes that a teacher has taught. */
defineProps<{ answer?: boolean; big?: boolean }>();
</script>
<template>
  <GameCards class="cards" :big="big" />

  <button class="row" @click="go({ game: 'slices' })">
    <Icon name="metronome" :size="22" /><span class="grow"
      ><b>{{ t('Circles of rhythm') }}</b
      ><small>{{
        t('Each circle is a beat: strike its slices, and get ready for the next one')
      }}</small></span
    ><Icon name="next" :size="20" />
  </button>
  <button class="row" @click="go({ game: 'beat' })">
    <Icon name="metronome" :size="22" /><span class="grow"
      ><b>{{ t('The machine of rhythms') }}</b
      ><small>{{ t('Patterns that are repeated, changed and joined, with a drum') }}</small></span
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
.cards {
  margin-bottom: 8px;
}
.row {
  width: 100%;
  min-height: 60px;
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
