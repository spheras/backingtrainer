<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue';
import { Luck, question } from '../../core/exam';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import { look, teacherId } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import { player } from '../player';
import { useTool } from '../tool';
/** One question. What is not right goes pale, with its reason, and it is asked again: nothing is lost. */
const p = defineProps<{ of: NonNullable<Page['ask']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const q = question(p.of, new Luck(Math.random)),
  play = player(),
  /** they fit two in a row, and all of them are seen on a phone */ short = q.options.every(
    (o) => (o.text ?? '').length < 15,
  ),
  no = ref<number[]>([]),
  yes = ref(false),
  tool = useTool(),
  picture = p.of.picture && look(teacherId.value, p.of.picture);
const hear = () => {
  const h = q.heard ?? q.after;
  if (!h) return;
  // It is written for the instrument, and it sounds where the instrument does
  const up = tool.value.instrument.transpose ?? 0;
  void play.play({ ...h, notes: h.notes.map(([a, d, m]) => [a, d, m - up]) });
};
let first = 0;
onMounted(() => {
  if (q.heard) first = window.setTimeout(hear, 900);
});
onBeforeUnmount(() => clearTimeout(first));
function pick(i: number) {
  if (yes.value) return;
  if (i === q.right) {
    yes.value = true;
    emit('say', q.why ? `${t('That is it!')} ${q.why}` : t('That is it!'), true);
    emit('done');
  } else if (!no.value.includes(i)) {
    no.value = [...no.value, i];
    emit('say', t('Nearly! Look again.'));
  }
}
</script>
<template>
  <div class="dg">
    <h2>{{ q.ask }}</h2>
    <img v-if="picture" :src="picture" alt="" />
    <Music v-if="q.music" :of="q.music" :size="50" />
    <button v-if="q.heard || q.after" class="btn soft mid1" @click="hear">
      <Icon name="volume" />{{ t('Hear it') }}
    </button>
    <div class="ops" :class="{ two: short }">
      <button
        v-for="(o, i) in q.options"
        :key="i"
        :class="{ no: no.includes(i), yes: yes && i === q.right }"
        @click="pick(i)"
      >
        <span>{{ o.text }}</span><Icon v-if="yes && i === q.right" name="check" />
      </button>
    </div>
  </div>
</template>
<style scoped>
h2 {
  font-size: clamp(22px, 4.4vw, 30px);
  line-height: 1.2;
  text-align: center;
  text-wrap: balance;
}
img {
  justify-self: center;
  max-width: 100%;
  max-height: 32vh;
  border-radius: 20px;
}
.ops {
  display: grid;
  gap: 12px;
}
.ops button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 64px;
  padding: 10px 18px;
  border-radius: 22px;
  background: var(--card);
  box-shadow: inset 0 0 0 2px var(--line);
  font-size: 19px;
  font-weight: 600;
  line-height: 1.3;
}
@media (max-width: 520px), (max-height: 520px) {
  .two {
    grid-template-columns: 1fr 1fr;
  }
  .two button {
    min-height: 58px;
    padding-inline: 10px;
  }
  .two button:last-child:nth-child(odd) {
    grid-column: 1 / -1;
  }
}
.ops .no {
  opacity: 0.4;
}
.ops .yes {
  background: var(--teal);
  color: #082019;
}
</style>
