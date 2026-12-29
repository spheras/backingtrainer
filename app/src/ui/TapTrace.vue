<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import type { Trace } from '../core/rhythm';
/** What was written over what was done: where each note began, and, if it counted, how long it was held. It is only seen when it is over. */
const p = defineProps<{
  of: Trace;
  /** seconds of the whole, and of each beat */ long: number;
  beat: number;
}>();
const at = (s: number) => `${(100 * Math.max(0, s)) / p.long}%`,
  wide = (from: number, s: number) =>
    `${(100 * Math.min(p.long - Math.max(0, from), s + Math.min(0, from))) / p.long}%`,
  beats = computed(() => Array.from({ length: Math.round(p.long / p.beat) + 1 }, (_, i) => i * p.beat));
</script>
<template>
  <div class="tr" role="img" :aria-label="t('What was written, and what you did')">
    <small>{{ t('Written') }}</small>
    <div class="ln">
      <u v-for="b in beats" :key="b" :style="{ left: at(b) }" />
      <i v-for="[a, l] in of.want" :key="a" class="w" :style="{ left: at(a), width: wide(a, l) }" />
    </div>
    <small>{{ t('You') }}</small>
    <div class="ln">
      <u v-for="b in beats" :key="b" :style="{ left: at(b) }" />
      <i
        v-for="g in of.got.filter((x) => x.at < long)"
        :key="g.at"
        :class="[g.how, { cut: g.kept === false, tick: !g.long }]"
        :style="{ left: at(g.at), width: wide(g.at, g.long) }"
      />
    </div>
    <p>
      <span class="exact">{{ t('Spot on') }}</span><span class="good">{{ t('In its place') }}</span
      ><span v-if="of.got.some((g) => g.kept === false)" class="cut">{{ t('Not its length') }}</span
      ><span v-if="of.got.some((g) => g.how === 'off')" class="off">{{ t('Too early or too late') }}</span
      ><span v-if="of.got.some((g) => g.how === 'no')" class="no">{{ t('Not there') }}</span>
    </p>
  </div>
</template>
<style scoped>
.tr {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: 6px 12px;
}
small {
  color: var(--dim);
  font-size: 14px;
}
.ln {
  position: relative;
  height: 26px;
}
u {
  position: absolute;
  inset-block: -2px;
  width: 1px;
  background: var(--line);
}
i {
  position: absolute;
  inset-block: 3px;
  min-width: 5px;
  border-radius: 7px;
  border-right: 2px solid #0000;
  background-clip: padding-box;
}
.w {
  background-color: var(--dim);
  opacity: 0.55;
}
i.exact,
.exact::before {
  background-color: var(--amber);
}
i.good,
.good::before {
  background-color: var(--teal);
}
i.off,
.off::before {
  background-color: #a48ff0;
}
i.no,
.no::before {
  background-color: var(--coral);
}
/* Only where it began: its length was not asked for */
i.tick {
  width: 9px !important;
}
/* One that was not held for its length has its end open */
i.cut {
  border-radius: 7px 0 0 7px;
  -webkit-mask: linear-gradient(90deg, #000 40%, #0003);
  mask: linear-gradient(90deg, #000 40%, #0003);
}
p {
  grid-column: 1 / -1;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 4px 16px;
  color: var(--dim);
  font-size: 14px;
}
p span::before {
  content: '';
  display: inline-block;
  width: 11px;
  height: 11px;
  margin-right: 6px;
  border-radius: 4px;
}
.cut::before {
  background: linear-gradient(90deg, var(--teal), #0000);
}
</style>
