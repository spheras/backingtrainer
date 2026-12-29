<script setup lang="ts">
import { computed } from 'vue';
import { doingOf } from '../core/doing';
import type { Hands, Page } from '../core/teachers';
import type { Hearing } from './hearing';
import Both from './doing/Both.vue';
import Blow from './doing/Blow.vue';
import Clap from './doing/Clap.vue';
import Drill from './doing/Drill.vue';
import Find from './doing/Find.vue';
import FingerGame from './doing/FingerGame.vue';
import Lines from './doing/Lines.vue';
import Mend from './doing/Mend.vue';
import Mirror from './doing/Mirror.vue';
import Order from './doing/Order.vue';
import Practise from './doing/Practise.vue';
import Place from './doing/Place.vue';
import Quiz from './doing/Quiz.vue';
import Recap from './doing/Recap.vue';
import Score from './doing/Score.vue';
import Show from './doing/Show.vue';
import Sort from './doing/Sort.vue';
import Spot from './doing/Spot.vue';
import Staff from './doing/Staff.vue';
import Tell from './doing/Tell.vue';
import Tune from './doing/Tune.vue';
import Versus from './doing/Versus.vue';
import Work from './doing/Work.vue';
import Write from './doing/Write.vue';
/** What is done in a page of a lesson (docs/design/lessons.md). Each kind is a component of `doing`, which says when it is done and what the teacher
 *  has to say about it. A new kind is a file there, and its line here, in core/doing.ts and in tools/bt/library.py. */
const p = defineProps<{ page: Page; /** those of the lesson */ hands?: Hands; ear: Hearing }>();
const emit = defineEmits<{
  done: [];
  say: [text: string, well?: boolean];
  /** to the page of this name, to come back afterwards */ leap: [id: string];
}>();
const kind = computed(() => doingOf(p.page)),
  on = computed(() => p.page.hands ?? p.hands),
  is = {
    onDone: () => emit('done'),
    onSay: (text: string, well?: boolean) => emit('say', text, well),
  };
</script>
<template>
  <div class="doing">
    <Show v-if="kind === 'show'" :of="page.show!" :hands="on" />
    <FingerGame v-else-if="kind === 'finger'" :of="page.finger!" v-bind="is" />
    <Find v-else-if="kind === 'find'" :of="page.find!" :hands="on" v-bind="is" />
    <Tune v-else-if="kind === 'tune'" :of="page.tune!" :hands="on" :ear="ear" v-bind="is" />
    <Blow v-else-if="kind === 'blow'" :of="page.blow!" :ear="ear" v-bind="is" />
    <Clap v-else-if="kind === 'clap'" :of="page.clap!" v-bind="is" />
    <Quiz v-else-if="kind === 'ask'" :of="page.ask!" v-bind="is" />
    <Order v-else-if="kind === 'order'" :of="page.order!" v-bind="is" />
    <Mirror v-else-if="kind === 'check'" :of="page.check!" v-bind="is" />
    <Staff v-else-if="kind === 'staff'" :of="page.staff!" @done="emit('done')" />
    <Place v-else-if="kind === 'place'" :of="page.place!" :hands="on" v-bind="is" />
    <Drill v-else-if="kind === 'drill'" :of="page.drill!" v-bind="is" />
    <Tell v-else-if="kind === 'tell'" :of="page.tell!" v-bind="is" />
    <Mend v-else-if="kind === 'mend'" :of="page.mend!" v-bind="is" />
    <Score v-else-if="kind === 'score'" :of="page.score!" :hands="on" v-bind="is" />
    <Work v-else-if="kind === 'work'" :of="page.work!" v-bind="is" />
    <Versus v-else-if="kind === 'versus'" :of="page.versus!" v-bind="is" />
    <Sort v-else-if="kind === 'sort'" :of="page.sort!" v-bind="is" />
    <Write v-else-if="kind === 'write'" :of="page.write!" :hands="on" :ear="ear" v-bind="is" />
    <Practise v-else-if="kind === 'practise'" :of="page.practise!" :hands="on" :ear="ear" v-bind="is" />
    <Spot v-else-if="kind === 'spot'" :of="page.spot!" v-bind="is" />
    <Lines v-else-if="kind === 'lines'" :of="page.lines!" v-bind="is" />
    <Both v-else-if="kind === 'both'" :of="page.both!" v-bind="is" />
    <Recap v-else-if="kind === 'recap'" :of="page.recap!" v-bind="is" @leap="emit('leap', $event)" />
  </div>
</template>
<style>
.doing .dg {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}
.doing .mid1 {
  justify-self: center;
}
.doing .asked {
  display: grid;
  place-items: center;
  min-height: 56px;
  font: 800 clamp(48px, 12vmin, 76px)/1 var(--display);
  color: var(--gold);
}
.doing .top1 {
  display: grid;
  gap: 12px;
}
.doing .asked svg {
  height: 124px;
  color: var(--ink);
}
.doing .ws {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
}
.doing .ws span {
  min-width: 40px;
  padding: 7px 8px;
  border-radius: 13px;
  background: var(--card2);
  text-align: center;
  font: 700 19px/1.1 var(--display);
  transition: background-color 0.12s;
}
.doing .ws .ok {
  background: var(--teal);
  color: #082019;
}
.doing .ws .now {
  background: var(--amber);
  color: var(--on);
}
.doing .ws .no {
  background: var(--card2);
  color: var(--flame);
}
.doing .acts {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 10px;
}
.doing .er {
  color: #ffc4b3;
}
.doing .ls1 {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 48px;
  font-weight: 600;
}
.doing .bd > svg {
  max-height: 54vh;
}
.doing .tu .bd:not(.tall) > svg {
  max-height: 37vh;
}
.doing .bd.tall > svg {
  width: auto;
  height: min(56vh, 560px);
  max-width: 100%;
  margin-inline: auto;
}
.doing .bd.tall.real > svg {
  height: var(--h);
}
.doing .dg:has(.top1) .bd.real:not(.tall) {
  --h: 31vh;
}
.doing .tu .bd.real:not(.tall) {
  --h: 24vh;
}
@media (max-height: 899px) {
  .doing .tu .bd.real:not(.tall) .gr {
    display: none;
  }
}
/* On a phone, all of it in one look: how many go, beside what is asked for */
@media (max-width: 520px) {
  .doing .dg {
    gap: 12px;
  }
  .doing .top1:has(.asked) {
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
  }
  .doing .asked svg {
    height: 96px;
  }
  .doing .bd.tall > svg {
    width: 100%;
    height: auto;
    max-height: 46vh;
  }
  .doing .tu .bd.tall > svg {
    max-height: 40vh;
  }
  .doing .bd.tall.real > svg {
    width: auto;
    max-width: 40vw;
    max-height: none;
  }
  .doing .tu .bd.tall.real {
    --h: 34vh;
  }
  /* Where there is something to do on a wide instrument, there is no room for the hands: they were seen in the page before */
  .doing .tu .bd.real:not(.tall) .gr,
  .doing .dg:has(.top1) .bd.real:not(.tall) .gr {
    display: none;
  }
  .doing .pp svg {
    max-height: 32vh;
  }
}
/* A tall instrument beside its music, and not under it */
@media (min-width: 900px) {
  .doing .tu:has(> .bd.tall) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    align-content: center;
  }
  .doing .tu > .bd.tall {
    grid-area: 1 / 2 / span 5;
    align-self: center;
  }
}
.kids .doing .er {
  color: #b3371a;
}
</style>
