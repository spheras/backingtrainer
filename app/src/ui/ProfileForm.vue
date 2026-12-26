<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, reactive } from 'vue';
import type { Profile } from '../core/types';
import { COLORS, profiles, saveProfile, enter, toast } from '../core/state';
import { LEVELS } from '../core/practice';
import { INSTRUMENTS } from '../core/instruments';
const p = defineProps<{ edit?: Profile; first?: boolean }>();
const emit = defineEmits<{ done: [] }>();
const f = reactive({
  name: p.edit?.name ?? '',
  kids: p.edit?.kids ?? false,
  level: p.edit?.level ?? 2,
  color: p.edit?.color ?? COLORS[profiles.value.length % COLORS.length],
  instrument: p.edit?.instrument ?? 'Flauta',
  goal: p.edit?.goal ?? 0,
});
const tr = computed(() => INSTRUMENTS.find((i) => i.name === f.instrument)?.transpose ?? 0);
async function save() {
  const x: Profile = {
    id: p.edit?.id ?? 'p' + Date.now().toString(36),
    created: p.edit?.created ?? Date.now(),
    ...f,
    name: f.name.trim() || t('Músico'),
    level: f.level,
    transpose: tr.value,
  };
  try {
    await saveProfile(x);
    if (!p.edit) {
      await enter(x);
      void navigator.storage?.persist?.().catch(() => {});
    }
    emit('done');
  } catch {
    toast(t('El navegador no deja guardar datos. ¿Estás en una ventana privada?'));
  }
}
</script>
<template>
  <form @submit.prevent="save">
    <label class="l"
      >{{ t('Nombre')
      }}<input
        v-model="f.name"
        type="text"
        maxlength="20"
        autocomplete="off"
        :placeholder="t('¿Cómo te llamas?')"
    /></label>
    <div class="cs" role="group" :aria-label="t('Color')">
      <button
        v-for="c in COLORS"
        :key="c"
        type="button"
        :style="{ background: c }"
        :aria-pressed="f.color === c"
        :aria-label="t('Color {0}', COLORS.indexOf(c) + 1)"
        @click="f.color = c"
      />
    </div>
    <div class="two">
      <button type="button" class="opt" :aria-pressed="!f.kids" @click="f.kids = false">
        <b>{{ t('Completo') }}</b><span>{{ t('Todas las piezas y todos los controles') }}</span></button
      ><button type="button" class="opt" :aria-pressed="f.kids" @click="f.kids = true">
        <b>{{ t('Infantil') }}</b><span>{{ t('Botones grandes, estrellas y nombres de las notas') }}</span>
      </button>
    </div>
    <template v-if="!f.kids"
      ><h3>{{ t('¿Qué tal lees?') }}</h3>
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
    <h3>{{ t('Instrumento') }}</h3>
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
      {{
        t(
          'La partitura se escribe transportada para que suene con la banda. Algunas piezas pueden quedar altas.',
        )
      }}
    </p>
    <template v-if="edit"
      ><h3>{{ t('Objetivo a la semana') }}</h3>
      <div class="ch">
        <button
          v-for="g in [0, 30, 60, 120, 240]"
          :key="g"
          type="button"
          class="chip"
          :aria-pressed="f.goal === g"
          @click="f.goal = g"
        >
          {{ g ? (g < 60 ? g + ' min' : g / 60 + ' h') : t('Ninguno') }}
        </button>
      </div></template
    >
    <button class="btn main big go">{{ edit ? t('Guardar') : t('Empezar') }}</button>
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
