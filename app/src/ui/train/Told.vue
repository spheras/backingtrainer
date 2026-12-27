<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../../core/i18n';
import { cleanly, PACE, right, rungs, type Ladder } from '../../core/ladder';
import type { Read } from '../../core/reader';
import { climbOf } from '../../core/training';
import Icon from '../Icon.vue';
import Teacher from '../Teacher.vue';
import Climbing from './Climbing.vue';
/** How a score that was read with a finger went, and what to do now. The notes that went wrong are marked on the page, over this. */
const p = defineProps<{
  of: Read;
  ladder: Ladder;
  /** only the bars that resisted */ part: boolean;
  /** it counted for the rung where one is */ counted: boolean;
  /** one goes up to the next rung */ up: boolean;
  /** there are bars to go over */ hard: boolean;
  /** it is part of the training, and another score comes after it */ training: boolean;
  /** the test to go up at once */ leap: boolean;
  /** a work, and not a page written for the training */ work: boolean;
}>();
defineEmits<{
  close: [];
  again: [];
  resist: [];
  /** all of it again */ all: [];
  next: [];
  other: [];
  play: [];
  study: [];
  rung: [];
}>();
const rhythm = computed(() => p.ladder === 'rhythm'),
  clean = computed(() => cleanly(p.ladder, p.of)),
  /** all of it right, and spelt */ slow = computed(() => !rhythm.value && right(p.of) && !clean.value),
  climb = computed(() => climbOf(p.ladder)),
  next = computed(() => rungs(p.ladder)[climb.value.at - 1]?.title);
const says = computed(() => {
  if (p.up)
    return p.leap
      ? t('You knew it. We leave this rung behind: here comes the next one.')
      : t(
          'This rung is yours: many pages, and on several days. Now with your instrument, and here comes the next one.',
        );
  if (p.part)
    return right(p.of, 0.85)
      ? t('Now they come out! Let us see the whole score again.')
      : t('They still resist. It is normal: tomorrow they will be easier.');
  if (clean.value) return t('A clean page! That is how one learns to read: one page, and then another.');
  if (slow.value) return t('All of it right, but still spelling. A little quicker, without fear of a slip.');
  if (p.leap) return t('Not yet at once, but there is no hurry: this rung will do you good.');
  return right(p.of, 0.7)
    ? t('Quite well. Let us go over the bars that resisted, and then another page.')
    : t('This one was hard. Slowly: only the bars that resisted.');
});
/** What is offered first */
const main = computed(() =>
  p.up
    ? 'rung'
    : p.part
      ? 'all'
      : p.hard && !clean.value
        ? 'resist'
        : p.training
          ? 'next'
          : p.work
            ? 'play'
            : 'again',
);
const look = (x: string) => (main.value === x ? 'main first' : 'soft');
</script>
<template>
  <section class="td" role="status">
    <button class="x" :aria-label="t('Look at the score')" @click="$emit('close')">
      <Icon name="close" :size="20" />
    </button>
    <Teacher :text="says" :head="up || clean ? 'arms' : 'book'" :size="72" />
    <p class="how">
      <b class="num">{{ of.ok }}/{{ of.of }}</b
      ><span>{{ rhythm ? t('in their place') : t('at the first touch') }}</span
      ><template v-if="of.pace"
        ><b class="num">{{ Math.round(of.pace) }}</b
        ><span
          >{{ t('notes a minute')
          }}<template v-if="slow"> · {{ t('from {0} on, it counts', PACE) }}</template></span
        ></template
      ><template v-if="of.extra"
        ><b class="num">{{ of.extra }}</b
        ><span>{{ t('where there was nothing') }}</span></template
      >
    </p>
    <Climbing v-if="counted && !up" :of="climb" />
    <div class="acts">
      <template v-if="up"
        ><button class="btn soft" @click="$emit('study')">
          <Icon name="music" />{{ t('This rung, with your instrument') }}</button
        ><button class="btn main first" @click="$emit('rung')">
          {{ next ? t('Next: {0}', t(next)) : t('Finish') }}
        </button></template
      ><template v-else
        ><button v-if="part" class="btn" :class="look('all')" @click="$emit('all')">
          <Icon name="start" />{{ t('The whole score') }}</button
        ><button v-if="hard && !part" class="btn" :class="look('resist')" @click="$emit('resist')">
          <Icon name="loop" />{{ t('The bars that resisted') }}</button
        ><button class="btn" :class="look('again')" @click="$emit('again')">
          <Icon name="play" />{{ t('Again') }}</button
        ><button v-if="training" class="btn" :class="look('next')" @click="$emit('next')">
          <Icon name="next" />{{ t('Another score') }}</button
        ><button v-if="!training" class="btn soft" @click="$emit('other')">
          <Icon :name="rhythm ? 'music' : 'metronome'" />{{
            rhythm ? t('Now its notes') : t('Now its rhythm')
          }}</button
        ><button v-if="work" class="btn" :class="look('play')" @click="$emit('play')">
          <Icon name="music" />{{ t('With your instrument') }}
        </button></template
      >
    </div>
  </section>
</template>
<style scoped>
.td {
  position: absolute;
  z-index: 5;
  left: 50%;
  bottom: 0;
  display: grid;
  gap: 12px;
  width: min(760px, 100%);
  max-height: 72%;
  padding: 16px 18px calc(16px + var(--safe, env(safe-area-inset-bottom)));
  overflow-y: auto;
  transform: translateX(-50%);
  border-radius: 28px 28px 0 0;
  background: var(--bg2);
  color: var(--ink);
  box-shadow: 0 -8px 40px #0006;
  animation: up 0.35s var(--ease);
}
.x {
  position: absolute;
  z-index: 1;
  top: 6px;
  right: 6px;
  display: grid;
  place-items: center;
  width: 46px;
  height: 46px;
}
.how {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 2px 8px;
}
.how b {
  font: 800 28px/1.1 var(--display);
  color: var(--gold);
}
.how span {
  margin-right: 14px;
  color: var(--dim);
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.acts .btn {
  flex: 1 1 auto;
  min-height: 52px;
  padding-block: 6px;
  white-space: normal;
  line-height: 1.15;
}
.first {
  order: -1;
}
@keyframes up {
  from {
    transform: translate(-50%, 60px);
    opacity: 0;
  }
}
</style>
