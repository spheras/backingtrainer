<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { rhythmLine } from '../../core/doing';
import { soundOf } from '../../core/exam';
import { t } from '../../core/i18n';
import { drawn, tappedWell, type Tapped } from '../../core/rhythm';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import TapPad from '../TapPad.vue';
import { player } from '../player';
/** A rhythm to be tapped, after hearing it. As many times as one likes. */
const p = defineProps<{ of: NonNullable<Page['clap']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const play = player(),
  r = computed(() => rhythmLine(p.of)),
  last = ref<Tapped>();
const hear = () => void play.play({ ...soundOf(r.value, 1), ...(p.of.bpm && { bpm: p.of.bpm }) });
onMounted(() => window.setTimeout(() => last.value || hear(), 700));
function done(x: Tapped) {
  last.value = x;
  if (tappedWell(x)) {
    emit('say', t('That is it!'), true);
    emit('done');
  } else
    emit(
      'say',
      x.ok >= x.of * 0.6 ? t('Nearly! Once more.') : t('Listen to it first, and count aloud. Once more.'),
    );
}
</script>
<template>
  <div class="dg">
    <Music :of="drawn(r)" :size="44" :each="last?.each" />
    <TapPad :of="r" :grade="1" :play="play" :bpm="of.bpm" @done="done" />
    <button class="btn soft mid1" @click="hear"><Icon name="volume" />{{ t('Hear how it goes') }}</button>
  </div>
</template>
