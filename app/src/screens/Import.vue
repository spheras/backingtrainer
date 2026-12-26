<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, onBeforeUnmount, reactive, ref, shallowRef } from 'vue';
import type { PieceInfo } from '../core/types';
import { TimeMap, barAt } from '../core/time';
import { grade } from '../core/grade';
import { LEVELS } from '../core/practice';
import { db } from '../core/db';
import { refreshPieces, speaker, toast } from '../core/state';
import { back, swap } from '../core/nav';
import { engine } from '../audio/engine';
import { voice } from '../audio/voice';
import { loadScore, type Parsed } from '../score/client';
import Icon from '../ui/Icon.vue';
const e = engine(),
  step = ref<1 | 2 | 3>(1),
  busy = ref(false),
  error = ref('');
const files = reactive<{ score: File | null; backing: File | null; solo: File | null }>({
  score: null,
  backing: null,
  solo: null,
});
const parsed = shallowRef<Parsed>(),
  meta = reactive({ title: '', composer: '', level: 3, kids: false }),
  mode = ref<'steady' | 'tap'>('steady'),
  bpm = ref(100),
  first = ref(0.5),
  taps = ref<number[]>([]),
  running = ref<'' | 'tap' | 'check'>(''),
  now = ref(0);
const SLOTS = [
  ['score', t('Partitura'), t('MusicXML (.musicxml, .xml o .mxl)'), '.musicxml,.xml,.mxl'],
  [
    'backing',
    t('Acompañamiento'),
    t('Opcional: el audio de la banda, sin el solo (mp3, ogg, m4a, wav)'),
    'audio/*',
  ],
  ['solo', t('Solo de guía'), t('Opcional: solo tu instrumento, para poder subirlo y bajarlo'), 'audio/*'],
] as const;
const alone = computed(() => !files.backing),
  slots = computed(() => SLOTS.filter((s) => s[0] !== 'solo' || !alone.value));
const beat = computed(() =>
  parsed.value?.bars[0]
    ? parsed.value.meter[1] === 8 && parsed.value.meter[0] % 3 === 0
      ? 1.5
      : 4 / parsed.value.meter[1]
    : 1,
);
const map = computed(() => {
  const p = parsed.value;
  if (!p) return null;
  try {
    return mode.value === 'steady'
      ? TimeMap.steady(bpm.value * beat.value, first.value, p.end)
      : TimeMap.taps(
          taps.value.map((t, i) => [p.bars[i].q, t] as [number, number]),
          p.end,
        );
  } catch {
    return null;
  }
});
const over = computed(() =>
  map.value && parsed.value && !alone.value ? map.value.sec(parsed.value.end) - e.duration : 0,
);
function choose(k: 'score' | 'backing' | 'solo', ev: Event) {
  const f = (ev.target as HTMLInputElement).files?.[0];
  if (f) files[k] = f;
}
async function read() {
  if (!files.score) return;
  busy.value = true;
  error.value = '';
  try {
    const p = await loadScore({ data: await files.score.arrayBuffer(), transpose: '', beat: 0 });
    await e.unlock();
    if (files.backing)
      try {
        await e.load(await files.backing.arrayBuffer(), files.solo ? await files.solo.arrayBuffer() : null);
      } catch {
        throw new Error(t('Este navegador no entiende ese audio. Prueba con mp3.'));
      }
    parsed.value = p;
    meta.title = p.title || files.score.name.replace(/\.\w+$/, '');
    meta.composer = p.composer;
    if (alone.value) {
      mode.value = 'steady';
      first.value = 0.3;
      bpm.value = Math.round((p.tempo || 100 * beat.value) / beat.value);
    } else
      bpm.value = Math.min(
        220,
        Math.max(30, Math.round((60 * p.end) / beat.value / Math.max(1, e.duration - 2))),
      );
    taps.value = [];
    step.value = 2;
  } catch (x) {
    error.value = x instanceof Error ? x.message : String(x);
  } finally {
    busy.value = false;
  }
}
let raf = 0;
/** Without a band the melody is made here, at the tempo that has been chosen */
const long = () => map.value!.sec(parsed.value!.end) + 1.2;
async function run(kind: 'tap' | 'check') {
  halt();
  if (alone.value && map.value) {
    await e.load(null, null, long());
    await e.join(await voice(parsed.value!.notes, (q) => map.value!.sec(q), e.ctx, long()));
  }
  e.delay = speaker.value.delay;
  e.volume('band', 0.9);
  e.volume('solo', 0.7);
  e.volume('click', kind === 'check' ? 0.8 : 0);
  const p = parsed.value!,
    m = map.value;
  if (kind === 'tap') taps.value = [];
  const clicks =
    kind === 'check' && m
      ? p.bars
          .flatMap((b) => b.beats.map((q, i) => ({ at: m.sec(q), strong: i === 0 })))
          .filter((c) => c.at > 0)
      : [];
  running.value = kind;
  await e.start(
    (n) =>
      n
        ? null
        : {
            from: 0,
            to: e.duration - 0.1,
            rate: 1,
            count: [],
            accents: 1,
            countLength: 0,
            tail: 0.05,
            clicks,
          },
    false,
  );
  const f = () => {
    if (!running.value) return;
    const w = e.where();
    now.value = w.media;
    if (w.state === 'done') halt();
    else raf = requestAnimationFrame(f);
  };
  raf = requestAnimationFrame(f);
}
function halt() {
  cancelAnimationFrame(raf);
  if (running.value) e.stop();
  running.value = '';
}
function mark() {
  const p = parsed.value!;
  if (running.value !== 'tap' || taps.value.length >= p.bars.length) return;
  const t = e.where().media,
    l = taps.value.at(-1);
  if (l !== undefined && t - l < 0.25) return;
  taps.value = [...taps.value, t];
  if (taps.value.length === p.bars.length) halt();
}
const bar = computed(() =>
  map.value && parsed.value && running.value === 'check'
    ? barAt(parsed.value.bars, map.value.pos(now.value)).i + 1
    : 0,
);
function toSave() {
  halt();
  if (!map.value) return;
  meta.level = grade(parsed.value!.notes, map.value);
  step.value = 3;
}
async function save() {
  const p = parsed.value!,
    m = map.value!,
    id = 'mia-' + Date.now().toString(36);
  busy.value = true;
  const ps = p.notes.map((n) => n[2]),
    PAL: [string, string, string][] = [
      ['#12343b', '#2c7a7b', '#ffb454'],
      ['#2b2050', '#7a5cc4', '#ffc2d4'],
      ['#5b2a4a', '#e06c5a', '#ffd28a'],
      ['#0b3350', '#1f8a9e', '#ffe08a'],
      ['#174a3a', '#5fa84f', '#ffe36e'],
    ];
  const k = Math.max(1, Math.floor(ps.length / 28));
  const info: PieceInfo = {
    id,
    title: meta.title.trim() || t('Sin título'),
    subtitle: '',
    composer: meta.composer.trim(),
    collection: 'Las mías',
    kids: meta.kids,
    level: meta.level,
    duration: alone.value ? long() : e.duration,
    bpm: Math.round((60 * p.end) / (m.sec(p.end) - m.sec(0))),
    keyName: '',
    palette: PAL[p.notes.length % PAL.length],
    ambience: 'fireflies',
    instrument: 'Solo',
    range: [Math.min(...ps), Math.max(...ps)],
    contour: ps.filter((_, i) => i % k === 0).slice(0, 32),
    size: (files.backing?.size ?? 0) + files.score!.size + (files.solo?.size ?? 0),
    rev: '1',
    imported: true,
    ...(alone.value ? { alone: true } : {}),
    meter: p.meter,
    beat: beat.value,
    swing: false,
    bars: p.bars.length,
    end: p.end,
    map: { q: m.q, t: m.t },
    solo: p.notes,
    band: [],
    parts: [],
    fire: [p.bars[p.bars.length - 1].q],
    reasons: [],
    about: '',
    rights: '',
    credits: '',
    hasSolo: !alone.value && !!files.solo,
  };
  try {
    await (
      await db()
    ).put('pieces', {
      id,
      info: JSON.parse(JSON.stringify(info)),
      score: files.score!,
      ...(files.backing ? { backing: files.backing } : {}),
      ...(files.solo && !alone.value ? { solo: files.solo } : {}),
    });
    await refreshPieces();
    void swap({ importing: false, piece: id });
  } catch (x) {
    toast(
      (x as Error).name === 'QuotaExceededError'
        ? t('No queda sitio en el dispositivo')
        : t('No se ha podido guardar la pieza'),
    );
  } finally {
    busy.value = false;
  }
}
const key = (ev: KeyboardEvent) => {
  if (running.value === 'tap' && ev.key === ' ') {
    ev.preventDefault();
    if (!ev.repeat) mark();
  }
};
addEventListener('keydown', key);
onBeforeUnmount(() => {
  halt();
  e.unload();
  removeEventListener('keydown', key);
});
</script>
<template>
  <div class="screen">
    <div class="mid">
      <header class="row">
        <button
          class="btn round soft"
          :aria-label="t('Volver')"
          @click="step > 1 ? (halt(), step--) : back()"
        >
          <Icon name="back" />
        </button>
        <h1>{{ t('Añadir una pieza') }}</h1>
      </header>
      <template v-if="step === 1"
        ><label v-for="[k, t, n, a] in slots" :key="k" class="slot panel" :class="{ ok: files[k] }"
          ><Icon :name="files[k] ? 'check' : k === 'score' ? 'file' : 'music'" :size="28" /><span class="grow"
            ><b>{{ t }}</b
            ><small>{{ files[k]?.name ?? n }}</small></span
          ><input type="file" :accept="a" @change="choose(k, $event)"
        /></label>
        <p v-if="error" role="alert" class="er">{{ t(error) }}</p>
        <p class="dim">
          {{
            t(
              'Con la partitura basta: si no tienes acompañamiento, la app te da el tempo y toca la melodía para que la oigas.',
            )
          }}
        </p>
        <p class="dim">
          {{ t('Todo se queda en este dispositivo: los archivos no se envían a ningún sitio.') }}
        </p>
        <button class="btn main big next" :disabled="!files.score || busy" @click="read">
          {{ busy ? t('Leyendo…') : t('Seguir') }}
        </button></template
      >
      <template v-else-if="step === 2"
        ><h2>{{ alone ? t('¿A qué tempo?') : t('Casar la partitura con el audio') }}</h2>
        <div v-if="!alone" class="row wrap">
          <button
            class="chip"
            :aria-pressed="mode === 'steady'"
            @click="
              halt();
              mode = 'steady';
            "
          >
            {{ t('Va a tempo fijo') }}</button><button
            class="chip"
            :aria-pressed="mode === 'tap'"
            @click="
              halt();
              mode = 'tap';
            "
          >
            {{ t('El tempo se mueve') }}
          </button>
        </div>
        <div v-if="mode === 'steady'" class="panel">
          <div class="row f">
            <span class="grow">{{ t('Pulsos por minuto') }}</span><button
              class="btn round soft"
              :aria-label="t('Menos')"
              @click="bpm = Math.max(20, bpm - 1)"
            >
              <Icon name="minus" /></button
            ><input
              v-model.number="bpm"
              type="number"
              min="20"
              max="300"
              step="0.1"
              :aria-label="t('Pulsos por minuto')"
            /><button class="btn round soft" :aria-label="t('Más')" @click="bpm = Math.min(300, bpm + 1)">
              <Icon name="plus" />
            </button>
          </div>
          <div v-if="!alone" class="row f">
            <span class="grow">{{ t('Segundo en que empieza el primer compás') }}</span><button
              class="btn round soft"
              :aria-label="t('Antes')"
              @click="first = Math.max(0, +(first - 0.02).toFixed(2))"
            >
              <Icon name="minus" /></button
            ><input
              v-model.number="first"
              type="number"
              min="0"
              max="60"
              step="0.01"
              :aria-label="t('Inicio en segundos')"
            /><button
              class="btn round soft"
              :aria-label="t('Después')"
              @click="first = +(first + 0.02).toFixed(2)"
            >
              <Icon name="plus" />
            </button>
          </div>
        </div>
        <div v-else class="panel tap">
          <p>
            {{ t('Pon la música y toca el botón al') }} <b>{{ t('empezar cada compás') }}</b>{{
              t('. Si te cansas antes del final, el resto sigue al último tempo.')
            }}
          </p>
          <button v-if="running === 'tap'" class="pad press" @pointerdown.prevent="mark">
            <b class="num">{{ taps.length }}</b>{{ t('de {0} compases', parsed!.bars.length) }}</button
          ><button v-else class="btn soft" @click="run('tap')">
            <Icon name="play" />{{ taps.length ? t('Marcar otra vez') : t('Empezar a marcar') }}</button
          ><button v-if="running === 'tap'" class="btn soft" @click="halt">{{ t('Terminar') }}</button>
        </div>
        <p v-if="over > 1.5" class="er">
          {{
            t(
              'Con estos datos la partitura dura {0} segundos más que el audio. Revisa el tempo.',
              Math.round(over),
            )
          }}
        </p>
        <div class="row acts">
          <button
            class="btn soft grow"
            :disabled="!map || running === 'tap'"
            @click="running ? halt() : run('check')"
          >
            <Icon :name="running === 'check' ? 'pause' : 'play'" />{{
              running === 'check'
                ? t('Compás {0}', bar)
                : alone
                  ? t('Escuchar cómo queda')
                  : t('Comprobar con metrónomo')
            }}</button
          ><button class="btn main grow" :disabled="!map || running === 'tap'" @click="toSave">
            {{ t('Seguir') }}
          </button>
        </div></template
      >
      <template v-else
        ><label class="l">{{ t('Título') }}<input v-model="meta.title" type="text" maxlength="80" /></label
        ><label class="l"
          >{{ t('Compositor') }}<input v-model="meta.composer" type="text" maxlength="80"
        /></label>
        <h2>{{ t('Nivel') }}</h2>
        <div class="row wrap">
          <button
            v-for="n in 5"
            :key="n"
            class="chip"
            :aria-pressed="meta.level === n"
            @click="meta.level = n"
          >
            {{ t(LEVELS[n]) }}
          </button>
        </div>
        <p class="dim">{{ t('Propuesto a partir de las notas. Cámbialo si no te convence.') }}</p>
        <button class="btn main big next" :disabled="busy" @click="save">{{ t('Guardar') }}</button></template
      >
    </div>
  </div>
</template>
<style scoped>
header {
  margin-bottom: 22px;
}
h1 {
  font-size: clamp(26px, 5vw, 36px);
}
h2 {
  font-size: 23px;
  margin: 6px 0 12px;
}
.slot {
  display: flex;
  align-items: center;
  gap: 18px;
  margin-bottom: 12px;
  cursor: pointer;
  border: 2px dashed var(--line);
  position: relative;
}
.slot.ok {
  border: 2px solid var(--teal);
}
.slot b {
  display: block;
  font: 700 20px var(--display);
}
.slot small {
  color: var(--dim);
  font-size: 15px;
  overflow-wrap: anywhere;
}
.slot input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
}
.next {
  width: 100%;
  margin-top: 22px;
}
.wrap {
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.f {
  min-height: 64px;
  flex-wrap: wrap;
  gap: 10px;
}
.f > span {
  flex: 1 1 180px;
}
.f input {
  width: 104px;
  text-align: center;
}
.tap {
  display: grid;
  justify-items: center;
  text-align: center;
  gap: 16px;
}
.pad {
  width: 190px;
  height: 190px;
  border-radius: 50%;
  background: var(--coral);
  color: var(--on);
  font-weight: 600;
}
.pad b {
  display: block;
  font: 800 60px/1 var(--display);
}
.acts {
  margin-top: 16px;
  flex-wrap: wrap;
}
.er {
  color: #ffc4b3;
  margin: 12px 0;
}
.l {
  display: block;
  font-weight: 600;
  margin-bottom: 16px;
}
.l input {
  margin-top: 6px;
  font-weight: 400;
}
</style>
