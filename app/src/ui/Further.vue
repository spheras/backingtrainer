<script setup lang="ts">
import { computed } from 'vue';
import { lang, t } from '../core/i18n';
import { page, search } from '../core/further';
import { kids, settings } from '../core/state';
import { instrument, teacher } from '../core/teachers';
import type { PieceCard } from '../core/types';
/** To read about a work and to hear it played by others. It opens outside: nothing of those pages comes into the app. */
const p = defineProps<{ card: PieceCard }>(),
  ABOUT = {
    work: 'About this music',
    from: 'About the work it comes from',
    form: 'About this kind of dance',
    by: 'About the composer',
  },
  read = computed(() => page(p.card, lang.value)),
  any = computed(() => search(p.card, lang.value)),
  mine = computed(() => teacher.value && search(p.card, lang.value, instrument.value.title.toLowerCase()));
</script>
<template>
  <section v-if="settings.further && !kids && (read || any)" class="fu" :aria-label="t('To know more')">
    <a v-if="read" :href="read.href" target="_blank" rel="noopener noreferrer"
      >{{ t(ABOUT[read.kind]) }}
      <small>Wikipedia · {{ read.title }}{{ read.lang === lang ? '' : ` (${t('in English')})` }}</small></a
    ><a v-if="mine" :href="mine" target="_blank" rel="noopener noreferrer"
      >{{ t('Hear it on your instrument') }} <small>YouTube · {{ instrument.title.toLowerCase() }}</small></a
    ><a v-if="any" :href="any" target="_blank" rel="noopener noreferrer"
      >{{ t('Hear other versions') }} <small>YouTube</small></a
    >
    <p v-if="any" class="dim small">
      {{
        t(
          'What you find there may be in another key, at another speed or longer: it is to listen to, not to play along with.',
        )
      }}
    </p>
  </section>
</template>
<style scoped>
.fu {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 4px 0 18px;
}
a {
  flex: 1 1 200px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 56px;
  padding: 9px 16px;
  border-radius: 14px;
  background: var(--card);
  color: var(--gold);
  font-weight: 600;
  text-decoration: none;
}
small {
  color: var(--dim);
  font-weight: 400;
}
p {
  flex: 1 0 100%;
}
</style>
