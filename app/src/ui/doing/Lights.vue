<script setup lang="ts">
import { computed } from 'vue';
import { lightName, type Lights } from '../../core/doing';
/** What is counted in a bar, in lights: the large ones are the beats, where the foot falls. The one that sounds fills up. */
const p = defineProps<{ of: Lights; at?: number }>();
const groups = computed(() => {
  const from = p.of.beats ?? Array.from({ length: p.of.n / p.of.by }, (_, g) => g * p.of.by);
  return from.map((a, k) => Array.from({ length: (from[k + 1] ?? p.of.n) - a }, (_, i) => a + i));
});
</script>
<template>
  <div class="li" :class="{ many: of.n > 6, more: of.n > 9 }" aria-hidden="true">
    <span v-for="(g, k) in groups" :key="k" class="g"
      ><i v-for="(n, i) in g" :key="n" :class="{ big: !i, on: n === at }">{{ lightName(of, n) }}</i></span
    >
  </div>
</template>
<style scoped>
.li {
  display: flex;
  justify-content: center;
  gap: clamp(8px, 3vw, 22px);
}
.g {
  display: flex;
  align-items: center;
  gap: clamp(4px, 1.4vw, 9px);
  padding: 6px 10px;
  border-radius: 30px;
  background: var(--card);
}
i {
  display: grid;
  place-items: center;
  width: clamp(26px, 7.4vw, 34px);
  aspect-ratio: 1;
  border-radius: 50%;
  background: var(--card2);
  font: 700 16px/1 var(--display);
  color: var(--dim);
}
.big {
  width: clamp(34px, 9.6vw, 46px);
  font-size: 21px;
  color: var(--ink);
}
.many,
.many .g {
  gap: clamp(3px, 1vw, 9px);
}
.many .g {
  padding: 5px clamp(4px, 1.2vw, 10px);
}
.many i {
  width: clamp(18px, 5vw, 34px);
}
.many .big {
  width: clamp(27px, 7.4vw, 46px);
}
.more i {
  width: clamp(15px, 4.3vw, 34px);
}
.more .big {
  width: clamp(23px, 6.6vw, 46px);
}
.on {
  background: var(--teal);
  color: #082019;
}
.big.on {
  background: var(--amber);
  color: var(--on);
}
</style>
