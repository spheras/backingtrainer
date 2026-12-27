<script setup lang="ts">
import { computed, ref } from 'vue';
import { figure, PASSED, TOP } from '../../core/audition';
import { GRADES, honours, passed, whole } from '../../core/exam';
import { courseTitle, proved } from '../../core/theory';
import { all, idOf, ofGrade, played, resultOf, results, subjects, theirs, won } from '../../core/honours';
import { dated } from '../../core/coach';
import { plural, t } from '../../core/i18n';
import { height } from '../../core/medals';
import { go } from '../../core/nav';
import { instrument } from '../../core/teachers';
import CertificateSheet from '../CertificateSheet.vue';
import Icon from '../Icon.vue';
import Seal from '../Seal.vue';
/** What has been won: the medals, each with its next step, and the certificates of the exams */
const medals = computed(() =>
  all.value
    .map((m) => ({ ...m, ...height(m, won.value) }))
    .map((m) => ({
      ...m,
      metal:
        m.at < 0
          ? ''
          : m.next === undefined
            ? 'top'
            : ['bronze', 'silver', 'gold', 'gold'][Math.min(3, m.at)],
      left: m.next ? Math.min(1, m.have / m.next) : 1,
      on: m.step ? won.value[`${m.id}.${m.step}`] : undefined,
    }))
    .sort((a, b) => +(b.at >= 0) - +(a.at >= 0)),
);
const papers = computed(() =>
  GRADES.flatMap((g) => {
    const l = subjects.value.filter((s) => passed(resultOf(idOf(s, g)))).map((s) => ofGrade(s, g));
    return l.length
      ? [
          {
            grade: g,
            list: l,
            all: whole(results.value, g, subjects.value.some((s) => s.own) ? instrument.value.id : undefined),
          },
        ]
      : [];
  }),
);
const others = computed(() => theirs.value.filter((x) => passed(resultOf(x.id)))),
  works = computed(() => played.value.filter((x) => x.mark >= PASSED));
const paper = ref<InstanceType<typeof CertificateSheet>['$props']['of']>();
</script>
<template>
  <div class="aw">
    <section>
      <h2>{{ t('Medals') }}</h2>
      <ul>
        <li v-for="m in medals" :key="m.id" class="panel" :class="{ none: m.at < 0 }">
          <span class="md" :class="m.metal"
            ><i><Icon :name="m.icon" :size="30" /></i
          ></span>
          <span class="grow"
            ><b>{{ t(m.title) }}</b
            ><span>{{ plural(m.step ?? m.next ?? 0, m.says[0], m.says[1]) }}</span
            ><small v-if="m.next" class="num">
              <i class="ln"><i :style="{ transform: `scaleX(${m.left})` }" /></i
              >{{ t('{0} of {1}', m.have, m.next) }}</small
            ><small v-else>{{ m.on ? dated(m.on) : '' }}</small></span
          >
        </li>
      </ul>
    </section>
    <section>
      <h2>{{ t('Certificates') }}</h2>
      <div v-if="GRADES.some(proved)" class="panel pa">
        <button v-for="g in GRADES.filter(proved)" :key="g" class="row" @click="paper = { course: g }">
          <Seal :grade="g" state="honours" /><span class="grow"
            ><b>{{ courseTitle(g) }}</b
            ><small>{{ t('Reading and theory') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
      </div>
      <div v-for="x in papers" :key="x.grade" class="panel pa">
        <button v-if="x.all" class="row dip" @click="paper = { grade: x.grade }">
          <Seal :grade="x.grade" state="honours" /><span class="grow"
            ><b>{{ t('Diploma of grade {0}', x.grade) }}</b
            ><small>{{ t('All its exams passed') }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <button v-for="e in x.list" :key="e.id" class="row" @click="paper = { exam: e }">
          <Seal :grade="x.grade" :state="honours(resultOf(e.id)) ? 'honours' : 'passed'" /><span class="grow"
            ><b>{{ t(e.subject!.name) }}</b
            ><small>{{ dated(resultOf(e.id)!.at!, true) }}</small></span
          ><Icon name="next" :size="20" />
        </button>
      </div>
      <div v-if="others.length || works.length" class="panel pa">
        <button v-for="e in others" :key="e.id" class="row" @click="paper = { exam: e }">
          <Seal :grade="e.grade ?? ''" :state="honours(resultOf(e.id)) ? 'honours' : 'passed'" /><span
            class="grow"
            ><b>{{ e.title }}</b
            ><small>{{ dated(resultOf(e.id)!.at!, true) }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <button v-for="w in works" :key="w.piece" class="row" @click="paper = { work: w }">
          <Seal :grade="Math.floor(w.mark)" :state="w.mark >= TOP ? 'honours' : 'passed'" /><span class="grow"
            ><b>{{ w.title }}</b
            ><small>{{ t('{0} out of 10', figure(w.mark)) }} · {{ dated(w.at) }}</small></span
          ><Icon name="next" :size="20" />
        </button>
      </div>
      <div class="panel pa">
        <p v-if="!papers.length && !works.length" class="dim">
          {{ t('Each exam you pass gives you a certificate with your name, to save or to print.') }}
        </p>
        <button class="btn main" @click="go({ exam: '', prizes: false })">
          <Icon name="pencil" />{{ t('Take an exam') }}
        </button>
      </div>
    </section>
    <CertificateSheet v-if="paper" :of="paper" @close="paper = undefined" />
  </div>
</template>
<style scoped>
.aw {
  display: grid;
  gap: 28px;
}
h2 {
  font-size: 24px;
  margin-bottom: 12px;
}
ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr));
  gap: 12px;
}
li {
  display: flex;
  align-items: center;
  gap: 16px;
  margin: 0;
  padding: 16px 18px;
}
li .grow > * {
  display: block;
}
li b {
  font: 700 19px/1.25 var(--display);
}
small {
  color: var(--dim);
  font-size: 14px;
}
.ln {
  display: block;
  height: 5px;
  margin: 8px 0 4px;
  border-radius: 3px;
  overflow: hidden;
  background: rgb(var(--ink-rgb) / 14%);
}
.ln i {
  display: block;
  height: 100%;
  background: var(--amber);
  transform-origin: 0 0;
}
.md {
  position: relative;
  flex: none;
  display: grid;
  place-items: center;
  width: 68px;
  height: 84px;
  padding-top: 16px;
  background: linear-gradient(90deg, #0000 24px, #b6402266 24px 34px, #1f8a7a66 34px 44px, #0000 44px) 0 0 /
    68px 26px no-repeat;
}
.md i {
  display: grid;
  place-items: center;
  width: 62px;
  height: 62px;
  border-radius: 50%;
  box-shadow: inset 0 0 0 2px currentColor;
  color: var(--dim);
  opacity: 0.6;
}
.bronze,
.silver,
.gold,
.top {
  background-image: linear-gradient(90deg, #0000 24px, #d1512f 24px 34px, #2aa08d 34px 44px, #0000 44px);
}
.bronze i,
.silver i,
.gold i,
.top i {
  opacity: 1;
  color: #2b1a05;
  box-shadow:
    inset 0 0 0 3px #fff6,
    0 3px 8px #0004;
}
.bronze i {
  background: linear-gradient(135deg, #e9a977, #a8622d);
}
.silver i {
  background: linear-gradient(135deg, #f4f6f7, #98a5ac);
}
.gold i {
  background: linear-gradient(135deg, #ffe08a, #c78f22);
}
.top i {
  background: linear-gradient(135deg, #fff2c0, #f0b93a 45%, #ff9d6b);
}
.none b {
  color: var(--dim);
}
.pa {
  margin: 0 0 12px;
}
.pa .row {
  width: 100%;
  min-height: 72px;
  text-align: left;
}
.pa .row b,
.pa .row small {
  display: block;
}
.pa .se {
  width: 50px;
  height: 50px;
}
.pa p {
  margin-bottom: 14px;
}
</style>
