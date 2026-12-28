<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref } from 'vue';
import { Ear } from '../../audio/ear';
import { Breath } from '../../core/doing';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Count from './Count.vue';
import Todo from './Todo.vue';
import type { Hearing } from '../hearing';
/** A boat that sails while the sound holds. Without a microphone, a finger is held on the screen while one blows. */
const p = defineProps<{ of: NonNullable<Page['blow']>; ear: Hearing }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const b = reactive(new Breath(p.of.seconds * 1000, p.of.times ?? 3)),
  held = ref(false),
  /** it has just got there, and rests before the next one */ rest = ref(false);
let frame = 0,
  last = 0,
  /** ms in another octave */ away = 0,
  wait = 0;
function blown(on: boolean, dt: number) {
  if (rest.value || !b.hear(on, dt)) return;
  rest.value = true;
  held.value = false;
  emit('say', b.done ? t('What a long breath!') : t('It got there! Breathe, and once more.'), true);
  if (b.done) return emit('done');
  wait = window.setTimeout(() => (rest.value = false), 1600);
}
function tick(now: number) {
  if (!p.ear.on.value || p.of.air) blown(held.value, Math.min(60, now - last));
  last = now;
  frame = requestAnimationFrame(tick);
}
onMounted(() => {
  frame = requestAnimationFrame(tick);
  if (p.of.air) return;
  p.ear.follow((m, _, dt) => {
    // Any octave: what is trained is the air, unless it is the jump itself
    const { note: n, exact } = p.of,
      same = m !== null && (n === undefined || m % 12 === n % 12),
      well = same && (!exact || m === n);
    blown(well, dt);
    away = same && !well ? away + dt : 0;
    if (away > 700 && n !== undefined && !rest.value) {
      away = -4000; // once is enough for a while
      emit(
        'say',
        m! < n ? t('That is the same note, but the low one.') : t('That is the same note, but the high one.'),
      );
    }
  });
});
onBeforeUnmount(() => {
  cancelAnimationFrame(frame);
  clearTimeout(wait);
  p.ear.follow(null);
});
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        of.air
          ? t(
              'Without the instrument: hold a finger on the button while you blow, and lift it when your air is over. The boat has to get to the island.',
            )
          : t(
              'Play the note and hold it: the boat goes on for as long as it sounds, and has to get to the island. Without the microphone, hold a finger on the button while you play.',
            )
      "
    />
    <Count :at="b.times" :of="b.of" />
    <div class="sea" :class="{ blows: b.had > 0 }" aria-hidden="true">
      <svg viewBox="0 0 400 170">
        <rect width="400" height="170" fill="#bfe9ff" />
        <circle cx="52" cy="38" r="20" fill="#ffd25e" />
        <path d="M330 128q10-34 34-36t44 38z" fill="#f0d08a" />
        <path
          d="M366 96V56M366 58q-20-8-26 8M366 58q18-10 28 6M366 58q-4-16-20-14"
          fill="none"
          stroke="#2c8a57"
          stroke-width="6"
          stroke-linecap="round"
        />
        <g :style="{ transform: `translateX(${(rest ? 1 : b.far) * 262}px)` }" class="boat">
          <g class="bob">
            <path
              d="M44 108V46L78 98H48z"
              fill="#fff"
              stroke="#17324d"
              stroke-width="2.5"
              stroke-linejoin="round"
            />
            <path
              d="M40 104V60L18 98h22z"
              fill="#ff7a59"
              stroke="#17324d"
              stroke-width="2.5"
              stroke-linejoin="round"
            />
            <path
              d="M8 110h78l-13 24H22z"
              fill="#c9573a"
              stroke="#17324d"
              stroke-width="2.5"
              stroke-linejoin="round"
            />
          </g>
        </g>
        <path
          class="wv"
          d="M-40 132q10-9 20 0t20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0 20 0V190H-40z"
          fill="#3e9fd8"
        />
      </svg>
    </div>
    <p v-if="ear.error.value" role="alert" class="er">{{ ear.error.value }}</p>
    <p v-if="ear.on.value && !of.air" class="ls1" role="status">
      <Icon name="mic" />{{ t('Blow: I am listening') }}
    </p>
    <template v-else>
      <button
        class="pad"
        :class="{ held }"
        :disabled="b.done"
        @pointerdown="held = true"
        @pointerup="held = false"
        @pointercancel="held = false"
        @pointerleave="held = false"
        @keydown.space.prevent="held = true"
        @keyup.space="held = false"
        @contextmenu.prevent
      >
        {{ t('Hold your finger here while you blow') }}
      </button>
      <button v-if="Ear.possible && !b.done && !of.air" class="btn soft mid1" @click="ear.start()">
        <Icon name="mic" />{{ t('Listen to me') }}
      </button>
    </template>
  </div>
</template>
<style scoped>
.sea {
  overflow: hidden;
}
svg {
  display: block;
}
.sea > svg {
  width: min(100%, 620px);
  height: auto;
  margin-inline: auto;
  border-radius: 24px;
}
.boat {
  transition: transform 0.12s linear;
}
.bob {
  animation: bob 2.6s ease-in-out infinite;
}
.wv {
  animation: wv 3s linear infinite;
}
@keyframes bob {
  50% {
    transform: translateY(5px);
  }
}
@keyframes wv {
  to {
    transform: translateX(-40px);
  }
}
@media (prefers-reduced-motion: reduce) {
  .bob,
  .wv {
    animation: none;
  }
}
.pad {
  min-height: 96px;
  padding: 12px 18px;
  border-radius: 28px;
  background: var(--card2);
  box-shadow: inset 0 0 0 3px var(--line);
  touch-action: none;
  user-select: none;
  font: 700 20px/1.25 var(--display);
}
.held {
  background: var(--teal);
  color: #082019;
}
</style>
