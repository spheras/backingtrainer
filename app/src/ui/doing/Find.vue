<script setup lang="ts">
import { computed, onBeforeUnmount, reactive, ref } from 'vue';
import { NOTES } from '../../audio/pitch';
import { Search, type Goal } from '../../core/doing';
import { single } from '../../core/fingers';
import { t, tone } from '../../core/i18n';
import { finger } from '../../core/notes';
import { nameOf, parse } from '../../core/snippet';
import type { Hands, Page } from '../../core/teachers';
import Board from '../Board.vue';
import StaffNote from '../StaffNote.vue';
import Count from './Count.vue';
import Todo from './Todo.vue';
import { nearHands } from './near';
import { placesOf, useTool } from '../tool';
import { tones } from '../tones';
/** To be touched on the drawing of the instrument, and it sounds. Where each note has several fingers, all of them go to their place. */
const p = defineProps<{
  of: NonNullable<Page['find']>;
  hands?: Hands;
  /** the note is read, and not said */ read?: boolean;
}>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const tool = useTool(),
  play = tones(),
  up = computed(() => tool.value.instrument.transpose ?? 0),
  name = (m: number) => {
    // As it is written there: a D sharp is not an E flat
    const said = p.of.names?.[p.of.notes?.indexOf(m) ?? -1];
    return tone(said ? nameOf(parse(said + '4')) : NOTES[(m + up.value) % 12]);
  };
const goals: Goal[] = p.of.notes
    ? p.of.notes.map((midi) => {
        const x = placesOf(tool.value, midi)[0];
        return { midi, parts: x?.press ?? [], half: x?.half ?? [] };
      })
    : (p.of.parts ?? []).map((x) => ({ parts: [x], half: [] })),
  s = reactive(new Search(goals, !!p.of.any, single(tool.value.positions), tool.value.positions));
const /** the one that has just come out */ won = ref<Goal>(),
  no = ref<string[]>([]),
  told = ref(false),
  lit = computed(() => (won.value || (p.of.hidden && !told.value) ? [] : s.lit)),
  press = computed(() =>
    won.value ? won.value.parts : [...s.held.press, ...(s.any ? s.got.flatMap((i) => s.goals[i].parts) : [])],
  ),
  half = computed(() => won.value?.half ?? s.held.half),
  names = computed(() =>
    s.keys
      ? Object.fromEntries(
          s.got.flatMap((i) => (s.goals[i].midi ? [[s.goals[i].parts[0], name(s.goals[i].midi!)]] : [])),
        )
      : {},
  ),
  near = computed(() =>
    nearHands(
      p.hands,
      goals.flatMap((g) => g.parts),
    ),
  );
let wait = 0;
onBeforeUnmount(() => clearTimeout(wait));
function tap(id: string) {
  if (won.value) return;
  const goal = s.now,
    { ok, sound, more } = s.tap(id);
  if (sound !== undefined) void play.touch(sound);
  if (ok === null) {
    no.value = [];
    if (more) emit('say', t('That one is only half covered. Touch it once more.'));
    return;
  }
  if (!ok) {
    no.value = [id];
    told.value = true;
    emit(
      'say',
      goal?.midi === undefined || s.any || p.of.secret
        ? t('Nearly! Look again.')
        : sound === undefined
          ? t('That finger does not go there. Look at the ones that are lit.')
          : t('That is {0}. Look for {1}.', name(sound), name(goal.midi)),
    );
    return;
  }
  no.value = [];
  won.value = s.goals[s.got[s.got.length - 1]];
  emit('say', t('That is it!'), true);
  wait = window.setTimeout(
    () => {
      won.value = undefined;
      told.value = false;
      s.held = { press: [], half: [] };
      if (s.done) emit('done');
      else emit('say', '');
    },
    s.done ? 700 : s.keys ? 550 : 1100,
  );
}
</script>
<template>
  <div class="dg">
    <Todo
      :text="
        s.any
          ? t('Look for all of them on the drawing, in any order, and touch them.')
          : of.hidden
            ? t('Look for it on the drawing and touch it. Nothing lights up unless you go wrong.')
            : s.keys && !hands
              ? t('Touch what lights up on the drawing, and it sounds.')
              : t(
                  'Touch what lights up on the drawing. Then do the same with your fingers on the instrument.',
                )
      "
    />
    <div class="top1">
      <Count :at="s.got.length" :of="goals.length" />
      <div v-if="s.now?.midi !== undefined && !s.any && !of.secret" class="asked">
        <StaffNote v-if="read" :midi="s.now.midi + up" /><b v-else>{{ name(s.now.midi) }}</b>
      </div>
    </div>
    <Board
      :press="press"
      :half="half"
      :hands="hands ?? (s.keys ? undefined : true)"
      :lit="lit"
      :no="no"
      :near="near"
      :names="names"
      :call="finger"
      touch
      @tap="tap"
    />
  </div>
</template>
