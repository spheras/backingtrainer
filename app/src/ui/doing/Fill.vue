<script setup lang="ts">
import { computed } from 'vue';
/** A bar as a tray with its places, and each figure as wide as it lasts: one sees whether it is full, whether something is missing, and what does not fit */
const p = defineProps<{
  /** in quarters; a rest, if negative */ of: number[];
  /** how many places it has, how long each one is, and how many go in a beat */ n: number;
  unit: number;
  by: number;
  beats?: number[];
}>();
const wide = computed(() => {
  let at = 0;
  return p.of.map((d) => {
    const x = { at: at / p.unit, w: Math.abs(d) / p.unit, rest: d < 0 };
    at += Math.abs(d);
    return { ...x, over: x.at + x.w > p.n + 1e-6 };
  });
});
/** the places there are to be drawn: more than those of the bar, if something is left over */
const all = computed(() =>
  Math.max(p.n, Math.ceil((wide.value.at(-1)?.at ?? 0) + (wide.value.at(-1)?.w ?? 0))),
);
</script>
<template>
  <div class="fi" :style="{ '--n': all }" aria-hidden="true">
    <i
      v-for="k in all"
      :key="k"
      :class="{ beat: (beats ? beats.includes(k - 1) : (k - 1) % by === 0) && k <= n, out: k > n }"
      :style="{ gridColumn: k }"
      >{{ k }}</i
    >
    <b
      v-for="(x, i) in wide"
      :key="'b' + i"
      :class="{ over: x.over, rest: x.rest }"
      :style="{ left: `${(100 * x.at) / all}%`, width: `calc(${(100 * x.w) / all}% - 4px)` }"
      >{{ Math.round(x.w * 100) / 100 }}</b
    >
  </div>
</template>
<style scoped>
.fi {
  position: relative;
  display: grid;
  grid-template-columns: repeat(var(--n), 1fr);
  width: 100%;
  max-width: 460px;
  justify-self: center;
  padding-bottom: 46px;
}
i {
  padding: 3px 0 5px;
  border-left: 1px solid var(--line);
  text-align: center;
  font: 600 15px/1.2 var(--display);
  color: var(--dim);
}
i:last-of-type {
  border-right: 1px solid var(--line);
}
.beat {
  border-left: 3px solid var(--amber);
  color: var(--ink);
}
.out {
  color: var(--flame);
}
b {
  position: absolute;
  bottom: 0;
  display: grid;
  place-items: center;
  height: 42px;
  margin-left: 2px;
  border-radius: 12px;
  background: var(--teal);
  color: #082019;
  font: 800 19px/1 var(--display);
}
.rest {
  background: none;
  box-shadow: inset 0 0 0 2px var(--teal);
  color: var(--ink);
}
.over {
  background: var(--flame);
  color: #2a0b03;
}
</style>
