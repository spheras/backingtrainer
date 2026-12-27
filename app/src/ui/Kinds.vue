<script setup lang="ts">
import { onMounted } from 'vue';
import { t } from '../core/i18n';
import { kind, kinds, setKind } from '../core/notes';
import { called } from '../core/teachers';
/** Which of the instruments that look alike one has, and how to know */
// Whoever goes on without touching anything has seen it: the usual one is theirs
onMounted(() => kind.value && void setKind(kind.value));
</script>
<template>
  <section class="panel">
    <h2>{{ t('Which one is yours?') }}</h2>
    <div class="chips" role="group" :aria-label="t('Which one is yours?')">
      <button
        v-for="k in kinds"
        :key="k.name"
        class="chip"
        :aria-pressed="k.name === kind"
        @click="setKind(k.name)"
      >
        {{ called(k.name) }}
      </button>
    </div>
    <p>{{ called(kinds.find((k) => k.name === kind)?.tell ?? '') }}</p>
  </section>
</template>
<style scoped>
h2 {
  font-size: 22px;
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 12px 0;
}
</style>
