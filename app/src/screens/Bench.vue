<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { t, tone } from '../core/i18n';
import { pieces, patchState, profile, settings, stateOf, states } from '../core/state';
import { channels } from '../fx/looks';
import { back, go } from '../core/nav';
import { mmss } from '../core/time';
import {
  artsOf,
  familyOf,
  FAMILIES,
  KINDS,
  noteName,
  paint,
  read,
  spansOf,
  tempo,
  write,
  type Family,
  type Kind,
  type Mode,
  type Recipe,
} from '../core/drills';
import {
  ART_NAMES,
  drillInfo,
  drillScore,
  FAMILY_NAMES,
  fit,
  keyTime,
  KIND_NAMES,
  MODE_NAMES,
  sleepy,
  SPAN_NAMES,
} from '../core/exercises';
import { engine } from '../audio/engine';
import { layoutScore, loadScore } from '../score/client';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import Wheel from '../ui/Wheel.vue';
/** Where an exercise is put together: what, in which key, how far and how. What is chosen is seen written at once. */
const START: Recipe = { kind: 'scale', key: 'G', mode: 'major', span: '1', art: 'legato' };
const r = computed<Recipe>(() => read(settings.bench) ?? START),
  id = computed(() => write(r.value)),
  info = computed(() => drillInfo(id.value)!),
  family = computed(() => familyOf(r.value)),
  kinds = computed(() => (Object.keys(KINDS) as Kind[]).filter((k) => KINDS[k].family === family.value)),
  first = (f: Family) => (Object.keys(KINDS) as Kind[]).find((k) => KINDS[k].family === f)!,
  modes = computed(() => KINDS[r.value.kind].modes as Mode[]),
  spans = computed(() => spansOf(r.value.kind, r.value.mode)),
  arts = computed(() => artsOf(r.value.kind, r.value.mode));
const set = (x: Partial<Recipe>) => (settings.bench = write(fit({ ...r.value, ...x })));
const time = computed(() => keyTime(states, pieces.value)),
  rare = computed(() => sleepy(time.value, r.value.mode, profile.value?.level ?? 1, r.value.key));

/** The speed stays when the rest changes: whoever is slow today is slow in every key */
const rate = ref(stateOf(id.value).rate),
  bpm = computed(() => Math.round((tempo(r.value) * rate.value) / info.value.beat)),
  figure = computed(() => (info.value.beat === 1.5 ? '♩.' : '♩'));
const faster = (d: number) =>
  (rate.value = Math.round(Math.min(1.3, Math.max(0.4, rate.value + d)) * 100) / 100);
async function play() {
  void engine().unlock();
  void patchState(id.value, { rate: rate.value });
  await go({ piece: id.value, stand: true, loop: null, suite: false, flowing: false });
}

/* ── What it will look like ──────────────────────────── */
const sheet = ref<HTMLElement>();
let turn = 0,
  soon = 0;
async function engrave() {
  const n = ++turn,
    w = sheet.value?.clientWidth;
  if (!w) return;
  const x = id.value;
  try {
    await loadScore({ data: drillScore(x), transpose: '', beat: info.value.beat });
    if (n !== turn) return;
    const l = await layoutScore({ width: w, zoom: w < 480 ? 0.95 : 1.15 });
    if (n === turn) sheet.value!.innerHTML = l.systems.slice(0, 3).join('');
  } catch {
    /* it is only a look: the stand says what went wrong */
  }
}
const ro = new ResizeObserver(() => {
  clearTimeout(soon);
  soon = window.setTimeout(engrave, 60);
});
watch(id, engrave);
onMounted(() => ro.observe(sheet.value!));
onBeforeUnmount(() => {
  turn++;
  clearTimeout(soon);
  ro.disconnect();
});
</script>
<template>
  <div
    class="screen bench"
    :style="{
      '--a': paint(family)[0],
      '--a-rgb': channels(paint(family)[0]),
      '--b': paint(family)[1],
      '--c': paint(family)[2],
    }"
  >
    <div class="wide">
      <header class="row">
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <div class="grow">
          <h1>{{ info.title }}</h1>
          <p class="dim row m">
            <Level :n="info.level" /><span class="num">{{ mmss(info.duration / rate) }}</span
            ><span>{{ info.subtitle }}</span>
          </p>
        </div>
      </header>
      <div ref="sheet" class="sheet" aria-hidden="true" />
      <div class="cols">
        <section>
          <h2>{{ t('Key') }}</h2>
          <Wheel :mode="r.mode" :value="r.key" :time="time" @pick="(key, mode) => set({ key, mode })" />
          <button class="btn soft rare" @click="set({ key: rare })">
            <Icon name="spark" />{{ t('One you hardly play: {0}', tone(noteName(rare))) }}
          </button>
          <p class="dim small c">{{ t('The warmer its colour, the more you have practised it.') }}</p>
        </section>
        <section>
          <h2>{{ t('What to practise') }}</h2>
          <div class="fam" role="group" :aria-label="t('Family')">
            <button
              v-for="f in FAMILIES"
              :key="f"
              :aria-pressed="f === family"
              :style="{ '--a': paint(f)[1], '--a-rgb': channels(paint(f)[1]), '--c': paint(f)[2] }"
              @click="f === family || set({ kind: first(f) })"
            >
              {{ t(FAMILY_NAMES[f]) }}
            </button>
          </div>
          <div v-if="kinds.length > 1" class="chips" role="group" :aria-label="t('Exercise')">
            <button
              v-for="k in kinds"
              :key="k"
              class="chip"
              :aria-pressed="k === r.kind"
              @click="set({ kind: k })"
            >
              {{ t(KIND_NAMES[k]) }}
            </button>
          </div>
          <template v-if="modes.length > 1"
            ><h3>{{ t(family === 'arpeggios' ? 'Chord' : 'Mode') }}</h3>
            <div class="chips" role="group" :aria-label="t(family === 'arpeggios' ? 'Chord' : 'Mode')">
              <button
                v-for="m in modes"
                :key="m"
                class="chip"
                :aria-pressed="m === r.mode"
                @click="set({ mode: m })"
              >
                {{ t(m === 'minor' && !modes.includes('harmonic') ? 'Minor' : MODE_NAMES[m]) }}
              </button>
            </div></template
          >
          <h3>{{ t('How far') }}</h3>
          <div class="chips" role="group" :aria-label="t('How far')">
            <button
              v-for="s in spans"
              :key="s"
              class="chip"
              :aria-pressed="s === r.span"
              @click="set({ span: s })"
            >
              {{ t(SPAN_NAMES[s]) }}
            </button>
          </div>
          <template v-if="arts.length > 1"
            ><h3>{{ t('Articulation') }}</h3>
            <div class="chips" role="group" :aria-label="t('Articulation')">
              <button
                v-for="a in arts"
                :key="a"
                class="chip"
                :aria-pressed="a === r.art"
                @click="set({ art: a })"
              >
                {{ t(ART_NAMES[a]) }}
              </button>
            </div></template
          >
        </section>
      </div>
      <footer>
        <div class="spd">
          <button
            class="btn round soft"
            :aria-label="t('Slower')"
            :disabled="rate <= 0.4"
            @click="faster(-0.05)"
          >
            <Icon name="minus" /></button
          ><b class="num">{{ figure }} = {{ bpm }}</b
          ><button
            class="btn round soft"
            :aria-label="t('Faster')"
            :disabled="rate >= 1.3"
            @click="faster(0.05)"
          >
            <Icon name="plus" />
          </button>
        </div>
        <button class="btn main big" @click="play"><Icon name="play" :size="28" />{{ t('Play') }}</button>
      </footer>
    </div>
  </div>
</template>
<style scoped>
.bench {
  padding-bottom: 0;
  background: linear-gradient(var(--a), var(--bg) 420px);
}
h1 {
  font-size: clamp(23px, 5.4vw, 34px);
}
.m {
  flex-wrap: wrap;
  gap: 2px 12px;
  margin-top: 4px;
  font-size: 15px;
}
.sheet {
  position: relative;
  height: 176px;
  margin: 16px 0 6px;
  padding: 6px 4px 0;
  border-radius: var(--r);
  overflow: hidden;
  background: #fbf4e4;
  color: #221d16;
  box-shadow: inset 0 0 0 1px #00000014;
}
.sheet::after {
  content: '';
  position: absolute;
  inset: auto 0 0;
  height: 34px;
  border-radius: 0 0 var(--r) var(--r);
  background: linear-gradient(#fbf4e400, #fbf4e4 85%);
}
.sheet :deep(svg) {
  display: block;
  width: 100%;
  height: auto;
  fill: currentColor;
}
section {
  margin-top: 20px;
}
h2 {
  font-size: 22px;
  margin-bottom: 12px;
}
h3 {
  font-size: 17px;
  margin: 18px 0 9px;
  color: var(--dim);
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.fam {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.fam button {
  flex: 1 0 auto;
  min-height: 50px;
  padding: 0 16px;
  border-radius: 16px;
  font: 700 17px var(--display);
  background: linear-gradient(rgb(var(--a-rgb) / 55%) 0 0), var(--bg);
  color: var(--ink);
  transition: background-color 0.2s;
}
.fam [aria-pressed='true'] {
  background: var(--c);
  color: #1b1410;
}
.rare {
  display: flex;
  width: min(100%, 380px);
  margin: 14px auto 8px;
}
.c {
  text-align: center;
}
footer {
  position: sticky;
  bottom: 0;
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 14px;
  margin: 18px -20px 0;
  padding: 22px 20px calc(16px + var(--sb));
  background: linear-gradient(#0c202700, var(--bg) 26%);
}
footer .big {
  flex: 1;
  padding: 0 18px;
}
.spd {
  display: flex;
  align-items: center;
  gap: 4px;
}
.spd b {
  min-width: 74px;
  text-align: center;
  white-space: nowrap;
  font: 700 18px var(--display);
}
@media (min-width: 800px) {
  .cols {
    display: grid;
    grid-template-columns: 380px minmax(0, 1fr);
    gap: 20px 48px;
  }
  .sheet {
    height: 210px;
  }
  footer {
    justify-content: flex-end;
  }
  footer .big {
    flex: 0 1 380px;
  }
}
</style>
