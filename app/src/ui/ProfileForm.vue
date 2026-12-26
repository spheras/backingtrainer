<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, reactive } from 'vue';
import type { Profile } from '../core/types';
import { COLORS, profile, profiles, saveProfile, enter, toast } from '../core/state';
import { LEVELS } from '../core/practice';
import { declare, level, tutoring } from '../core/coach';
import { INSTRUMENTS } from '../core/instruments';
const p = defineProps<{ edit?: Profile; first?: boolean }>();
const emit = defineEmits<{ done: [] }>();
/** The level of somebody who plays is the one the tutor has seen, and not what was said on the first day */
const shown =
  p.edit && p.edit.id === profile.value?.id && tutoring.value ? level.value : (p.edit?.level ?? 2);
const f = reactive({
  name: p.edit?.name ?? '',
  kids: p.edit?.kids ?? false,
  level: shown,
  color: p.edit?.color ?? COLORS[profiles.value.length % COLORS.length],
  instrument: p.edit?.instrument ?? 'Flute',
  goal: p.edit?.goal ?? 0,
});
const tr = computed(() => INSTRUMENTS.find((i) => i.name === f.instrument)?.transpose ?? 0);
async function save() {
  const x: Profile = {
    id: p.edit?.id ?? 'p' + Date.now().toString(36),
    created: p.edit?.created ?? Date.now(),
    ...f,
    name: f.name.trim() || t('Musician'),
    level: p.edit && f.level === shown ? p.edit.level : f.level,
    transpose: tr.value,
  };
  try {
    if (p.edit && f.level !== shown) await declare(f.level);
    await saveProfile(x);
    if (!p.edit) {
      await enter(x);
      void navigator.storage?.persist?.().catch(() => {});
    }
    emit('done');
  } catch {
    toast(t('The browser does not allow data to be saved. Are you in a private window?'));
  }
}
</script>
<template>
  <form @submit.prevent="save">
    <label class="l"
      >{{ t('Name')
      }}<input
        v-model="f.name"
        type="text"
        maxlength="20"
        autocomplete="off"
        :placeholder="t('What is your name?')"
    /></label>
    <div class="cs" role="group" :aria-label="t('Colour')">
      <button
        v-for="c in COLORS"
        :key="c"
        type="button"
        :style="{ background: c }"
        :aria-pressed="f.color === c"
        :aria-label="t('Colour {0}', COLORS.indexOf(c) + 1)"
        @click="f.color = c"
      />
    </div>
    <div class="two">
      <button type="button" class="opt" :aria-pressed="!f.kids" @click="f.kids = false">
        <b>{{ t('Complete') }}</b><span>{{ t('Every piece and every control') }}</span></button
      ><button type="button" class="opt" :aria-pressed="f.kids" @click="f.kids = true">
        <b>{{ t('For children') }}</b><span>{{ t('Big buttons, stars and note names') }}</span>
      </button>
    </div>
    <template v-if="!f.kids"
      ><h3>{{ t('How well do you read?') }}</h3>
      <div class="ch">
        <button
          v-for="n in 5"
          :key="n"
          type="button"
          class="chip"
          :aria-pressed="f.level === n"
          @click="f.level = n"
        >
          {{ t(LEVELS[n]) }}
        </button>
      </div></template
    >
    <h3>{{ t('Instrument') }}</h3>
    <div class="ch">
      <button
        v-for="i in INSTRUMENTS"
        :key="i.name"
        type="button"
        class="chip"
        :aria-pressed="f.instrument === i.name"
        @click="f.instrument = i.name"
      >
        {{ t(i.name) }}
      </button>
    </div>
    <p v-if="tr" class="dim small">
      {{ t('The score is written transposed, to sound with the band. Some pieces may lie high.') }}
    </p>
    <template v-if="edit"
      ><h3>{{ t('Weekly goal') }}</h3>
      <div class="ch">
        <button
          v-for="g in [0, 30, 60, 120, 240]"
          :key="g"
          type="button"
          class="chip"
          :aria-pressed="f.goal === g"
          @click="f.goal = g"
        >
          {{ g ? (g < 60 ? g + ' min' : g / 60 + ' h') : t('None') }}
        </button>
      </div></template
    >
    <button class="btn main big go">{{ edit ? t('Save') : t('Start') }}</button>
  </form>
</template>
<style scoped>
.l {
  display: block;
  font-weight: 600;
}
.l input {
  margin-top: 6px;
  font-size: 19px;
  font-weight: 400;
}
.cs {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 16px 0;
}
.cs button {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  transition: transform 0.2s var(--ease);
}
.cs [aria-pressed='true'] {
  box-shadow:
    0 0 0 3px var(--bg2),
    0 0 0 6px var(--ink);
}
.two {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.opt {
  text-align: left;
  padding: 16px;
  border-radius: 20px;
  background: var(--card);
  border: 3px solid #0000;
  transition: border-color 0.2s;
}
.opt b {
  display: block;
  font: 700 20px var(--display);
}
.opt span {
  color: var(--dim);
  font-size: 15px;
  line-height: 1.3;
  display: block;
  margin-top: 4px;
}
.opt[aria-pressed='true'] {
  border-color: var(--amber);
}
h3 {
  font-size: 18px;
  margin: 20px 0 8px;
}
.ch {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 8px;
}
.go {
  width: 100%;
  margin-top: 22px;
}
</style>
