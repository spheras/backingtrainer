<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { single } from '../../core/fingers';
import { t } from '../../core/i18n';
import { Maker, Sure, type Order } from '../../core/maker';
import { Ribbon, type Bar } from '../../core/ribbon';
import type { Hands, Page } from '../../core/teachers';
import { stock } from '../../core/teacher';
import { climbOf } from '../../core/training';
import type { Hearing } from '../hearing';
import Reel from '../ribbon/Reel.vue';
import Wait from '../ribbon/Wait.vue';
import { reel } from '../ribbon/reel';
import { useTool } from '../tool';
import Icon from '../Icon.vue';
import Todo from './Todo.vue';
/** Practice that is made while it goes (core/maker.ts), for as long as somebody needs it: a rhythm on the drum, or notes, until so many bars have come out. */
const p = defineProps<{ of: NonNullable<Page['practise']>; hands?: Hands; ear: Hearing }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
/** What the teacher has asked for, with what this student has. If there is not enough yet, with what is there for everybody. */
function ordered(): Order {
  const { whose, ...o } = p.of;
  if (!whose) return o;
  if ((o.on ?? 'drum') === 'drum') return o.step || o.figures ? o : { ...o, step: climbOf('rhythm').at };
  const has = stock(),
    notes = [...new Set(whose === 'known' ? has.known : [...has[whose], ...has.known])].slice(0, 8);
  return {
    ...o,
    notes: notes.length > 1 ? notes : ['G4', 'A4', 'B4'],
    fresh: whose === 'known' ? has.new : has[whose],
  };
}
const tool = useTool(),
  keys = computed(() => single(tool.value.positions)),
  asked = p.of.on ?? (p.of.notes ? 'names' : 'drum'),
  /** one key is one note only on a keyboard: on the others, its name is said */ way =
    asked === 'keys' && !keys.value ? 'names' : asked,
  maker = new Maker(ordered()),
  make = () => new Ribbon(Math.random, 'steady', 1, { from: maker, calm: true }),
  sure = new Sure(p.of.goal ?? 8),
  got = ref(0),
  done = ref(false);
let slips = 0;
function told(l: Bar[]) {
  for (const b of l) {
    sure.tell(b.won!);
    if (b.won !== 'no') slips = 0;
    else if (++slips === 2 && way === 'drum')
      emit('say', t('No hurry: it goes a little slower now. Count aloud, and let that one come again.'));
  }
  got.value = sure.got;
  if (!sure.done || done.value) return;
  done.value = true;
  emit('say', t('That is it, you have it! Go on for as long as you like, or to the next thing.'), true);
  emit('done');
}
const drum = way === 'drum' ? reel(make, { over: told }) : undefined,
  notes = way === 'drum' ? undefined : make(),
  top = ref<HTMLElement>();
// On a phone, what has been read makes room for what is played
if (drum)
  watch(
    drum.is,
    (is) => is === 'count' && top.value?.scrollIntoView({ block: 'start', behavior: 'smooth' }),
    { flush: 'post' },
  );
</script>
<template>
  <div class="dg pr">
    <Todo
      :text="
        way === 'drum'
          ? t(
              'Strike the drum when each note gets to the mark. What does not come out comes again, until it does.',
            )
          : way === 'names'
            ? t('Say each note, and touch its name. The ribbon waits for you.')
            : way === 'keys'
              ? t('Touch each note on the drawing. The ribbon waits for you.')
              : t('Play each note on your instrument. The ribbon waits for you.')
      "
    />
    <div ref="top" class="how">
      <p
        class="bar"
        role="progressbar"
        :aria-valuenow="Math.floor(got)"
        aria-valuemin="0"
        :aria-valuemax="sure.goal"
        :aria-label="t('{0} of {1}', Math.floor(got), sure.goal)"
      >
        <i :style="{ width: `${(100 * got) / sure.goal}%` }" :class="{ done }" />
      </p>
      <button
        v-if="drum && (drum.is.value === 'on' || drum.is.value === 'count')"
        class="btn round soft"
        :aria-label="t('Pause')"
        @click="drum.pause"
      >
        <Icon name="pause" />
      </button>
    </div>
    <Reel v-if="drum" tight :of="drum" :flag="(b) => (b.run > 1 ? `×${b.run}` : '')" />
    <Wait
      v-else
      :of="notes!"
      :fifths="maker.key"
      :way="way as 'names'"
      :notes="maker.order.notes"
      :hands="hands"
      :ear="ear"
      @over="told([$event])"
      @say="(x, well) => emit('say', x, well)"
    />
  </div>
</template>
<style scoped>
.how {
  scroll-margin-top: 12px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.bar {
  flex: 1;
  height: 16px;
  margin: 0;
  overflow: hidden;
  border-radius: 8px;
  background: var(--card2);
}
.bar i {
  display: block;
  height: 100%;
  border-radius: 8px;
  background: var(--amber);
  transition: width 0.4s;
}
.bar .done {
  background: var(--teal);
}
</style>
