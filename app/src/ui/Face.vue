<script lang="ts">
import places from '../assets/teacher/places.json';
const urls = import.meta.glob<string>('../assets/teacher/*.webp', { eager: true, import: 'default' });
export type Mood = 'happy' | 'down' | 'listen' | 'serious' | 'think' | 'surprise' | 'proud' | 'wait';
export type Pose = 'play' | 'flute' | 'clap' | 'mind' | 'count' | 'cross';
const src = (id: string) => urls[`../assets/teacher/${id}.webp`],
  place = (id: string) => {
    const [left, top, width] = (places as unknown as Record<string, [number, number, number]>)[id];
    return { left: `${left}%`, top: `${top}%`, width: `${width}%` };
  };
/** How long each of the two moments of a gesture lasts, in ms. The count goes with the beat, from outside. */
const RHYTHM: Record<Pose, [number, number]> = {
  play: [420, 340],
  flute: [3400, 700],
  clap: [230, 170],
  mind: [900, 520],
  count: [0, 0],
  cross: [2600, 2200],
};
/** These change by more than a patch: while the second is seen, the first is not */
const WHOLE = ['play', 'mind', 'count'];
</script>
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { mouth, talking } from '../core/speech';
/**
 * The teacher, rising out of her disc. The mouth follows what is said (core/speech.ts), now and then she blinks, and she has a mood
 * or makes a gesture. The pieces and their places come from tools/bt/teacher.py. The mouths are always there, unseen: one that had to be
 * fetched would come late.
 */
const q = defineProps<{
  size?: number;
  mood?: Mood;
  /** a clap lasts a moment, and then she is only happy */ pose?: Pose;
  /** large and cut out, with nothing behind: always in a gesture, which are all of the same size */ stage?: boolean;
  /** in the count of a bar: the beat, to move with it */ beat?: number;
}>();
const clapped = ref(false),
  p = {
    get mood(): Mood | undefined {
      return clapped.value ? 'happy' : q.mood;
    },
    get pose() {
      return !clapped.value ? q.pose : q.stage ? 'flute' : undefined;
    },
  };
const shut = ref(false),
  second = ref(false),
  still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const posed = computed(() => p.pose);
const head = computed(() => p.pose && `${p.pose}.head` in places);
/** The mood gives way to the mouth: the drawing of a mood has its own */
const shown = computed(() => (talking.value || p.mood === 'happy' ? undefined : p.mood));
const smiling = computed(() => p.mood === 'happy' || (talking.value && p.mood === 'proud'));
let lid = 0,
  move = 0,
  end = 0;
function blink() {
  shut.value = !shut.value;
  lid = window.setTimeout(blink, shut.value ? 120 : 2400 + Math.random() * 3800);
}
function step() {
  clearTimeout(move);
  const r = p.pose && RHYTHM[p.pose];
  if (!r || !r[0] || still) return;
  move = window.setTimeout(
    () => {
      second.value = !second.value;
      step();
    },
    r[second.value ? 1 : 0],
  );
}
watch(
  () => q.pose,
  (x) => {
    second.value = clapped.value = false;
    clearTimeout(end);
    if (x === 'clap') end = window.setTimeout(() => (clapped.value = true), 4200);
    step();
  },
  { immediate: true },
);
let down = 0;
watch(
  () => q.beat,
  (b) => {
    if (p.pose !== 'count' || !b) return;
    second.value = true;
    clearTimeout(down);
    down = window.setTimeout(() => (second.value = false), 180);
  },
  { immediate: true },
);
onMounted(() => {
  if (!still) lid = window.setTimeout(blink, 1800);
});
onBeforeUnmount(() => [lid, move, down, end].forEach(clearTimeout));
const MOUTHS = ['e', 'a', 'o'],
  MOODS: Mood[] = ['down', 'listen', 'serious', 'think', 'surprise', 'proud', 'wait'];
</script>
<template>
  <span
    class="face"
    :class="{ posing: posed, stage }"
    :style="{ '--w': (size ?? 104) + 'px' }"
    aria-hidden="true"
  >
    <Transition name="fd"
      ><span v-if="posed" :key="posed" class="in ge">
        <img
          :src="src(posed)"
          alt=""
          :style="place(posed)"
          :class="{ off: second && WHOLE.includes(posed) }"
        /><img :src="src(posed + '2')" alt="" :style="place(posed + '2')" :class="{ off: !second }" /><span
          v-if="head"
          class="hd"
          :style="place(posed + '.head')"
          ><img
            v-if="posed !== 'flute'"
            :src="src('lids')"
            alt=""
            :style="place('lids')"
            :class="{ off: !shut }" />
          <img
            v-for="m in MOUTHS"
            :key="m"
            :src="src(m)"
            alt=""
            :style="place(m)"
            :class="{ off: mouth !== m }"
        /></span> </span
      ><span v-else class="in" :class="{ talking }">
        <img :src="src('face')" alt="" />
        <img :src="src('eyes')" alt="" :style="place('eyes')" :class="{ off: !smiling }" />
        <img :src="src('lids')" alt="" :style="place('lids')" :class="{ off: !shut || shown }" />
        <img
          :src="src('happy')"
          alt=""
          :style="place('happy')"
          :class="{ off: !smiling || mouth !== 'rest' }"
        />
        <img
          v-for="m in MOUTHS"
          :key="m"
          :src="src(m)"
          alt=""
          :style="place(m)"
          :class="{ off: mouth !== m }"
        />
        <img
          v-for="m in MOODS"
          :key="m"
          :src="src(m)"
          alt=""
          class="mood"
          :style="place(m)"
          :class="{ off: shown !== m }"
        /> </span
    ></Transition>
  </span>
</template>
<style scoped>
.face {
  position: relative;
  display: block;
  flex: none;
  width: var(--w);
  height: calc(var(--w) * 1.22);
  border-radius: 0 0 calc(var(--w) / 2) calc(var(--w) / 2);
  overflow: hidden;
  contain: paint;
}
.face::before {
  content: '';
  position: absolute;
  inset: auto 0 0;
  height: var(--w);
  border-radius: 50%;
  background: linear-gradient(150deg, var(--amber), var(--coral));
}
/* A gesture needs room for the arms: the disc becomes a card */
.face.posing,
.posing::before {
  border-radius: calc(var(--w) * 0.24);
}
.face.stage {
  width: 100%;
  height: auto;
  aspect-ratio: 760 / 860;
  border-radius: 0;
  overflow: visible;
  contain: none;
}
.stage::before {
  display: none;
}
.stage .ge {
  left: 0;
  width: 100%;
}
.in {
  position: absolute;
  left: 1%;
  top: 0;
  width: 98%;
  aspect-ratio: 626 / 876;
  transform-origin: 50% 85%;
}
.ge {
  left: -3.5%;
  width: 107%;
  aspect-ratio: 760 / 860;
}
.hd {
  position: absolute;
  aspect-ratio: 626 / 876;
}
img {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
}
.off {
  opacity: 0;
}
.mood,
.fd-enter-active,
.fd-leave-active {
  transition: opacity 0.35s;
}
.fd-enter-from,
.fd-leave-to {
  opacity: 0;
}
@media (prefers-reduced-motion: no-preference) {
  .in {
    animation: air 4.6s ease-in-out infinite alternate;
  }
  .in.talking {
    animation: nod 1.6s ease-in-out infinite alternate;
  }
}
@keyframes air {
  to {
    transform: translateY(0.7%);
  }
}
@keyframes nod {
  from {
    transform: rotate(-1deg);
  }
  to {
    transform: rotate(1.1deg) translateY(0.6%);
  }
}
</style>
