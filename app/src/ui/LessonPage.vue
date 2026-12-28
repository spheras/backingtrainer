<script setup lang="ts">
import { computed, ref } from 'vue';
import { doingOf } from '../core/doing';
import { look, teacher, type Hands, type Page } from '../core/teachers';
import Doing from './Doing.vue';
import Icon from './Icon.vue';
import type { Hearing } from './hearing';
import Teacher from './Teacher.vue';
/** A page of a lesson: what is said, and what is done in it. What comes of it is said by the same person. */
const p = defineProps<{
  page: Page;
  /** which one it is: the gesture changes from one to the next */ n: number;
  hands?: Hands;
  ear: Hearing;
  /** it is the head of the academy who gives it */ head?: boolean;
}>();
const emit = defineEmits<{ done: []; leap: [id: string] }>();
const root = ref<HTMLElement>(),
  said = ref(''),
  well = ref(false),
  doing = computed(() => doingOf(p.page)),
  picture = computed(() =>
    p.page.picture && !p.head && teacher.value ? look(teacher.value.id, p.page.picture) : undefined,
  );
function say(text: string, good = false) {
  said.value = text;
  well.value = good;
  // What is said has to be read: on a phone, the one who says it may have been left above
  const te = root.value?.querySelector('.te');
  if (text && te && te.getBoundingClientRect().top < -8)
    root.value!.scrollIntoView({ block: 'start', behavior: 'smooth' });
}
/** What to do when it does not come out: the teacher says it, and has to be seen */
function rescue(text: string) {
  say(text);
  root.value?.scrollIntoView({ block: 'start', behavior: 'smooth' });
}
</script>
<template>
  <section ref="root" class="pg">
    <img v-if="picture" :src="picture" alt="" class="pic" />
    <Teacher
      :text="said || page.says"
      :size="page.picture || doing ? 96 : 128"
      :stage="!page.picture && !doing"
      :head="head ? (well ? 'arms' : n % 2 ? 'book' : 'baton') : undefined"
      :pose="well ? 'clap' : page.picture || doing ? undefined : n % 2 ? 'mind' : 'hold'"
    />
    <Doing
      v-if="doing"
      :page="page"
      :hands="hands"
      :ear="ear"
      @say="say"
      @done="emit('done')"
      @leap="emit('leap', $event)"
    />
    <div v-if="page.help" class="help">
      <button v-for="h in page.help" :key="h.if" class="btn soft" @click="rescue(h.do)">
        <Icon name="help" /> {{ h.if }}
      </button>
    </div>
  </section>
</template>
<style scoped>
.help {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}
.help .btn {
  height: auto;
  min-height: 48px;
  white-space: normal;
}
</style>
