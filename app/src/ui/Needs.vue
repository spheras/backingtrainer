<script setup lang="ts">
import { t } from '../core/i18n';
import { go } from '../core/nav';
import { over, said, say, settled, type Chapter } from '../core/theory';
import Icon from './Icon.vue';
/** What one has to know before something else. What was passed here is ticked already; the rest, whoever arrives says it, and is believed. */
defineProps<{ of: Chapter[] }>();
</script>
<template>
  <div v-for="x in of" :key="x.id" class="nd">
    <button
      class="tk"
      role="checkbox"
      :aria-checked="over(x)"
      :disabled="settled(x)"
      :aria-label="x.title"
      @click="say(x, !said(x))"
    >
      <span class="bx" :class="{ on: over(x), own: settled(x) }"
        ><Icon v-if="over(x)" name="check" :size="22" /></span
      ><span
        ><b>{{ x.title }}</b
        ><small>{{ x.aim }}</small
        ><small v-if="over(x)" class="how">{{
          settled(x) ? t('Passed here') : t('You told me that you know it')
        }}</small></span
      ></button
    ><button class="btn sm soft" @click="go({ theory: `@${x.id}` })">
      {{ over(x) ? t('Go over it') : t('I do not know this') }}
    </button>
  </div>
</template>
<style scoped>
.nd {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 10px;
  padding: 10px 0;
}
.nd + .nd {
  border-top: 1px solid var(--line);
}
.tk {
  display: flex;
  flex: 1 1 220px;
  align-items: center;
  gap: 14px;
  min-height: 52px;
  text-align: left;
}
.tk:disabled {
  opacity: 1;
}
.bx {
  display: grid;
  flex: none;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  box-shadow: inset 0 0 0 2.5px var(--dim);
}
.bx.on {
  background: var(--amber);
  box-shadow: none;
  color: #2a1c05;
}
.bx.own {
  background: var(--leaf);
  color: #10240f;
}
b,
small {
  display: block;
}
b {
  font-weight: 600;
}
small {
  color: var(--dim);
  font-size: 15px;
}
.how {
  color: var(--gold);
}
@media (max-width: 520px) {
  .tk {
    flex-basis: 100%;
  }
  .btn {
    margin-left: 50px;
  }
}
</style>
