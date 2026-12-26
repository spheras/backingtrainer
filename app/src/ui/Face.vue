<script setup lang="ts">
import { computed } from 'vue';
import { portrait } from '../core/portraits';
import Icon from './Icon.vue';
/** Somebody who signs a piece, in a small round picture; a note for those of whom there is none */
const p = defineProps<{ who: string }>();
const src = computed(() => portrait(p.who));
</script>
<template>
  <span class="face"
    ><img v-if="src" :src="src" alt="" loading="lazy" decoding="async" /><Icon v-else name="music" :size="26"
  /></span>
</template>
<style scoped>
.face {
  display: grid;
  place-items: center;
  width: 64px;
  height: 64px;
  border-radius: 50%;
  overflow: hidden;
  background: linear-gradient(#3f7480, #1c4450);
  color: #ffffff8c;
}
img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 50% 0;
}
</style>
