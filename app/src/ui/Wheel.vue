<script setup lang="ts">
import { computed } from 'vue';
import { t, tone } from '../core/i18n';
import { fifths, keyName, keysOf, MODES, noteName, type Mode } from '../core/drills';
/** The circle of fifths, to choose a key: neighbours differ in one sharp or one flat. The minor keys go inside, each next to its major. The more it has been played, the warmer. */
const p = defineProps<{ mode: Mode; value: string; time: Record<string, number> }>();
const emit = defineEmits<{ pick: [key: string, mode: Mode] }>();
const OTHER: Partial<Record<Mode, Mode>> = {
  major: 'minor',
  minor: 'major',
  harmonic: 'major',
  melodic: 'major',
  pentatonic: 'minorpent',
  minorpent: 'pentatonic',
  blues: 'pentatonic',
  dom7: 'dim7',
  dim7: 'dom7',
};
const R = [172, 112, 62],
  minor = (m: Mode) => !!(MODES[m] as { minor?: boolean }).minor,
  at = (r: number, a: number) =>
    `${(r * Math.sin((a * Math.PI) / 6)).toFixed(1)} ${(-r * Math.cos((a * Math.PI) / 6)).toFixed(1)}`;
const slice = (out: number, inn: number, k: number) =>
  `M${at(out, k - 0.5)}A${out} ${out} 0 0 1 ${at(out, k + 0.5)}L${at(inn, k + 0.5)}A${inn} ${inn} 0 0 0 ${at(inn, k - 0.5)}Z`;
const rings = computed(() => {
  const other = OTHER[p.mode],
    modes = other ? (minor(p.mode) ? [other, p.mode] : [p.mode, other]) : [p.mode];
  return modes.flatMap((mode, ring) => {
    const places = new Map<number, string[]>();
    for (const k of keysOf(mode)) {
      const n = ((fifths(k, minor(mode)) % 12) + 12) % 12;
      places.set(n, [...(places.get(n) ?? []), k]);
    }
    return [...places].map(([n, keys]) => {
      const mine = mode === p.mode && keys.includes(p.value),
        key = mine ? p.value : keys.sort((a, b) => signs(a, mode) - signs(b, mode))[0],
        spent = keys.reduce((s, k) => s + (p.time[keyName({ key: k, mode })] ?? 0), 0),
        mid = (R[ring] + (other ? R[ring + 1] : 72)) / 2;
      return {
        id: mode + n,
        mode,
        key,
        mine,
        inner: !!ring,
        d: slice(R[ring] - 1.5, (other ? R[ring + 1] : 72) + 1.5, n),
        pos: at(mid, n).split(' '),
        warm: Math.min(1, Math.log2(1 + spent / 60) / 6),
        name: t(keyName({ key, mode })) || tone(noteName(key)),
      };
    });
  });
});
const signs = (k: string, mode = p.mode) => Math.abs(fifths(k, minor(mode)));
/** The same key with another name, for those that have two */
const twin = computed(() => {
  const n = fifths(p.value, minor(p.mode));
  return keysOf(p.mode).find((k) => k !== p.value && (fifths(k, minor(p.mode)) - n) % 12 === 0) ?? null;
});
const armour = computed(() => {
  if (!keyName({ key: p.value, mode: p.mode })) return '';
  const n = fifths(p.value, minor(p.mode));
  return n ? `${Math.abs(n)} ${n > 0 ? '♯' : '♭'}` : t('no signs');
});
</script>
<template>
  <div class="wh">
    <svg viewBox="-174 -174 348 348" role="group" :aria-label="t('Key')">
      <g
        v-for="s in rings"
        :key="s.id"
        role="button"
        tabindex="0"
        :aria-label="s.name"
        :aria-pressed="s.mine"
        :class="{ inner: s.inner }"
        @click="emit('pick', s.key, s.mode)"
        @keydown.enter.prevent="emit('pick', s.key, s.mode)"
        @keydown.space.prevent="emit('pick', s.key, s.mode)"
      >
        <path class="b" :d="s.d" />
        <path class="w" :d="s.d" :style="{ opacity: s.warm * 0.75 }" />
        <text :x="s.pos[0]" :y="s.pos[1]">
          {{ tone(noteName(s.key)) }}
        </text>
      </g>
    </svg>
    <div class="mid">
      <b>{{ tone(noteName(value)) }}</b><span v-if="armour" class="num">{{ armour }}</span
      ><button
        v-if="twin"
        :aria-label="t('Write it as {0}', tone(noteName(twin)))"
        @click="emit('pick', twin, mode)"
      >
        = {{ tone(noteName(twin)) }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.wh {
  position: relative;
  width: min(100%, 380px);
  margin-inline: auto;
}
svg {
  display: block;
  width: 100%;
}
g {
  cursor: pointer;
  outline: none;
}
.b {
  fill: var(--card2);
  transition: fill 0.2s;
}
.inner .b {
  fill: var(--card);
}
.w {
  fill: var(--amber);
}
text {
  fill: var(--ink);
  font: 700 21px var(--display);
  text-anchor: middle;
  dominant-baseline: central;
  pointer-events: none;
}
.inner text {
  font-size: 16px;
}
[aria-pressed='true'] .b {
  fill: var(--ink);
}
[aria-pressed='true'] .w {
  display: none;
}
[aria-pressed='true'] text {
  fill: var(--bg);
}
g:focus-visible .b {
  stroke: var(--amber);
  stroke-width: 4;
}
.mid {
  position: absolute;
  inset: 0;
  margin: auto;
  width: 32%;
  aspect-ratio: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}
.mid b {
  font: 800 30px/1 var(--display);
}
.mid span {
  color: var(--dim);
  font-size: 15px;
  line-height: 1.3;
}
.mid button {
  pointer-events: auto;
  min-height: 42px;
  min-width: 64px;
  margin-bottom: -12px;
  color: var(--amber);
  font-weight: 700;
}
</style>
