<script setup lang="ts">
import type { Game } from '../core/echo';
import { t } from '../core/i18n';
import { back, route } from '../core/nav';
import { dress, teacher } from '../core/teachers';
import Icon from '../ui/Icon.vue';
import ByEar from '../ui/ByEar.vue';
import { hearing } from '../ui/hearing';
/** A game by ear, for as long as one likes, with the notes one knows */
const ear = hearing(),
  game = route.game as Game;
if (teacher.value) void dress(teacher.value.id);
</script>
<template>
  <div class="screen">
    <div class="mid">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ game === 'echo' ? t('The echo') : t('Question and answer') }}</h1>
      </header>
      <ByEar :game="game" :ear="ear" />
    </div>
  </div>
</template>
<style scoped>
header {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 18px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
}
</style>
