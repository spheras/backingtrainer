<script setup lang="ts">
import { computed } from 'vue';
import { lang, t } from '../core/i18n';
import type { Session } from '../core/types';
import { RATINGS } from '../core/practice';
import { cardOf, dated as date, hm } from '../core/coach';
import Icon from './Icon.vue';
/** A session in a list: with its work, or with its day when the work is already known */
const p = defineProps<{ session: Session; dated?: boolean }>();
defineEmits<{ open: [] }>();
const s = computed(() => p.session),
  title = computed(() =>
    p.dated ? date(s.value.at) : (cardOf(s.value.piece)?.title ?? (s.value.title || t('Without the app'))),
  ),
  about = computed(() =>
    [
      new Date(s.value.at).toLocaleTimeString(lang.value, { hour: '2-digit', minute: '2-digit' }),
      !s.value.manual &&
        (s.value.completed ? t('whole') : t('bars {0}–{1}', s.value.from + 1, s.value.to + 1)),
      !s.value.manual && `${Math.round(s.value.rate * 100)}\u00a0%`,
      s.value.accuracy !== undefined
        ? t('{0}% right', Math.round(s.value.accuracy * 100))
        : s.value.rating && t(RATINGS[s.value.rating]).toLowerCase(),
      s.value.manual && s.value.piece && t('without the app'),
      s.value.skip && t('does not count'),
      s.value.unsure && t('not confirmed'),
    ]
      .filter(Boolean)
      .join(' · '),
  );
</script>
<template>
  <button class="sr" @click="$emit('open')">
    <span class="grow"
      ><b>{{ title }}</b
      ><small class="num">{{ about }}</small
      ><q v-if="s.note">{{ s.note }}</q></span
    ><span class="num v">{{ hm(s.seconds / 60) }}</span
    ><Icon name="next" :size="18" />
  </button>
</template>
<style scoped>
.sr {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 58px;
  padding: 7px 0;
  text-align: left;
}
.sr + .sr {
  border-top: 1px solid var(--line);
}
b {
  display: block;
  font-weight: 600;
  line-height: 1.25;
}
small,
q {
  display: block;
  color: var(--dim);
  font-size: 15px;
  line-height: 1.3;
}
q {
  color: var(--ink);
  overflow-wrap: anywhere;
}
.v {
  white-space: nowrap;
}
svg {
  color: var(--dim);
}
</style>
