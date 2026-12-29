<script setup lang="ts">
import { computed, onMounted, ref, shallowRef, watch } from 'vue';
import type { Trial } from '../../core/trial';
import { asExam, close, going, resultIn, sit, standing, titled } from '../../core/examiner';
import { passed } from '../../core/exam';
import { t } from '../../core/i18n';
import { back, go } from '../../core/nav';
import { profile, settings } from '../../core/state';
import { card, hired } from '../../core/teacher';
import type { Unit } from '../../core/teachers';
import { TO_PASS } from '../../core/trial';
import CertificateSheet from '../CertificateSheet.vue';
import Icon from '../Icon.vue';
import Seal from '../Seal.vue';
import Teacher from '../Teacher.vue';
/** The exam of playing of a year: its parts, what was drawn for each one, and how it goes. Each thing is played at the stand, and one comes back. */
const p = defineProps<{ of: Unit }>();
const now = computed<Trial | undefined>(() => going(p.of)),
  score = computed(() => standing(p.of)),
  old = computed(() => resultIn(p.of)),
  good = shallowRef<boolean>(),
  paper = ref(false),
  top = ref<HTMLElement>();
const hand = async () => {
  if (score.value?.whole) good.value = await close(p.of);
};
onMounted(hand);
watch(() => score.value?.whole, hand);
async function begin() {
  good.value = undefined;
  await sit(p.of);
  top.value?.scrollTo(0, 0);
}
const says = computed(() => {
  const n = profile.value?.name ?? '';
  if (score.value?.whole && good.value !== undefined)
    return good.value
      ? t('Passed, {0}! And what you have played is yours for ever.', n)
      : t('Not yet, and nothing is lost: now you know what to work on. We draw again whenever you like.');
  if (now.value) return t('One thing at a time, in the order you like. It can be on more than one day.');
  if (passed(old.value)) return t('You have passed it. You can take it again whenever you like.');
  return t(
    'The exam of the course is played. I draw what you play, I listen to you, and with {0} out of a hundred you pass.',
    TO_PASS,
  );
});
const play = (id: string) =>
  void go({ piece: id, stand: true, lesson: false, loop: null, suite: false, flowing: false });
</script>
<template>
  <div ref="top" class="screen">
    <div class="mid pl">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ titled(of) }}</h1>
      </header>
      <Teacher
        v-if="hired"
        :text="says"
        :size="128"
        :pose="good ? 'clap' : good === false ? 'mind' : 'hold'"
        stage
      />
      <p v-else class="lead">{{ says }}</p>
      <section v-if="score?.whole || (passed(old) && !now)" class="panel in">
        <Seal :grade="of.level" :state="(score?.whole ? good : passed(old)) ? 'passed' : 'tried'" />
        <strong class="num">{{ score?.whole ? score.total : old!.best }}<small>/100</small></strong>
        <span class="grow">{{
          (score?.whole ? good : true) ? t('Exam passed') : t('{0} are needed', TO_PASS)
        }}</span>
      </section>
      <section v-for="(x, i) in of.trial" :key="x.title" class="panel">
        <h2>
          {{ x.title
          }}<span class="num">{{
            score?.parts[i].got != null ? `${score.parts[i].got}/${x.marks}` : t('{0} marks', x.marks)
          }}</span>
        </h2>
        <p class="dim">{{ x.says }}</p>
        <template v-if="now">
          <button v-for="(id, k) in now.picks[i]" :key="id" class="row" @click="play(id)">
            <Icon :name="score!.parts[i].each[k] === null ? 'play' : 'check'" /><span class="grow"
              ><b>{{ card(id)?.title }}</b
              ><small v-if="x.once">{{ t('Never seen: it is read only once') }}</small
              ><small v-else-if="score!.parts[i].each[k] !== null">{{
                t('It counts the best of the first three times')
              }}</small></span
            ><Icon name="next" :size="20" />
          </button>
        </template>
      </section>
      <p v-if="!settings.ear" class="dim">
        {{
          t(
            'Without the microphone, you say how each thing went. With it, the marks are given by what is heard.',
          )
        }}
      </p>
      <div class="acts">
        <button v-if="!now || score?.whole" class="btn big" :class="good ? 'soft' : 'main'" @click="begin">
          {{ now || old ? t('Draw again') : t('Draw what I play') }}
        </button>
        <button v-if="passed(old)" class="btn big" :class="good ? 'main' : 'soft'" @click="paper = true">
          <Icon name="file" />{{ t('Your certificate') }}
        </button>
      </div>
    </div>
    <CertificateSheet v-if="paper" :of="{ exam: asExam(of) }" @close="paper = false" />
  </div>
</template>
<style scoped>
.pl {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-content: start;
}
header,
.in {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  flex: 1;
  font-size: clamp(22px, 4.5vw, 36px);
}
h2 {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 22px;
}
h2 .num {
  color: var(--gold);
  white-space: nowrap;
}
.panel {
  margin: 0;
}
.in {
  flex-wrap: wrap;
}
.in .grow {
  flex-basis: 100px;
}
.in .se {
  flex: none;
  width: 76px;
  height: 76px;
}
.in strong {
  font: 800 52px/1 var(--display);
}
.in small {
  font-size: 0.5em;
  color: var(--dim);
}
.row {
  width: 100%;
  min-height: 56px;
  text-align: left;
}
.row b,
.row small {
  display: block;
}
.row small {
  color: var(--dim);
}
.lead {
  font-size: 20px;
  line-height: 1.4;
  text-align: center;
  text-wrap: balance;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn {
  flex: 1 1 200px;
}
</style>
