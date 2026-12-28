<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import Sheet from './Sheet.vue';
import Icon from './Icon.vue';
import Slider from './Slider.vue';
import { engine } from '../audio/engine';
import { settings, speaker } from '../core/state';
/** The ball crosses the line exactly when the tick should be heard. With a Bluetooth speaker the sound arrives later: this measures how much. */
defineEmits<{ close: [] }>();
const e = engine(),
  lane = ref<HTMLElement>(),
  ball = ref<HTMLElement>(),
  ready = ref(false),
  adding = ref(false),
  name = ref('');
const EV = 1.2,
  /** ms: there are Bluetooth speakers that take most of a second */ SLOWEST = 1000;
let c0 = 0,
  next = 0,
  raf = 0,
  off = 0,
  gone = false;
const reported = ref(0),
  ms = computed(() => Math.round((speaker.value.delay ?? reported.value) * 1000));
const set = (v: number | null) => {
  speaker.value.byEar = v !== null;
  settings.micTakes = null; // it is seen again, now that the other one is known
  speaker.value.delay = v === null ? null : Math.max(0, Math.min(SLOWEST, v)) / 1000;
};
/** A knock on wood: with body, since a small speaker does not give the low part and a big one the high one */
function tick(at: number) {
  const c = e.ctx;
  for (const [f, v, long] of [
    [420, 0.45, 0.2],
    [1130, 0.35, 0.14],
    [2350, 0.15, 0.06],
  ]) {
    const o = c.createOscillator(),
      g = c.createGain();
    o.frequency.value = f;
    g.gain.setValueAtTime(0, at);
    g.gain.linearRampToValueAtTime(v, at + 0.002);
    g.gain.exponentialRampToValueAtTime(0.001, at + long);
    o.connect(g).connect(c.destination);
    o.start(at);
    o.stop(at + long + 0.02);
  }
}
/** A breath of air all the time. A Bluetooth speaker falls asleep between two knocks, and takes longer to wake up than the knock lasts: nothing was heard */
let air: AudioBufferSourceNode | null = null;
function breathe() {
  const c = e.ctx,
    b = c.createBuffer(1, 3 * c.sampleRate, c.sampleRate),
    x = b.getChannelData(0),
    g = c.createGain();
  let v = 0;
  for (let i = 0; i < x.length; i++) x[i] = v += (Math.random() * 2 - 1 - v) * 0.12;
  air = c.createBufferSource();
  air.buffer = b;
  air.loop = true;
  g.gain.value = 0.05;
  air.connect(g).connect(c.destination);
  air.start();
}
function draw() {
  raf = requestAnimationFrame(draw);
  const c = e.ctx;
  reported.value = e.reported;
  while (next < c.currentTime + 0.3) {
    tick(next);
    next += EV;
  }
  const p = performance.now() / 1000,
    o = c.currentTime - p;
  off = Math.abs(o - off) > 0.12 ? o : off + (o - off) * 0.04;
  const ph = (p + off - (speaker.value.delay ?? e.reported) - c0) / EV,
    k = ph - Math.round(ph),
    W = lane.value!.clientWidth;
  ball.value!.style.transform = `translateX(${W * (0.5 + (Math.round(ph) % 2 ? -1 : 1) * k * 0.9)}px) scale(${1 + 0.35 * Math.max(0, 1 - Math.abs(k) * 12)})`;
}
onMounted(async () => {
  await e.unlock();
  if (gone) return;
  c0 = next = e.ctx.currentTime + 0.5;
  off = -1e9;
  ready.value = true;
  breathe();
  draw();
});
onBeforeUnmount(() => {
  gone = true;
  cancelAnimationFrame(raf);
  air?.stop();
});
function add() {
  const n = name.value.trim();
  if (!n) return;
  const id = 's' + Date.now();
  settings.speakers.push({ id, name: n, delay: 0.2 });
  settings.speaker = id;
  name.value = '';
  adding.value = false;
}
function drop(id: string) {
  settings.speakers = settings.speakers.filter((s) => s.id !== id);
  if (settings.speaker === id) settings.speaker = 'device';
}
</script>
<template>
  <Sheet :title="t('Speaker')" @close="$emit('close')">
    <div class="row wrap">
      <button
        v-for="s in settings.speakers"
        :key="s.id"
        class="chip"
        :aria-pressed="s.id === settings.speaker"
        @click="settings.speaker = s.id"
      >
        {{ t(s.name) }}</button><button class="chip" @click="adding = !adding">
        <Icon name="plus" :size="18" style="vertical-align: -4px" /> {{ t('Another') }}
      </button>
    </div>
    <form v-if="adding" class="row add" @submit.prevent="add">
      <input
        v-model="name"
        type="text"
        maxlength="24"
        :placeholder="t('Living room speaker')"
        :aria-label="t('Name of the speaker')"
      /><button class="btn main">{{ t('Add') }}</button>
    </form>
    <p class="dim">
      {{
        t(
          'The ball should cross the line just as you hear the tick. If the tick comes late, raise the delay.',
        )
      }}
    </p>
    <div ref="lane" class="lane">
      <b />
      <div ref="ball" class="ball" />
    </div>
    <div class="row">
      <button class="btn round soft" :aria-label="t('Lower by 10 milliseconds')" @click="set(ms - 10)">
        <Icon name="minus" /></button
      ><Slider
        class="grow"
        :label="t('Delay')"
        :min="0"
        :max="SLOWEST"
        :step="5"
        :model-value="ms"
        @update:model-value="set"
      /><button class="btn round soft" :aria-label="t('Raise by 10 milliseconds')" @click="set(ms + 10)">
        <Icon name="plus" />
      </button>
    </div>
    <div class="row foot">
      <output class="num grow"
        >{{ t('{0} ms', ms)
        }}<small v-if="speaker.delay === null" class="dim">
          {{ t('· worked out by the browser') }}</small
        ></output
      >
      <button v-if="speaker.id !== 'device'" class="btn soft" @click="drop(speaker.id)">
        {{ t('Remove') }}</button><button
        v-else-if="speaker.delay !== null"
        class="btn soft"
        @click="set(null)"
      >
        {{ t('Automatic') }}
      </button>
    </div>
  </Sheet>
</template>
<style scoped>
.wrap {
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.add {
  margin-bottom: 14px;
}
.lane {
  position: relative;
  height: 96px;
  background: var(--bg);
  border-radius: 18px;
  overflow: hidden;
  margin: 16px 0 8px;
}
.lane b {
  position: absolute;
  left: 50%;
  inset-block: 0;
  width: 4px;
  margin-left: -2px;
  background: var(--ink);
}
.ball {
  position: absolute;
  left: 0;
  top: 50%;
  width: 36px;
  height: 36px;
  margin: -18px;
  border-radius: 50%;
  background: var(--coral);
  will-change: transform;
}
output {
  font: 700 22px var(--display);
}
output small {
  font: 400 15px var(--body);
}
.foot {
  min-height: 50px;
}
</style>
