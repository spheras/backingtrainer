<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import type { FacetId, Option } from '../core/filter';
import Portrait from './Portrait.vue';
import Levels from './Levels.vue';
/** The filter at hand: the one that goes with the order in use */
const p = defineProps<{ id: FacetId; name: string; options: Option[] }>();
const emit = defineEmits<{ toggle: [string] }>();
const some = computed(() => p.options.some((o) => o.on)),
  /** Those that would leave nothing, because of what is chosen in the other filters, are not offered */
  there = computed(() => p.options.filter((o) => o.n || o.on));
/** “Bach, Johann Sebastian” -> “Bach” */
const last = (s: string) => s.split(', ')[0];
</script>
<template>
  <Levels v-if="id === 'level'" :options="options" @toggle="emit('toggle', $event)" />
  <div
    v-else
    :key="id"
    class="hs bar"
    :class="{ who: id === 'author' }"
    role="group"
    :aria-label="t('Filter by: {0}', t(name))"
  >
    <template v-if="id === 'author'"
      ><button
        v-for="o in there"
        :key="o.value"
        class="p"
        :class="{ off: some && !o.on }"
        :aria-pressed="o.on"
        :aria-label="`${t(o.label)}: ${o.n}`"
        @click="emit('toggle', o.value)"
      >
        <Portrait :who="o.value" /><b>{{ last(t(o.label)) }}</b
        ><span class="num">{{ o.n }}</span>
      </button></template
    >
    <template v-else
      ><button
        v-for="o in there"
        :key="o.value"
        class="chip o"
        :aria-pressed="o.on"
        @click="emit('toggle', o.value)"
      >
        {{ t(o.label) }}<span class="num">{{ o.n }}</span>
      </button></template
    >
  </div>
</template>
<style scoped>
.bar {
  gap: 8px;
  margin-top: 14px;
}
.o {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 14px;
  color: var(--ink);
  background: none;
  box-shadow: inset 0 0 0 1.5px var(--line);
}
.o .num {
  color: var(--dim);
  font-weight: 500;
}
.o[aria-pressed='true'] {
  color: var(--bg);
  background: var(--amber);
}
.o[aria-pressed='true'] .num {
  color: inherit;
  opacity: 0.65;
}
.who {
  gap: 6px;
}
.p {
  display: grid;
  justify-items: center;
  width: 84px;
  gap: 2px;
  padding: 4px 0;
  transition: opacity 0.2s;
}
.p b {
  max-width: 100%;
  margin-top: 5px;
  font: 700 15px/1.15 var(--display);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.p .num {
  color: var(--dim);
  font-size: 14px;
  line-height: 1.1;
}
.p .face {
  transition: box-shadow 0.2s;
}
.p[aria-pressed='true'] .face {
  box-shadow:
    0 0 0 3px var(--bg),
    0 0 0 6px var(--amber);
}
.off {
  opacity: 0.5;
}
@media (min-width: 1080px) {
  .bar {
    margin-inline: 0;
    padding-inline: 0;
  }
  .bar:not(.who) {
    flex-wrap: wrap;
  }
}
</style>
