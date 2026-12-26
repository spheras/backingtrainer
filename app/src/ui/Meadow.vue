<script setup lang="ts">
import { pic } from '../core/friends';
</script>
<template>
  <div class="md" aria-hidden="true">
    <img v-for="i in 3" :key="i" :src="pic('cloud')" class="cl" :class="'c' + i" alt="" />
    <svg viewBox="0 0 1200 220" preserveAspectRatio="none">
      <path fill="#a6e07c" d="M0 220V110Q220 20 520 96T1200 60V220z" />
      <path fill="#83ce62" d="M0 220V160Q340 84 700 150T1200 128V220z" />
    </svg>
  </div>
</template>
<style scoped>
.md {
  position: absolute;
  inset: 0;
  overflow: hidden;
  background: linear-gradient(#8ed7ff, #d9f4ff 70%);
  z-index: 0;
}
svg {
  position: absolute;
  inset: auto 0 0;
  width: 100%;
  height: 24vh;
  min-height: 120px;
}
img {
  position: absolute;
}
.cl {
  width: 150px;
  opacity: 0.85;
  animation: cl 90s linear infinite;
}
.c1 {
  top: 14%;
  animation-delay: -20s;
}
.c2 {
  top: 34%;
  width: 100px;
  animation-duration: 130s;
  animation-delay: -90s;
}
.c3 {
  top: 54%;
  width: 190px;
  opacity: 0.6;
  animation-duration: 110s;
  animation-delay: -60s;
}
@keyframes cl {
  from {
    transform: translateX(-200px);
  }
  to {
    transform: translateX(calc(100vw + 40px));
  }
}
</style>
