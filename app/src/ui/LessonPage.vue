<script setup lang="ts">
import { computed, ref } from 'vue';
import { doingOf } from '../core/doing';
import { look, teacher, type Hands, type Page } from '../core/teachers';
import Doing from './Doing.vue';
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
const emit = defineEmits<{ done: [] }>();
const said = ref(''),
  well = ref(false),
  doing = computed(() => doingOf(p.page)),
  picture = computed(() =>
    p.page.picture && !p.head && teacher.value ? look(teacher.value.id, p.page.picture) : undefined,
  );
function say(text: string, good = false) {
  said.value = text;
  well.value = good;
}
</script>
<template>
  <section class="pg">
    <img v-if="picture" :src="picture" alt="" class="pic" />
    <Teacher
      :text="said || page.says"
      :size="page.picture || doing ? 96 : 128"
      :stage="!page.picture && !doing"
      :head="head ? (well ? 'arms' : n % 2 ? 'book' : 'baton') : undefined"
      :pose="well ? 'clap' : page.picture || doing ? undefined : n % 2 ? 'mind' : 'hold'"
    />
    <Doing v-if="doing" :page="page" :hands="hands" :ear="ear" @say="say" @done="emit('done')" />
  </section>
</template>
