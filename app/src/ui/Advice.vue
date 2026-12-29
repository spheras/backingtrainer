<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import { hush, say } from '../core/speech';
import { aloud } from '../core/state';
import { teacher } from '../core/teachers';
import Face from './Face.vue';
import Icon from './Icon.vue';
/** One thing to have in mind, before beginning to play. It goes away by itself with the first note. If it is long, only its beginning is there until one
 *  asks for the rest: under it is the music that it speaks of. */
const p = defineProps<{ text: string }>();
defineEmits<{ close: [] }>();
const FEW = 170,
  whole = ref(false),
  /** as many sentences as fit, and one at least */ start = computed(() => {
    if (p.text.length <= FEW) return p.text;
    let s = '';
    for (const x of p.text.match(/[^.!?…]+[.!?…]+\s*|.+$/g) ?? [p.text]) {
      if (s && s.length + x.length > FEW) break;
      s += x;
    }
    return s.trim();
  }),
  folded = computed(() => !whole.value && start.value.length < p.text.length);
onMounted(() => say(p.text, aloud.value, teacher.value?.voice));
onBeforeUnmount(hush);
</script>
<template>
  <div class="ad" :class="{ whole }" role="note">
    <Face v-if="!whole" :size="60" mood="down" />
    <div class="tx">
      <p>{{ folded ? start : text }}</p>
      <button v-if="folded" class="btn soft" @click="whole = true">{{ t('Read it all') }}</button>
    </div>
    <button class="x" :aria-label="t('Close')" @click="$emit('close')">
      <Icon name="close" :size="20" />
    </button>
  </div>
</template>
<style scoped>
.ad {
  display: flex;
  align-items: center;
  gap: 14px;
  text-align: left;
}
.tx {
  flex: 1;
  display: grid;
  justify-items: start;
  gap: 10px;
  min-width: 0;
}
p {
  line-height: 1.3;
}
.whole {
  align-items: flex-start;
  gap: 4px;
}
.whole .tx {
  max-height: 42vh;
  overflow-y: auto;
}
.x {
  flex: none;
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
}
</style>
