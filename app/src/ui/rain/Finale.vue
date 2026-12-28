<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { times, type Run } from '../../core/hero';
import { t } from '../../core/i18n';
import { settings } from '../../core/state';
import type { Engine } from '../../audio/engine';
/**
 * The end of a work: where the points come from, one line after another, the stars, and the hall. All of it hangs from the moments of the music
 * (tools/bt/ending.py), so that each star comes with its chord. A tap goes straight to the stars.
 */
const p = defineProps<{
  e: Engine;
  run: Run;
  stars: number;
  /** what the hall says */ praise: string;
  record: boolean;
  /** nothing moves if the system asks for it */ calm: boolean;
}>();
const emit = defineEmits<{ star: [k: number] }>();
/** Seconds: as in tools/bt/ending.py */
const TIMES = { count: 2.4, star: 2.6, step: 0.55, last: [2.8, 3.4, 3.8, 4.42] },
  verdict = TIMES.last[p.stars];
const rows = computed(() => {
  const r = p.run,
    w = r.won,
    said = r.said;
  return [
    {
      name: t('{0}% of the notes', Math.round(r.share * 100)),
      says: t('{0} spot on, {1} good', said.perfect, said.good + said.early + said.late),
      points: Math.round(w.notes),
    },
    {
      name: t('In a row'),
      says: t('Up to {0}: ×{1}', r.longest, times(r.longest)),
      // What is lost in rounding goes here, so that it adds up
      points: Math.round(r.score) - Math.round(w.notes) - Math.round(w.held) - Math.round(w.phrases),
    },
    { name: t('Long notes'), says: t('{0} held to the end', r.ends), points: Math.round(w.held) },
    {
      name: t('Whole phrases'),
      says: t('{0} of {1}', r.phrases.filter((x) => x.won).length, r.phrases.filter((x) => x.all > 2).length),
      points: Math.round(w.phrases),
    },
  ];
});
const now = ref(p.calm ? 99 : 0),
  /** how much of a line is counted */ part = (i: number) =>
    Math.max(0, Math.min(1, (now.value - 0.2 - i * 0.55) / 0.5)),
  total = computed(() => Math.round(rows.value.reduce((s, r, i) => s + r.points * part(i), 0))),
  lit = computed(() =>
    Math.min(p.stars, Math.max(0, Math.floor((now.value - TIMES.star) / TIMES.step + 1 + 1e-6))),
  ),
  over = computed(() => now.value >= verdict),
  open = computed(() => now.value >= verdict + 0.7);

/* ── What falls from above ── */
const leaves = ref<HTMLCanvasElement>();
interface Leaf {
  x: number;
  y: number;
  vx: number;
  vy: number;
  turn: number;
  spin: number;
  size: number;
  petal: boolean;
  tone: string;
}
let fall: Leaf[] = [],
  raf = 0,
  from = 0,
  prev = 0,
  told = 0,
  thrown = false,
  alive = true,
  source: AudioBufferSourceNode | null = null,
  gain: GainNode | null = null,
  sound: AudioBuffer | null = null;
const GOLD = ['#ffd777', '#f2b544', '#fff0c4', '#d9902c'],
  ROSE = ['#e2445c', '#b8223c', '#ff8a96', '#fff2ea'];
function shower(w: number, h: number) {
  const many = [0, 26, 90, 260][p.stars];
  fall = Array.from({ length: many }, (_, i) => {
    const cannon = i % 3 === 0,
      left = i % 2 === 0,
      petal = p.stars === 3 ? Math.random() < 0.45 : Math.random() < 0.15,
      l = petal ? ROSE : GOLD;
    return {
      x: cannon ? (left ? -10 : w + 10) : Math.random() * w,
      y: cannon ? h * 0.62 : -20 - Math.random() * h * 0.9,
      vx: cannon ? (left ? 1 : -1) * w * (0.25 + Math.random() * 0.8) : (Math.random() - 0.5) * 50,
      vy: cannon ? -h * (0.7 + Math.random() * 0.75) : 40,
      turn: Math.random() * 7,
      spin: (Math.random() - 0.5) * 9,
      size: (petal ? 8 : 6) + Math.random() * 7,
      petal,
      tone: l[Math.floor(Math.random() * l.length)],
    };
  });
}
function rain(dt: number) {
  const el = leaves.value;
  if (!el) return;
  const k = Math.min(2, devicePixelRatio || 1),
    w = el.clientWidth,
    h = el.clientHeight;
  if (el.width !== Math.round(w * k) || el.height !== Math.round(h * k)) {
    el.width = Math.round(w * k);
    el.height = Math.round(h * k);
  }
  if (!thrown) {
    thrown = true;
    shower(w, h);
  }
  const c = el.getContext('2d')!;
  c.setTransform(k, 0, 0, k, 0, 0);
  c.clearRect(0, 0, w, h);
  for (const x of fall) {
    x.vx *= Math.exp(-dt * 1.5);
    x.vy += (x.petal ? 210 : 280) * dt;
    x.vy *= Math.exp(-dt * (x.petal ? 2.2 : 1.9));
    x.turn += x.spin * dt;
    x.x += (x.vx + Math.sin(x.turn * 0.8) * 34) * dt;
    x.y += x.vy * dt;
    c.save();
    c.translate(x.x, x.y);
    c.rotate(x.turn * 0.6);
    // It turns over as it falls
    const face = Math.cos(x.turn * 1.7);
    c.scale(1, 0.15 + 0.85 * Math.abs(face));
    c.globalAlpha = face > 0 ? 1 : 0.72;
    c.fillStyle = x.tone;
    c.beginPath();
    if (x.petal) {
      c.moveTo(-x.size, 0);
      c.quadraticCurveTo(-x.size * 0.2, -x.size, x.size * 0.9, -x.size * 0.3);
      c.quadraticCurveTo(x.size * 1.1, x.size * 0.5, -x.size, 0);
    } else c.rect(-x.size * 0.6, -x.size * 0.4, x.size * 1.2, x.size * 0.8);
    c.fill();
    c.restore();
  }
  fall = fall.filter((x) => x.y < h + 30);
}
function tick() {
  if (!alive) return;
  const ms = performance.now(),
    dt = Math.min(0.05, prev ? (ms - prev) / 1000 : 0);
  prev = ms;
  now.value = (ms - from) / 1000;
  while (told < lit.value) {
    emit('star', ++told);
    if (settings.buzz) navigator.vibrate?.(30);
  }
  if (over.value) rain(dt);
  if (!open.value || fall.length) raf = requestAnimationFrame(tick);
}

/* ── What is heard ── */
const FILES = import.meta.glob<string>('../../assets/rain/end-*.mp3', { query: '?url', import: 'default' });
/** `at`: second of the music */
function play(at: number) {
  if (!sound || !alive) return;
  const c = p.e.ctx,
    g = c.createGain(),
    s = c.createBufferSource();
  quiet(0.05);
  s.buffer = sound;
  g.gain.value = 0.85;
  s.connect(g).connect(p.e.output);
  s.start(0, at);
  source = s;
  gain = g;
}
function quiet(seconds: number) {
  const c = p.e.ctx;
  gain?.gain.setTargetAtTime(0, c.currentTime, seconds / 3);
  source?.stop(c.currentTime + seconds);
  source = gain = null;
}
function skip() {
  if (now.value >= TIMES.count) return;
  from = performance.now() - TIMES.count * 1000;
  play(TIMES.count + Math.max(0, p.e.lag));
}
defineExpose({ skip });
onMounted(async () => {
  if (settings.applause)
    try {
      const url = await FILES[`../../assets/rain/end-${p.stars}.mp3`]();
      sound = await p.e.ctx.decodeAudioData(await (await fetch(url)).arrayBuffer());
    } catch {
      // It is only the applause
    }
  if (!alive) return;
  if (p.calm) return play(TIMES.count);
  play(0);
  // What is seen waits for what is heard
  from = performance.now() + (sound ? Math.min(0.4, Math.max(0, p.e.lag)) * 1000 : 0);
  tick();
});
onBeforeUnmount(() => {
  alive = false;
  cancelAnimationFrame(raf);
  quiet(0.5);
});
</script>
<template>
  <div class="fin" :class="[`w${stars}`, { over, calm }]" @pointerdown="skip">
    <canvas v-if="!calm" ref="leaves" aria-hidden="true" />
    <div class="up">
      <p class="st" role="img" :aria-label="t('{0} of 3 stars', stars)">
        <span v-for="k in 3" :key="k" :class="{ on: k <= lit }"
          ><i /><svg viewBox="0 0 24 24" aria-hidden="true">
            <path
              d="M12 2.600l2.700 6 6.500.700-4.900 4.400 1.400 6.400L12 16.800l-5.700 3.300 1.400-6.400L2.800 9.300l6.500-.700z"
              stroke-linejoin="round"
              stroke-width="1.200"
            /></svg
        ></span>
      </p>
      <h2>{{ over ? praise : '' }}</h2>
    </div>
    <div class="pa">
      <p class="pt num">
        {{ total }}<b v-if="record && over">{{ t('A new record!') }}</b
        ><b v-else-if="!run.gone && over">{{ t('Not one got away!') }}</b>
      </p>
      <ul>
        <li v-for="(r, i) in rows" :key="i" :class="{ in: part(i) > 0, no: !r.points }">
          <span
            ><b>{{ r.name }}</b
            ><small>{{ r.says }}</small></span
          ><b class="num">+{{ Math.round(r.points * part(i)) }}</b>
        </li>
      </ul>
      <div class="bt" :class="{ open }" :inert="!open"><slot /></div>
    </div>
  </div>
</template>
<style scoped>
.fin {
  position: absolute;
  inset: 0;
  display: grid;
  grid-template: minmax(0, 1fr) auto / minmax(0, 1fr);
  justify-items: center;
  overflow: hidden auto;
  padding: calc(14px + var(--st)) calc(14px + var(--sr)) calc(14px + var(--sb)) calc(14px + var(--sl));
  color: #fff8e6;
  background: linear-gradient(#040a1099, #040a1000 24%, #040a1000 42%, #040a10e6 76%);
}
canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.up {
  text-align: center;
  align-self: start;
}
.st {
  display: flex;
  justify-content: center;
  gap: clamp(4px, 1.5vw, 14px);
  margin: 0;
}
.st span {
  position: relative;
  width: clamp(64px, min(19vw, 14vh), 124px);
}
.st span:nth-child(2) {
  transform: translateY(10%) scale(1.14);
}
.st svg {
  position: relative;
  display: block;
  width: 100%;
  overflow: visible;
  filter: drop-shadow(0 4px 10px #0009);
}
.st path {
  fill: #0a1218b3;
  stroke: #ffffff59;
}
.st .on path {
  fill: #ffc02e;
  stroke: #fff3cf;
}
.st .on svg {
  animation: slam 0.42s cubic-bezier(0.3, 1.5, 0.5, 1) both;
}
/* The ring that opens around it */
.st i {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 5px solid #ffd777;
  opacity: 0;
}
.st .on i {
  animation: ring 0.7s 0.1s ease-out both;
}
h2 {
  min-height: 1.2em;
  margin: 14px 0 0;
  font: 800 clamp(34px, min(10vw, 8vh), 74px)/1.05 var(--display);
  color: #ffdf94;
  text-shadow:
    0 3px 0 #7a4210,
    0 8px 26px #000c;
}
.over h2 {
  animation: praise 0.6s cubic-bezier(0.2, 1.7, 0.4, 1) both;
}
.w0 h2 {
  font-size: clamp(28px, min(8vw, 7vh), 54px);
  color: #d6e4ec;
  text-shadow: 0 4px 18px #000c;
}
.pa {
  position: relative;
  display: grid;
  gap: 12px;
  width: min(440px, 100%);
}
.pt {
  position: relative;
  justify-self: center;
  margin: 0;
  text-align: center;
  font: 800 clamp(56px, min(18vw, 11vh), 96px)/1 var(--display);
  color: #fff;
  text-shadow: 0 4px 22px #000d;
}
.pt b {
  display: block;
  width: max-content;
  margin: 8px auto 0;
  padding: 5px 16px;
  border-radius: 99px;
  background: linear-gradient(#ffe6a8, #eaa63a);
  color: #2b1503;
  font: 800 18px/1.3 var(--display);
  text-shadow: none;
  animation: stamp 0.5s 0.25s cubic-bezier(0.3, 1.6, 0.5, 1) both;
}
ul {
  display: grid;
  gap: 5px;
  margin: 0;
  padding: 0;
  list-style: none;
}
li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 7px 16px;
  border-radius: 14px;
  background: #0a1621c7;
  opacity: 0;
  transform: translateX(-24px);
  transition:
    opacity 0.2s,
    transform 0.35s cubic-bezier(0.2, 1.3, 0.4, 1);
}
li.in {
  opacity: 1;
  transform: none;
}
li span b,
li small {
  display: block;
  line-height: 1.2;
}
li small {
  color: #b9c8d2;
  font-size: 14px;
}
li > b {
  font: 800 23px/1 var(--display);
  color: #ffd777;
}
li.no > b {
  color: #8fa0ab;
}
.bt {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  opacity: 0;
  transform: translateY(14px);
}
.bt.open {
  opacity: 1;
  transform: none;
  transition:
    opacity 0.3s,
    transform 0.3s;
}
.bt :slotted(*) {
  grid-column: 1 / -1;
}
.bt :slotted(.half) {
  grid-column: auto;
}
/* Lying down: the stars at one side, and the points at the other */
@media (max-height: 520px) and (orientation: landscape) {
  .fin {
    grid-template: minmax(0, 1fr) / 1fr 1fr;
    align-items: center;
    gap: 16px;
    background: linear-gradient(90deg, #040a1026, #040a1040 40%, #040a10e6 72%);
  }
  .up {
    align-self: center;
  }
  .st span {
    width: clamp(56px, 11vw, 96px);
  }
  .pa {
    gap: 7px;
  }
  .pt {
    font-size: 44px;
  }
  .pt b {
    display: inline-block;
    margin: 0 0 0 12px;
    vertical-align: middle;
    font-size: 15px;
  }
  li {
    padding: 4px 14px;
  }
  li span {
    display: flex;
    align-items: baseline;
    gap: 8px;
  }
  li small {
    font-size: 13px;
  }
  li > b {
    font-size: 19px;
  }
}
@keyframes slam {
  from {
    transform: scale(3.4) rotate(-40deg);
    opacity: 0;
  }
  45% {
    opacity: 1;
  }
}
@keyframes ring {
  from {
    transform: scale(0.5);
    opacity: 0.9;
  }
  to {
    transform: scale(1.9);
    opacity: 0;
  }
}
@keyframes praise {
  from {
    transform: scale(0.3);
    opacity: 0;
  }
}
@keyframes stamp {
  from {
    transform: scale(2.4) rotate(-14deg);
    opacity: 0;
  }
}
.calm * {
  animation: none !important;
  transition: none !important;
}
</style>
