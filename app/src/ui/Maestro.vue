<script lang="ts">
import places from '../assets/maestro/places.json';
const urls = import.meta.glob<string>('../assets/maestro/*.webp', { eager: true, import: 'default' });
/** Arms open, writing in the book of the academy, presenting somebody, and with the baton */
export type Bearing = 'arms' | 'book' | 'show' | 'baton';
const src = (id: string) => urls[`../assets/maestro/${id}.webp`],
  place = (id: string) => {
    const [left, top, width] = (places as unknown as Record<string, [number, number, number]>)[id];
    return { left: `${left}%`, top: `${top}%`, width: `${width}%` };
  };
/** Asked for beforehand, so that he does not come late to his own door */
export const summon = () => Object.values(urls).forEach((u) => (new Image().src = u));
</script>
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { mouth, talking } from '../core/speech';
/**
 * The head of the academy, always on the stage. The mouth follows what he says (core/speech.ts) and now and then he blinks. The pieces and
 * their places come from tools/bt/maestro.py. He smiles with his own mouth when he is quiet; half turned, he has no other.
 */
const p = defineProps<{ pose: Bearing }>();
const still = matchMedia('(prefers-reduced-motion: reduce)').matches,
  shut = ref(false),
  speaks = computed(() => `${p.pose}.a` in places);
const MOUTHS = { rest: 'shut', a: 'a', e: 'e', o: 'o' } as const;
let lid = 0;
function blink() {
  shut.value = !shut.value;
  lid = window.setTimeout(blink, shut.value ? 120 : 2600 + Math.random() * 3600);
}
onMounted(() => {
  if (!still) lid = window.setTimeout(blink, 2000);
});
onBeforeUnmount(() => clearTimeout(lid));
</script>
<template>
  <span class="ma" aria-hidden="true">
    <Transition name="fd"
      ><span :key="pose" class="in" :class="{ talking }"
        ><img :src="src(pose)" alt="" :style="place(pose)" /><template v-if="speaks"
          ><img
            :src="src(`${pose}.lids`)"
            alt=""
            :style="place(`${pose}.lids`)"
            :class="{ off: !shut }" /><img
            v-for="(m, k) in MOUTHS"
            :key="m"
            :src="src(`${pose}.${m}`)"
            alt=""
            :style="place(`${pose}.${m}`)"
            :class="{ off: !talking || mouth !== k }" /></template></span
    ></Transition>
  </span>
</template>
<style scoped>
.ma {
  position: relative;
  display: block;
  width: 100%;
  aspect-ratio: 780 / 860;
}
.in {
  position: absolute;
  inset: 0;
  transform-origin: 50% 85%;
}
img {
  position: absolute;
}
.off {
  opacity: 0;
}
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
    transform: rotate(-0.8deg);
  }
  to {
    transform: rotate(0.9deg) translateY(0.5%);
  }
}
</style>
