<script setup lang="ts">
import { t, tone } from '../core/i18n';
import { onBeforeUnmount, ref } from 'vue';
import { engine } from '../audio/engine';
import { NOTES, pitch, toHz, toNote } from '../audio/pitch';
import { profile, settings } from '../core/state';
import Icon from '../ui/Icon.vue';
const on = ref(false),
  error = ref(''),
  note = ref<ReturnType<typeof toNote> | null>(null),
  shown = ref(0),
  cv = ref<HTMLCanvasElement>(),
  drone = ref<number | null>(null),
  steady = ref<number | null>(null);
let stream: MediaStream | null = null,
  src: MediaStreamAudioSourceNode | null = null,
  an: AnalyserNode,
  raf = 0,
  trace: (number | null)[] = [],
  miss = 0,
  voices: OscillatorNode[] = [],
  gain: GainNode | null = null,
  busy = false;
async function listen() {
  if (busy) return;
  busy = true;
  error.value = '';
  try {
    if (!navigator.mediaDevices?.getUserMedia)
      throw new Error(t('El micrófono solo funciona en direcciones https.'));
    const e = engine();
    await e.unlock();
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false },
    });
    src = e.ctx.createMediaStreamSource(stream);
    an = e.ctx.createAnalyser();
    an.fftSize = 4096;
    src.connect(an);
    on.value = true;
    trace = [];
    loop();
  } catch (x) {
    error.value =
      x instanceof DOMException && x.name === 'NotAllowedError'
        ? window.top !== window
          ? t('Esta página de prueba no puede usar el micrófono. En la app instalada sí funciona.')
          : t('Sin permiso para usar el micrófono. Puedes dárselo en los ajustes del navegador.')
        : x instanceof DOMException
          ? t('No se encuentra ningún micrófono.')
          : (x as Error).message;
  } finally {
    busy = false;
  }
}
function stop() {
  cancelAnimationFrame(raf);
  src?.disconnect();
  stream?.getTracks().forEach((t) => t.stop());
  stream = null;
  on.value = false;
  note.value = null;
  steady.value = null;
}
const buf = new Float32Array(4096);
function loop() {
  raf = requestAnimationFrame(loop);
  an.getFloatTimeDomainData(buf);
  const p = pitch(buf, an.context.sampleRate);
  if (p) {
    const n = toNote(p.hz, settings.a4);
    shown.value =
      note.value && note.value.midi === n.midi ? shown.value + (n.cents - shown.value) * 0.25 : n.cents;
    note.value = n;
    miss = 0;
    trace.push(n.cents);
  } else {
    trace.push(null);
    if (++miss > 25) note.value = null;
  }
  if (trace.length > 300) trace.shift();
  const l = trace.slice(-90).filter((x): x is number => x !== null);
  if (l.length > 70) {
    const m = l.reduce((a, b) => a + b) / l.length;
    steady.value = Math.sqrt(l.reduce((a, b) => a + (b - m) ** 2, 0) / l.length);
  } else steady.value = null;
  draw();
}
function draw() {
  const c = cv.value;
  if (!c) return;
  const w = c.clientWidth,
    h = c.clientHeight,
    r = Math.min(2, devicePixelRatio);
  if (c.width !== Math.round(w * r)) {
    c.width = Math.round(w * r);
    c.height = Math.round(h * r);
  }
  const g = c.getContext('2d')!;
  g.setTransform(r, 0, 0, r, 0, 0);
  g.clearRect(0, 0, w, h);
  g.fillStyle = '#5fd0b833';
  g.fillRect(0, h / 2 - h * 0.05, w, h * 0.1);
  g.lineWidth = 3;
  g.lineCap = g.lineJoin = 'round';
  g.strokeStyle = '#ffb454';
  g.beginPath();
  let pen = false;
  trace.forEach((x, i) => {
    if (x === null) {
      pen = false;
      return;
    }
    const X = (w * i) / 300,
      Y = h / 2 - (x / 50) * h * 0.46;
    if (pen) g.lineTo(X, Y);
    else g.moveTo(X, Y);
    pen = true;
  });
  g.stroke();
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
  gain.connect(c.destination);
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
  stop();
  quiet();
  document.removeEventListener('visibilitychange', hide);
});
const ok = () => !!note.value && Math.abs(shown.value) < 6;
</script>
<template>
  <div class="screen">
    <div class="mid">
      <h1>{{ t('Afinador') }}</h1>
      <div class="panel main" :class="{ ok: ok() }">
        <template v-if="on"
          ><div class="n">
            <b>{{ note ? tone(note.name) : '–' }}</b><sub v-if="note">{{ note.octave }}</sub>
          </div>
          <div class="sc">
            <i v-for="k in 21" :key="k" :class="{ c: k === 11 }" /><span
              v-show="note"
              :style="{ transform: `translateX(${Math.max(-50, Math.min(50, shown))}cqw)` }"
            />
          </div>
          <p class="num big">
            {{
              !note
                ? t('Toca una nota larga')
                : ok()
                  ? t('Afinada')
                  : t(shown > 0 ? '{0} cents alta' : '{0} cents baja', Math.abs(Math.round(shown)))
            }}
          </p>
          <canvas ref="cv" aria-hidden="true" />
          <p class="dim">
            {{
              steady === null
                ? t('La línea dibuja cómo se mueve tu nota')
                : steady < 5
                  ? t('Muy estable')
                  : steady < 12
                    ? t('Con vibrato o algo de movimiento')
                    : t('Se mueve bastante: apoya más el aire')
            }}
          </p>
          <button class="btn soft" @click="stop">{{ t('Parar') }}</button></template
        >
        <template v-else
          ><Icon name="mic" :size="54" />
          <p>{{ t('Toca una nota y mira si está alta o baja, y si se mantiene quieta.') }}</p>
          <p v-if="error" role="alert" class="er">{{ error }}</p>
          <button class="btn main big" @click="listen">{{ t('Empezar') }}</button></template
        >
      </div>
      <div class="panel">
        <div class="row">
          <h2 class="grow">{{ t('Nota de referencia') }}</h2>
          <button v-if="drone !== null" class="btn soft" @click="quiet">{{ t('Silencio') }}</button>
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
        <div class="row a4">
          <span class="grow">{{ t('La central') }}</span><button
            class="btn round soft"
            :aria-label="t('Bajar')"
            @click="settings.a4 = Math.max(430, settings.a4 - 1)"
          >
            <Icon name="minus" /></button
          ><b class="num">{{ t('{0} Hz', settings.a4) }}</b
          ><button
            class="btn round soft"
            :aria-label="t('Subir')"
            @click="settings.a4 = Math.min(450, settings.a4 + 1)"
          >
            <Icon name="plus" />
          </button>
        </div>
        <p v-if="profile?.transpose" class="dim small">
          {{
            t(
              'Los nombres son de sonido real, no las notas escritas para {0}.',
              t(profile.instrument).toLowerCase(),
            )
          }}
        </p>
        <p v-if="settings.a4 !== 440" class="dim small">
          {{ t('Las bandas de la biblioteca están afinadas a 440 Hz.') }}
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
  transition: background-color 0.3s;
}
.main.ok {
  background: #1f5f55;
}
.n {
  font: 800 clamp(80px, 22vmin, 150px)/1 var(--display);
}
.n sub {
  font-size: 0.28em;
  opacity: 0.6;
}
.sc {
  container-type: inline-size;
  position: relative;
  width: 100%;
  height: 46px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  overflow: hidden;
}
.sc i {
  width: 2px;
  height: 16px;
  background: #ffffff40;
}
.sc .c {
  height: 40px;
  width: 4px;
  background: var(--ink);
}
.sc span {
  position: absolute;
  left: calc(50% - 8px);
  top: 7px;
  width: 16px;
  height: 32px;
  border-radius: 8px;
  background: var(--amber);
}
.big {
  font: 700 22px var(--display);
}
canvas {
  width: 100%;
  height: 110px;
  background: #0002;
  border-radius: 14px;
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
.a4 b {
  min-width: 78px;
  text-align: center;
}
</style>
