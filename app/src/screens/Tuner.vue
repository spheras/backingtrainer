<script setup lang="ts">
import { t, tone } from '../core/i18n';
import { onBeforeUnmount, ref, shallowRef } from 'vue';
import { engine } from '../audio/engine';
import { useBusy } from '../core/awake';
import { hark } from '../audio/hark';
import { out } from '../audio/out';
import { NOTES, toHz, toNote } from '../audio/pitch';
import { profile, settings } from '../core/state';
import ConcertA from '../ui/ConcertA.vue';
import Icon from '../ui/Icon.vue';
import MicCheck from '../ui/MicCheck.vue';
import Leaning from '../ui/tuner/Leaning.vue';
import { FAIR, Notes, paint, type Known, type Point } from '../ui/tuner/stage';
const on = ref(false),
  error = ref(''),
  note = ref<ReturnType<typeof toNote> | null>(null),
  shown = ref(0),
  cv = ref<HTMLCanvasElement>(),
  drone = ref<number | null>(null),
  steady = ref<number | null>(null),
  /** what is known of each note since this page was opened */ known = shallowRef<Known[]>([]);
useBusy(() => on.value);
let unhear: (() => void) | null = null,
  trace: Point[] = [],
  notes = new Notes(),
  learnt = 0,
  glow = 0,
  coming: { midi: number; since: number } | null = null,
  /** since when nothing is heard */ lost = 0,
  voices: OscillatorNode[] = [],
  gain: GainNode | null = null,
  busy = false,
  late = 0,
  gone = false;
async function listen() {
  if (busy) return;
  busy = true;
  error.value = '';
  late = window.setTimeout(() => (error.value = t('Waiting for the device to give the microphone…')), 3000);
  trace = [];
  try {
    unhear = await hark(heard, undefined, undefined, () => {
      stop();
      error.value = t('Nothing comes in through the microphone.');
    });
    error.value = '';
    on.value = true;
    if (gone || document.hidden) stop();
  } catch (x) {
    error.value = (x as Error).message;
  } finally {
    clearTimeout(late);
    busy = false;
  }
}
function stop() {
  unhear?.();
  unhear = null;
  on.value = false;
  note.value = null;
  steady.value = null;
}
/** What moves by itself is for whoever has not asked for stillness */
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
function heard(hz: number | null, db: number) {
  const now = performance.now() / 1000,
    n = hz ? toNote(hz, settings.a4) : null,
    same = !!n && note.value?.midi === n.midi,
    dt = Math.min(0.1, now - (trace.at(-1)?.t ?? now));
  // On the way from one note to another there are others that nobody plays
  coming = n && !same ? (coming?.midi === n.midi ? coming : { midi: n.midi, since: now }) : null;
  // An octave or a twelfth away it is nearly always the same note, badly heard
  const far = n && note.value ? Math.abs(n.midi - note.value.midi) : 0;
  if (coming && now - coming.since < (far === 12 || far === 19 || far === 24 ? 0.2 : 0.05)) return draw(now);
  if (n) {
    shown.value = same ? shown.value + (n.cents - shown.value) * 0.25 : n.cents;
    note.value = n;
    lost = 0;
    trace.push({
      t: now,
      c: shown.value,
      loud: Math.min(1, Math.max(0, (db + 50) / 38)),
      ...(!same && { name: tone(n.name) }),
    });
  } else {
    // What is lost for an instant does not cut the line
    lost ||= now;
    if (now - lost < 0.1) return draw(now);
    if (trace.at(-1)?.c !== null) trace.push({ t: now, c: null, loud: 0 });
    if (now - lost > 0.4) note.value = null;
  }
  notes.hear(n?.midi ?? null, n?.cents ?? 0, now);
  if (now - learnt > 0.4) {
    learnt = now;
    known.value = notes.known;
  }
  // It lights up in a second, and goes out in half
  glow = Math.min(1, Math.max(0, glow + (n && Math.abs(shown.value) < FAIR ? dt : -2 * dt)));
  while (trace.length && now - trace[0].t > 14) trace.shift();
  const l = trace.filter((p) => p.c !== null && now - p.t < 1.5).map((p) => p.c!);
  if (n && l.length > 40) {
    const m = l.reduce((a, b) => a + b) / l.length;
    steady.value = Math.sqrt(l.reduce((a, b) => a + (b - m) ** 2, 0) / l.length);
  } else steady.value = null;
  draw(now);
}
function draw(now: number) {
  const c = cv.value;
  if (!c) return;
  const w = c.clientWidth,
    h = c.clientHeight,
    r = Math.min(2, devicePixelRatio);
  if (c.width !== Math.round(w * r) || c.height !== Math.round(h * r)) {
    c.width = Math.round(w * r);
    c.height = Math.round(h * r);
  }
  const g = c.getContext('2d')!;
  g.setTransform(r, 0, 0, r, 0, 0);
  paint(g, w, h, trace, now, glow, still);
}
/** What was learnt of the notes is forgotten: another instrument, or cold and warm */
function afresh() {
  notes = new Notes();
  known.value = [];
}
function hold(m: number) {
  const c = engine().ctx;
  void engine().unlock();
  const was = drone.value;
  quiet();
  if (was === m) return;
  drone.value = m;
  gain = c.createGain();
  gain.gain.setValueAtTime(0, c.currentTime);
  gain.gain.linearRampToValueAtTime(0.2, c.currentTime + 0.08);
  gain.connect(out(c));
  voices = [1, 2, 3].map((k, i) => {
    const o = c.createOscillator(),
      g = c.createGain();
    o.frequency.value = toHz(m, settings.a4) * k;
    g.gain.value = [1, 0.35, 0.12][i];
    o.connect(g).connect(gain!);
    o.start();
    return o;
  });
}
function quiet() {
  if (gain) {
    const c = engine().ctx,
      t = c.currentTime;
    gain.gain.cancelScheduledValues(t);
    gain.gain.setTargetAtTime(0, t, 0.03);
    voices.forEach((v) => v.stop(t + 0.3));
  }
  gain = null;
  voices = [];
  drone.value = null;
}
const hide = () => {
  if (document.hidden) {
    stop();
    quiet();
  }
};
document.addEventListener('visibilitychange', hide);
onBeforeUnmount(() => {
  gone = true;
  stop();
  quiet();
  document.removeEventListener('visibilitychange', hide);
});
const ok = () => !!note.value && Math.abs(shown.value) < FAIR;
</script>
<template>
  <div class="screen">
    <div class="mid">
      <h1>{{ t('Tuner') }}</h1>
      <div v-if="on" class="panel stage" :class="{ ok: ok() }">
        <canvas ref="cv" aria-hidden="true" />
        <div class="n">
          <b>{{ note ? tone(note.name) : '–' }}</b><sub v-if="note">{{ note.octave }}</sub>
        </div>
        <div class="say">
          <p class="num big">
            {{
              !note
                ? t('Play a long note')
                : ok()
                  ? t('In tune')
                  : t(shown > 0 ? '{0} cents sharp' : '{0} cents flat', Math.abs(Math.round(shown)))
            }}
          </p>
          <p class="dim">
            {{
              steady === null
                ? t('The ribbon is your sound: on the string, in tune')
                : steady < 5
                  ? t('Very steady')
                  : steady < 12
                    ? t('With vibrato, or moving a little')
                    : t('It moves quite a lot: support the air more')
            }}
          </p>
        </div>
        <span class="side up" aria-hidden="true">{{ t('Too high') }}</span><span
          class="side down"
          aria-hidden="true"
          >{{ t('Too low') }}</span
        >
        <button class="btn soft end" @click="stop">{{ t('Stop') }}</button>
      </div>
      <div v-else class="panel main">
        <Icon name="mic" :size="54" />
        <p>{{ t('Play a note and see whether it is sharp or flat, and whether it stays still.') }}</p>
        <p v-if="error" role="alert" class="er">{{ error }}</p>
        <button class="btn main big" @click="listen">{{ t('Start') }}</button>
        <MicCheck />
      </div>
      <div v-if="on || known.length" class="panel">
        <div class="row">
          <h2 class="grow">{{ t('How each of your notes is') }}</h2>
          <button v-if="known.length" class="btn soft" @click="afresh">{{ t('Start afresh') }}</button>
        </div>
        <Leaning v-if="known.length" :notes="known" :now="note?.midi" @hear="hold" />
        <p v-else class="dim">
          {{
            t('Hold several notes, one after another: each one stays here, with how sharp or flat it was.')
          }}
        </p>
        <p v-if="known.length" class="dim small">
          {{ t('Arrow up, sharp; down, flat. Touch a note to hear it in tune.') }}
        </p>
      </div>
      <div class="panel">
        <div class="row">
          <h2 class="grow">{{ t('Reference note') }}</h2>
          <button v-if="drone !== null" class="btn soft" @click="quiet">{{ t('Silence') }}</button>
        </div>
        <div class="keys">
          <button
            v-for="m in 12"
            :key="m"
            class="chip"
            :aria-pressed="drone === m + 66"
            @click="hold(m + 66)"
          >
            {{ tone(NOTES[(m + 66) % 12]) }}
          </button>
        </div>
        <ConcertA />
        <p v-if="profile?.transpose" class="dim small">
          {{
            t(
              'The names are of concert pitch, not the notes written for {0}.',
              t(profile.instrument).toLowerCase(),
            )
          }}
        </p>
      </div>
    </div>
  </div>
</template>
<style scoped>
h1 {
  font-size: clamp(28px, 5vw, 40px);
  margin-bottom: 20px;
}
h2 {
  font-size: 21px;
}
.panel {
  margin-bottom: 12px;
}
.main {
  display: grid;
  justify-items: center;
  text-align: center;
  gap: 14px;
  padding: 30px 20px;
}
.stage {
  position: relative;
  height: clamp(340px, 54vh, 560px);
  padding: 0;
  overflow: hidden;
}
canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
.n {
  position: absolute;
  left: 22px;
  top: 14px;
  font: 800 clamp(56px, 13vmin, 104px)/1 var(--display);
}
.n sub {
  font-size: 0.3em;
  opacity: 0.6;
}
.say {
  position: absolute;
  right: 20px;
  top: 20px;
  width: 56%;
  text-align: right;
}
.big {
  font: 700 clamp(20px, 4vmin, 30px) var(--display);
}
.ok .big {
  color: #7fe3cd;
}
.side {
  position: absolute;
  left: 14px;
  font-size: 14px;
  color: var(--dim);
}
.up {
  top: 37%;
}
.down {
  bottom: 15%;
}
.end {
  position: absolute;
  right: 14px;
  bottom: 12px;
}
.er {
  color: #ffc4b3;
}
.keys {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 12px 0;
}
.keys .chip {
  background: var(--card2);
  color: var(--ink);
  min-width: 62px;
}
.keys .chip[aria-pressed='true'] {
  background: var(--ink);
  color: var(--bg);
}
</style>
