<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { drawnLine, isFine, lightsOf, systems } from '../../core/doing';
import { t } from '../../core/i18n';
import type { Beat, Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import Lights from './Lights.vue';
import { sounding } from './sounding';
/** Music on the wall, and a teacher who explains it without hurry: the music stays, what is spoken of lights up, and one goes on when one likes */
const p = defineProps<{ of: NonNullable<Page['tell']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  s = sounding(),
  lights = computed(() => s.lights.value ?? lightsOf(p.of.meter ?? [4, 4], isFine(p.of), p.of.groups)),
  /** 0 is what the page itself says */ n = ref(0),
  beat = computed<Partial<Beat>>(() => p.of.beats[n.value - 1] ?? { hear: p.of.hear }),
  last = computed(() => n.value === p.of.beats.length),
  rows = computed(() => systems(drawnLine(p.of), narrow ? 2 : 4)),
  /** where one has to look */ row = computed(() => {
    const i = s.note.value >= 0 ? s.note.value : (beat.value.notes?.[0] ?? 0);
    return rows.value.findIndex((s) => i < s.to);
  });
let soon = 0;
const still = () => {
  clearTimeout(soon);
  s.still();
};
const hear = () => {
  clearTimeout(soon);
  void s.line(p.of, p.of.count);
};
function go(k: number) {
  still();
  n.value = k;
  emit('say', beat.value.says ?? '');
  if (beat.value.hear) soon = window.setTimeout(hear, 700);
  if (last.value) emit('done');
}
onMounted(() => go(0));
onBeforeUnmount(still);
</script>
<template>
  <div class="dg">
    <figure>
      <Leaf
        :rows="rows"
        :size="narrow ? 48 : 52"
        :room="narrow ? 3 : undefined"
        :row="row"
        :at="s.note.value"
        :light="beat.notes"
        :sign="beat.sign"
      />
      <figcaption v-if="of.by">{{ of.by }}</figcaption>
    </figure>
    <Lights v-if="of.count" :of="lights" :at="s.light.value" />
    <div class="acts">
      <button v-if="n" class="btn soft" @click="go(n - 1)">{{ t('Say that again') }}</button><button
        class="btn soft"
        @click="hear"
      >
        <Icon name="volume" />{{ t('Hear it') }}</button
      ><button v-if="!last" class="btn main" @click="go(n + 1)">{{ t('Go on') }}</button>
    </div>
    <p class="pt" role="img" :aria-label="t('{0} of {1}', n + 1, of.beats.length + 1)">
      <i v-for="i in of.beats.length + 1" :key="i" :class="{ on: i <= n + 1 }" />
    </p>
  </div>
</template>
<style scoped>
@media (max-width: 520px) {
  .acts .btn {
    padding-inline: 13px;
  }
}
figure {
  display: grid;
  gap: 8px;
  margin: 0;
}
figcaption {
  text-align: center;
  color: var(--dim);
  font-size: 16px;
}
.pt {
  display: flex;
  justify-content: center;
  gap: 8px;
}
.pt i {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--line);
}
.pt .on {
  background: var(--amber);
}
</style>
