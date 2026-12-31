<script lang="ts">
export interface Option {
  id: string;
  icon: string;
  name: string;
  /** a switch, on or off; without it, a door to something else */ on?: boolean;
  /** what is chosen now, beside a door */ value?: string;
  go: () => void;
}
export interface Way {
  id: string;
  icon: string;
  name: string;
  on: boolean;
  go: () => void;
}
</script>
<script setup lang="ts">
import { t } from '../core/i18n';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
/** Everything that can be asked of the stand, each thing with its drawing and its name. Nothing is only a drawing here: this is where one looks for it */
defineProps<{ ways: Way[]; groups: { title: string; rows: Option[] }[] }>();
defineEmits<{ close: [] }>();
</script>
<template>
  <Sheet :title="t('Options')" @close="$emit('close')">
    <div v-if="ways.length" class="ways" role="group" :aria-label="t('How it is played')">
      <button v-for="w in ways" :key="w.id" :class="w.id" :aria-pressed="w.on" @click="w.go()">
        <Icon :name="w.icon" />{{ w.name }}
      </button>
    </div>
    <div class="groups">
      <section v-for="g in groups" :key="g.title">
        <h3>{{ g.title }}</h3>
        <button
          v-for="r in g.rows"
          :key="r.id"
          class="r"
          :class="r.id"
          :role="r.on === undefined ? undefined : 'switch'"
          :aria-checked="r.on"
          @click="r.go()"
        >
          <Icon :name="r.icon" /><span class="grow">{{ r.name }}</span
          ><template v-if="r.on === undefined"
            ><em v-if="r.value">{{ r.value }}</em
            ><Icon class="to" name="next" :size="18" /></template
          ><i v-else :class="{ on: r.on }" />
        </button>
      </section>
    </div>
  </Sheet>
</template>
<style scoped>
.ways {
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: 1fr;
  gap: 8px;
}
.ways button {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 80px;
  padding: 8px 4px;
  border-radius: 18px;
  background: var(--card2);
  font-weight: 600;
  font-size: 16px;
  line-height: 1.15;
  text-align: center;
}
.ways [aria-pressed='true'] {
  background: var(--amber);
  color: #2a1c04;
}
h3 {
  margin: 14px 0 2px;
  font-size: 16px;
  color: var(--dim);
}
.r {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  min-height: 50px;
  text-align: left;
  font-weight: 600;
  border-top: 1px solid rgb(var(--ink-rgb) / 10%);
}
.r em {
  font-style: normal;
  color: var(--amber);
}
.to {
  opacity: 0.5;
}
i {
  width: 50px;
  height: 30px;
  border-radius: 15px;
  background: rgb(var(--ink-rgb) / 18%);
  position: relative;
  flex: none;
  transition: background-color 0.2s;
}
i::after {
  content: '';
  position: absolute;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: var(--ink);
  top: 3px;
  left: 3px;
  transition: transform 0.24s var(--ease);
}
i.on {
  background: var(--teal);
}
i.on::after {
  transform: translateX(20px);
}
/* Lying down there is little height: the two lists, side by side */
@media (max-height: 560px) and (min-width: 600px) {
  .groups {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0 24px;
  }
  .ways button {
    flex-direction: row;
    min-height: 50px;
  }
}
</style>
