<script setup lang="ts">
import { follow, saveTutor, tutorPrefs } from '../core/state';
import { teacher, teachers, type Teacher } from '../core/teachers';
import Face from './Face.vue';
/** The instruments that there are, each with who teaches it: the one that the guide plays, and that the scores are written for */
const emit = defineEmits<{ chosen: [] }>();
/** Whoever has no class goes on without one */
async function choose(x: Teacher) {
  const { off } = tutorPrefs.value;
  if (x !== teacher.value) {
    await follow(x);
    await saveTutor({ off });
  }
  emit('chosen');
}
</script>
<template>
  <div class="tt">
    <button v-for="x in teachers" :key="x.id" class="press" :aria-pressed="x === teacher" @click="choose(x)">
      <Face :who="x.id" :size="76" /><b>{{ x.instrument.title }}</b
      ><small>{{ x.name }}</small>
    </button>
  </div>
</template>
<style scoped>
.tt {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
.tt button {
  display: grid;
  justify-items: center;
  gap: 2px;
  min-width: 128px;
  padding: 14px 16px;
  border-radius: 22px;
  background: var(--card2);
  border: 3px solid #0000;
}
.tt [aria-pressed='true'] {
  border-color: var(--amber);
}
.tt b {
  margin-top: 6px;
  font: 700 19px/1.15 var(--display);
}
.tt small {
  color: var(--dim);
  font-size: 15px;
}
</style>
