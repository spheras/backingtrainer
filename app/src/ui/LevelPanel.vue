<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { plural, t } from '../core/i18n';
import { LEVELS } from '../core/practice';
import { cardOf, dated, level, nudge, past } from '../core/coach';
import Track from './charts/Track.vue';
import Steps from './charts/Steps.vue';
/** The level: where it stands, where it has been, and two buttons for when the tutor is wrong */
const me = computed(() => past.value.student.whole.v),
  lives = computed(() => Object.values(past.value.lives)),
  heard = computed(() => lives.value.filter((l) => l.took?.heard).length),
  told = computed(() => lives.value.filter((l) => l.took && !l.took.heard).length),
  steps = computed(() => past.value.steps),
  sel = ref(0);
watch(
  steps,
  (s) => {
    sel.value = s.length - 1;
  },
  { immediate: true },
);
const step = computed(() => steps.value[sel.value]);
const from = computed(() =>
  heard.value || told.value
    ? t(
        'From {0}.',
        [
          heard.value && t('{0} heard', plural(heard.value, 'piece', 'pieces')),
          told.value && t('what you told me of {0}', plural(told.value, 'piece', 'pieces')),
        ]
          .filter(Boolean)
          .join(` ${t('and')} `),
      )
    : t('I have not heard you yet, so I go by what you tell me.'),
);
</script>
<template>
  <div class="lp">
    <p class="now">
      <strong>{{ t(LEVELS[level]) }}</strong><span class="dim">{{ from }}</span>
    </p>
    <Track :at="me" :label="t('Level {0} of 5', level)" />
    <div class="ends dim small" aria-hidden="true">
      <span>{{ t(LEVELS[1]) }}</span><span>{{ t(LEVELS[5]) }}</span>
    </div>
    <template v-if="steps.length > 1">
      <Steps v-model="sel" class="stp" :steps="steps" :label="t('Your level along the time')" />
      <p v-if="step" class="say">
        <b>{{ dated(step.at) }}</b> · {{ t(LEVELS[Math.min(5, Math.floor(step.v))])
        }}<template v-if="step.learnt.length">
          · {{ t('you learnt {0}', step.learnt.map((id) => cardOf(id)?.title ?? id).join(', ')) }}</template
        >
      </p>
    </template>
    <p class="ask">{{ t('Is what I propose wide of the mark?') }}</p>
    <div class="two">
      <button class="btn soft" @click="nudge(0.5)">{{ t('Too easy') }}</button><button
        class="btn soft"
        @click="nudge(-0.5)"
      >
        {{ t('Too hard') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.now {
  display: grid;
  gap: 2px;
  margin-bottom: 12px;
}
.now strong {
  font: 800 28px/1.1 var(--display);
}
.ends {
  display: flex;
  justify-content: space-between;
  margin-top: 2px;
}
.stp {
  margin-top: 22px;
}
.say {
  margin-top: 10px;
  min-height: 2.9em;
}
.ask {
  margin: 14px 0 10px;
}
.two {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.two .btn {
  padding: 0 8px;
}
</style>
