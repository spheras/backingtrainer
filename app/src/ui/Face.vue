<script lang="ts">
export type Mood = 'happy' | 'down' | 'listen' | 'serious' | 'think' | 'surprise' | 'proud' | 'wait';
export type Pose = 'play' | 'hold' | 'clap' | 'mind' | 'count' | 'cross';
/** How long each of the two moments of a gesture lasts, in ms. The count goes with the beat, from outside. */
const RHYTHM: Record<Pose, [number, number]> = {
    play: [420, 340],
    hold: [3400, 700],
    clap: [230, 170],
    mind: [900, 520],
    count: [0, 0],
    cross: [2600, 2200],
  },
  MOUTHS = ['e', 'a', 'o'],
  MOODS: Mood[] = ['down', 'listen', 'serious', 'think', 'surprise', 'proud', 'wait'];
</script>
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { mouth, talking } from '../core/speech';
import { dress, look, teacherId, teachers } from '../core/teachers';
/**
 * A teacher, rising out of their disc. The mouth follows what is said (core/speech.ts), now and then they blink, and they have a mood or make a
 * gesture. The drawings and their places come from the library of each one: only the face is compulsory, and what there is no drawing of is
 * simply not seen. The mouths are always there, unseen: one that had to be fetched would come late.
 */
const q = defineProps<{
  /** whose face: that of the teacher at hand, if nothing is said */ who?: string;
  size?: number;
  mood?: Mood;
  /** a clap lasts a moment, and then they are only happy */ pose?: Pose;
  /** large and cut out, with nothing behind: always in a gesture, which are all of the same size */ stage?: boolean;
  /** in the count of a bar: the beat, to move with it */ beat?: number;
}>();
const id = computed(() => q.who ?? teacherId.value),
  places = computed(() => teachers.value.find((x) => x.id === id.value)?.places ?? {}),
  src = (picture: string) => look(id.value, picture),
  place = (picture: string) => {
    const [left, top, width] = places.value[picture] ?? [0, 0, 100];
    return { left: `${left}%`, top: `${top}%`, width: `${width}%` };
  };
watch(id, (x) => void dress(x), { immediate: true });
const clapped = ref(false),
  mood = computed(() => (clapped.value ? 'happy' : q.mood)),
  /** Large, there is always a gesture: with the instrument in their hands */
  posed = computed<Pose | undefined>(() =>
    [clapped.value ? undefined : q.pose, q.stage ? ('hold' as const) : undefined].find((x) => x && src(x)),
  );
const shut = ref(false),
  second = ref(false),
  still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const twice = computed(() => !!posed.value && !!src(posed.value + '2')),
  /** The second moment is a patch over the first one, or the whole drawing again: then the first one is not seen behind it */
  whole = computed(() => twice.value && place(posed.value + '2').width === '100%'),
  head = computed(() => !!posed.value && `${posed.value}.head` in places.value),
  mouths = computed(() => MOUTHS.filter(src)),
  moods = computed(() => MOODS.filter(src));
/** The mood gives way to the mouth: the drawing of a mood has its own */
const shown = computed(() => (talking.value || mood.value === 'happy' ? undefined : mood.value));
const smiling = computed(() => mood.value === 'happy' || (talking.value && mood.value === 'proud'));
let lid = 0,
  move = 0,
  end = 0;
function blink() {
  shut.value = !shut.value;
  lid = window.setTimeout(blink, shut.value ? 120 : 2400 + Math.random() * 3800);
}
function step() {
  clearTimeout(move);
  const r = posed.value && RHYTHM[posed.value];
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
    clapped.value = false;
    clearTimeout(end);
    if (x === 'clap') end = window.setTimeout(() => (clapped.value = true), 4200);
  },
  { immediate: true },
);
watch(
  posed,
  () => {
    second.value = false;
    step();
  },
  { immediate: true },
);
let down = 0;
watch(
  () => q.beat,
  (b) => {
    if (posed.value !== 'count' || !b) return;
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
        <img :src="src(posed)" alt="" :style="place(posed)" :class="{ off: second && whole }" /><img
          v-if="twice"
          :src="src(posed + '2')"
          alt=""
          :style="place(posed + '2')"
          :class="{ off: !second }"
        /><span v-if="head" class="hd" :style="place(posed + '.head')"
          ><img
            v-if="posed !== 'hold' && src('lids')"
            :src="src('lids')"
            alt=""
            :style="place('lids')"
            :class="{ off: !shut }" />
          <img
            v-for="m in mouths"
            :key="m"
            :src="src(m)"
            alt=""
            :style="place(m)"
            :class="{ off: mouth !== m }"
        /></span> </span
      ><span v-else-if="src('face')" key="face" class="in" :class="{ talking }">
        <img :src="src('face')" alt="" />
        <img v-if="src('eyes')" :src="src('eyes')" alt="" :style="place('eyes')" :class="{ off: !smiling }" />
        <img
          v-if="src('lids')"
          :src="src('lids')"
          alt=""
          :style="place('lids')"
          :class="{ off: !shut || shown }"
        />
        <img
          v-if="src('happy')"
          :src="src('happy')"
          alt=""
          :style="place('happy')"
          :class="{ off: !smiling || mouth !== 'rest' }"
        />
        <img
          v-for="m in mouths"
          :key="m"
          :src="src(m)"
          alt=""
          :style="place(m)"
          :class="{ off: mouth !== m }"
        />
        <img
          v-for="m in moods"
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
