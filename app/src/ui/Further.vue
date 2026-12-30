<script setup lang="ts">
import { computed } from 'vue';
import { lang, t } from '../core/i18n';
import { page, search, sung } from '../core/further';
import { kids, settings } from '../core/state';
import { instrument, teacher } from '../core/teachers';
import type { PieceCard } from '../core/types';
// The marks of Wikipedia and YouTube, as they give them: only to go to their sites, and never drawn again nor in other colours
import wikipedia from '../assets/further/wikipedia.svg';
import youtube from '../assets/further/youtube.svg';
/** To read about a work and to hear it played by others. It opens outside: nothing of those pages comes into the app. */
const p = defineProps<{ card: PieceCard; /** in English, as they come */ rights?: string }>(),
  ABOUT = {
    work: 'About this music',
    from: 'About the work it comes from',
    form: 'About this kind of dance',
    by: 'About the composer',
  },
  TONGUE = { en: 'in English', es: 'in Spanish' },
  read = computed(() => page(p.card, lang.value)),
  hear = computed(() => search(p.card, teacher.value ? instrument.value.name.toLowerCase() : '', p.rights));
</script>
<template>
  <section v-if="settings.further && !kids && (read || hear)" class="fu" :aria-label="t('To know more')">
    <a v-if="read" :href="read.href" target="_blank" rel="noopener noreferrer"
      ><i><img :src="wikipedia" alt="" /></i
      ><span
        ><b>{{ t('Read about it in Wikipedia') }}</b
        ><small
          >{{ t(ABOUT[read.kind]) }}: {{ read.title
          }}{{ read.lang === lang ? '' : ` (${t(TONGUE[read.lang])})` }}</small
        ></span
      ></a
    ><a v-if="hear" :href="hear" target="_blank" rel="noopener noreferrer"
      ><i><img :src="youtube" alt="" /></i
      ><span
        ><b>{{ t('Look for it on YouTube') }}</b
        ><small>{{
          t(sung(card) ? 'It is a song: there it is sung, with its words' : 'To hear how others play it')
        }}</small></span
      ></a
    >
    <p v-if="hear" class="dim small">
      {{
        t(
          'What you find on YouTube may be in another key, at another speed or longer: it is to listen to, not to play along with.',
        )
      }}
    </p>
  </section>
</template>
<style scoped>
.fu {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 18px 0 22px;
}
a {
  flex: 1 1 280px;
  display: flex;
  align-items: center;
  gap: 16px;
  min-height: 80px;
  padding: 12px 18px 12px 12px;
  border-radius: 18px;
  border: 1.5px solid var(--line);
  background: var(--card2);
  color: inherit;
  text-decoration: none;
}
a:active {
  background: var(--card);
}
i {
  flex: none;
  display: grid;
  place-items: center;
  width: 64px;
  height: 56px;
  border-radius: 12px;
  background: #fff;
}
img {
  width: 40px;
  max-height: 40px;
}
b,
small {
  display: block;
}
b {
  font: 700 19px/1.2 var(--display);
}
small {
  margin-top: 3px;
  color: var(--dim);
}
p {
  flex: 1 0 100%;
}
</style>
