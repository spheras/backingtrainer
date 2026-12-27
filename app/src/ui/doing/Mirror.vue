<script setup lang="ts">
import { ref } from 'vue';
import { t } from '../../core/i18n';
import Icon from '../Icon.vue';
/** What to look at in oneself, with the instrument in the hands or in front of a mirror. The app cannot see it, so it does not ask to be told: nothing
 *  is ticked, and whoever has looked goes on. */
defineProps<{ of: string[] }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const seen = ref(false);
function go() {
  seen.value = true;
  emit('done');
}
</script>
<template>
  <div class="dg">
    <section class="mi">
      <h3><Icon name="eye" :size="26" />{{ t('Look at this') }}</h3>
      <ul>
        <li v-for="x in of" :key="x">{{ x }}</li>
      </ul>
    </section>
    <button class="btn soft mid1" :disabled="seen" @click="go">
      <Icon v-if="seen" name="check" />{{ t('I have looked') }}
    </button>
  </div>
</template>
<style scoped>
.mi {
  padding: 18px 20px 20px;
  border-radius: 24px;
  background: var(--card);
}
h3 {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--gold);
  font-size: 20px;
}
ul {
  display: grid;
  gap: 12px;
  margin: 14px 0 0;
  padding-left: 22px;
}
li {
  font-size: 19px;
  font-weight: 600;
  line-height: 1.35;
}
li::marker {
  color: var(--gold);
}
</style>
