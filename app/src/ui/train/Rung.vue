<script setup lang="ts">
import { computed, onMounted } from 'vue';
import { t } from '../../core/i18n';
import { rungs, type Ladder } from '../../core/ladder';
import { back, go } from '../../core/nav';
import { hired } from '../../core/teacher';
import { openBook, topic } from '../../core/theory';
import { climbOf, climbTo, practice, studyToday, worksAt } from '../../core/training';
import { scalesOf } from '../../core/studies';
import { drillCard } from '../../core/exercises';
import Icon from '../Icon.vue';
import Teacher from '../Teacher.vue';
import WorkRows from '../WorkRows.vue';
import Climbing from './Climbing.vue';
/** A rung: where it is explained, its pages, and what can be played on the instrument with what is learnt on it */
const p = defineProps<{ ladder: Ladder; rung: number }>();
onMounted(() => void openBook().catch(() => {}));
const x = computed(() => rungs(p.ladder)[p.rung - 1]),
  climb = computed(() => climbOf(p.ladder)),
  is = computed(() => (p.rung < climb.value.at ? 'over' : p.rung === climb.value.at ? 'now' : 'later')),
  about = computed(() => (x.value.topic ? topic(x.value.topic) : undefined)),
  works = computed(() => worksAt(p.ladder, p.rung)),
  scores = computed(() => worksAt(p.ladder, p.rung, 4, true).filter((c) => !c.moves)),
  scales = computed(() =>
    (p.ladder === 'reading' ? scalesOf(p.rung) : []).flatMap((id) => drillCard(id) ?? []),
  ),
  study = computed(() => drillCard(studyToday(p.ladder, p.rung))!);
const says = computed(() =>
  is.value === 'over'
    ? t('You know this one already. A page now and then, so as not to lose it, and works to play.')
    : is.value === 'now'
      ? t('You are here. A few whole pages every day: that does more than an hour on Sunday.')
      : t('You have not got here yet, but the door is open. If you know it already, go on from here.'),
);
const train = (leap = false) => void go(practice(p.ladder, p.rung, { leap }));
async function leap() {
  if (is.value === 'later') await climbTo(p.ladder, p.rung);
  train(true);
}
</script>
<template>
  <div class="screen">
    <div class="mid rg">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <div>
          <p class="kick">
            {{ ladder === 'rhythm' ? t('Rhythm') : t('Reading') }} · {{ t('Rung {0}', rung) }}
          </p>
          <h1>{{ t(x.title) }}</h1>
        </div>
      </header>
      <Teacher :text="says" :head="is === 'over' ? 'arms' : 'book'" :size="104" />
      <section class="panel">
        <h2>{{ t('First, with Maestro Tutti') }}</h2>
        <Climbing v-if="is === 'now'" :of="climb" />
        <div class="acts">
          <button class="btn main big" @click="train()"><Icon name="play" />{{ t('Practise') }}</button
          ><button v-if="is === 'now'" class="btn soft big" @click="leap">
            {{ t('I know it: test me') }}</button
          ><button v-else-if="is === 'later'" class="btn soft big" @click="climbTo(ladder, rung)">
            {{ t('Go on from here') }}</button
          ><button class="btn soft big" @click="go({ train: `${ladder}.${rung}.new` })">
            {{ t('What is new') }}
          </button>
        </div>
        <template v-if="scores.length">
          <h3>
            {{ ladder === 'rhythm' ? t('Whole works, on the drum') : t('Whole works, on the keyboard') }}
          </h3>
          <WorkRows :of="scores" :read="{ ladder, rung }" />
        </template>
        <button v-if="about" class="row" @click="go({ theory: `@${about.id}` })">
          <Icon name="class" :size="22" /><span class="grow"
            ><b>{{ about.title }}</b
            ><small>{{ t('The topic where it is explained') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
      </section>
      <section class="panel">
        <h2>{{ hired ? t('And then, with your instrument') : t('And then, with an instrument') }}</h2>
        <button class="row" @click="go({ piece: study.id })">
          <Icon name="music" :size="22" /><span class="grow"
            ><b>{{ t('The study of today') }}</b
            ><small>{{ t('Sixteen bars with what is new, another one each day') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <button v-for="c in scales" :key="c.id" class="row" @click="go({ piece: c.id })">
          <Icon name="music" :size="22" /><span class="grow"
            ><b>{{ c.title }}</b
            ><small>{{ t('To have the signature in your fingers') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <template v-if="works.length">
          <h3>{{ t('Works that you can play with this') }}</h3>
          <WorkRows :of="works" />
        </template>
      </section>
    </div>
  </div>
</template>
<style scoped>
.rg {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
.kick {
  color: var(--gold);
  font-weight: 600;
}
h1 {
  font-size: clamp(24px, 5vw, 36px);
  line-height: 1.12;
}
h2 {
  margin-bottom: 10px;
  font-size: 22px;
}
h3 {
  margin: 16px 0 4px;
  font-size: 18px;
  color: var(--dim);
}
.panel {
  margin: 0;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 14px 0 6px;
}
.acts .btn {
  flex: 1 1 auto;
  padding-block: 8px;
  white-space: normal;
  line-height: 1.15;
}
.row {
  width: 100%;
  min-height: 58px;
  text-align: left;
}
.row b,
.row small {
  display: block;
}
.row b {
  font-weight: 600;
}
.row small {
  color: var(--dim);
  font-size: 15px;
}
.row svg {
  flex: none;
}
</style>
