<script setup lang="ts">
import { plural, t } from '../core/i18n';
import { computed, ref, watch } from 'vue';
import type { PieceCard, PieceInfo, Rating, Session } from '../core/types';
import type { Report } from '../audio/judge';
import { lean, ratingFor, tuned } from '../core/verdict';
import { RATINGS, hardest, nextRate, starsFor } from '../core/practice';
import { kids, rate as saveRating, settings, stateOf, aloud } from '../core/state';
import { start, type Item } from '../core/agenda';
import { swap } from '../core/nav';
import { command, news, order, remark, SIGNS, teaching, verdict } from '../core/teacher';
import { phrase, teacher } from '../core/teachers';
import { say } from '../core/speech';
import Stars from '../ui/Stars.vue';
import Face from '../ui/Face.vue';
import Teacher from '../ui/Teacher.vue';
import Icon from '../ui/Icon.vue';
import { friend } from '../core/friends';
import { figure, markIn, said as word, SLOWEST, TOP, PASSED } from '../core/audition';
import { isDrill } from '../core/drills';
import MarkBars from '../ui/MarkBars.vue';
const p = defineProps<{
  session: Session;
  info: PieceInfo;
  next: PieceCard | null;
  report: Report | null;
  thinking: boolean;
  /** what was played can be listened to */ kept: boolean;
  /** and saved to a file */ taken?: boolean;
  /** the last movement of a work played whole */ suite?: boolean;
  /** what comes next in the class, if this was part of it; null if it was the last thing */ lesson?: Item | null;
}>();
const emit = defineEmits<{
  rated: [r: Rating];
  /** it was played, although it was not heard */ played: [];
  /** it was only listened to */ listened: [];
  again: [rate?: number, passage?: [number, number]];
  leave: [];
  look: [];
  listen: [];
  save: [];
}>();
const pct = computed(() => Math.round(p.session.rate * 100)),
  stars = computed(() => starsFor(p.session)),
  mine = ref<Rating | null>(p.session.rating ?? null),
  yes = ref(false),
  /** what is done less often is behind a button: they were so many that nobody found the way back to the score */ more =
    ref(false),
  /** the microphone was on, and nothing says that anybody played */ silent = computed(
    () => !!p.report?.nobody && !yes.value && !mine.value,
  );
const hard = computed(() => hardest(stateOf(p.info.id).heat, p.info.bars)),
  after = computed(() => (mine.value ? nextRate(p.session.rate, mine.value) : p.session.rate));
/** To a child in class: something good, whatever happened */
const cheer = computed(() => phrase((['kidWell', 'kidWell', 'kidGreat', 'kidBravo'] as const)[stars.value]));
const tip = computed(() =>
  stars.value === 1
    ? t('Play at normal speed to win another star.')
    : stars.value === 2
      ? t('Turn off the guide flute and win the third.')
      : t('You and the band, with no help!'),
);
const heard = computed(() => (p.report && !p.report.deaf ? p.report : null)),
  pc = computed(() => Math.floor((heard.value?.accuracy ?? 0) * 100));
const bits = computed(() => {
  const r = heard.value;
  return r
    ? [
        r.wrong && plural(r.wrong, 'wrong note', 'wrong notes'),
        r.missing && plural(r.missing, 'missing', 'missing'),
        r.doubt && plural(r.doubt, 'I could not hear well', 'I could not hear well'),
      ]
        .filter(Boolean)
        .join(' · ')
    : '';
});
watch(
  heard,
  (r) => {
    if (r) mine.value = ratingFor(r.accuracy);
  },
  { immediate: true },
);
/** The mark, as in an exam; or what was in the way of having one */
const work = computed(() => !isDrill(p.info.id)),
  mark = computed(() => (heard.value && work.value ? markIn(p.session) : null)),
  almost = computed(() =>
    !heard.value || !work.value || mark.value
      ? ''
      : p.session.solo
        ? t('With the guide off, this would get a mark.')
        : p.session.rate < SLOWEST - 1e-6
          ? t('From {0}% of its speed on, it gets a mark.', Math.round(SLOWEST * 100))
          : '',
  );
function choose(r: Rating) {
  mine.value = r;
  emit('rated', r);
  void saveRating({ ...p.session, rating: r });
}
/** In class the teacher decides what comes now, and that is the large button. The rest can still be done. */
const said = computed(() =>
  teaching.value && p.lesson !== undefined && mine.value
    ? verdict({ ...p.session, rating: mine.value }, p.info.bars)
    : null,
);
function obey() {
  const o = said.value!;
  if (o.do === 'on') {
    if (p.lesson) void start(p.lesson, true);
    else emit('leave');
  } else if (o.do === 'bars') emit('again', o.rate, o.bars);
  else emit('again', o.rate);
}
/** The teacher asks for the same that the plain button does */
const same = computed(() => said.value?.do === 'again' && Math.abs(said.value.rate - p.session.rate) < 0.005),
  /** another speed, unless it is the one that the teacher asks for */ other = computed(
    () =>
      Math.abs(after.value - p.session.rate) >= 0.005 &&
      !(said.value?.do === 'again' && Math.abs(said.value.rate - after.value) < 0.005),
  ),
  bars = computed(() => !!hard.value && mine.value !== 'clean' && said.value?.do !== 'bars'),
  /** an exercise leads to the next one; from a piece, one goes on to another less often */ onward = computed(
    () => !p.lesson && !!p.next && mine.value === 'clean' && p.lesson === undefined,
  ),
  extras = computed(() => other.value || bars.value || p.kept || !!p.taken || (onward.value && work.value));
/** What the teacher makes of it, or what the app says without one */
const advice = computed(() =>
  !mine.value
    ? ''
    : said.value
      ? order(said.value, mine.value)
      : teaching.value
        ? remark({ ...p.session, rating: mine.value }, !!heard.value)
        : mine.value === 'clean'
          ? after.value > p.session.rate
            ? t('You have it at this speed. Try a little faster.')
            : t('You have mastered it.')
          : mine.value === 'lost'
            ? t('Slow down a little and let the notes come by themselves.')
            : t('Once more at the same speed is usually enough.'),
);
/** What used to resist in this piece, and today came out */
const won = computed(() =>
  teaching.value && !kids.value && mine.value && mine.value !== 'lost' ? news(p.info.id) : '',
);
watch(
  advice,
  (x) => teaching.value && !kids.value && say(`${won.value} ${x}`.trim(), aloud.value, teacher.value?.voice),
  {
    immediate: true,
  },
);
function follow() {
  void swap({ piece: p.next!.id, stand: false, loop: null, suite: false, flowing: false }, 1);
}
</script>
<template>
  <div class="res" role="dialog" aria-modal="true" :aria-label="t('End of the piece')">
    <div class="box">
      <button
        v-if="!(kids && teaching && lesson !== undefined)"
        class="x"
        :aria-label="t('Back to the score')"
        @click="emit('look')"
      >
        <Icon name="close" />
      </button>
      <template v-if="kids && teaching && lesson !== undefined">
        <Stars :n="stars" :size="72" pop />
        <Teacher class="kt" :text="cheer" pose="clap" stage />
        <div class="acts">
          <button class="btn main big" @click="emit('leave')">
            <Icon name="next" :size="28" />{{ t('Go on') }}</button
          ><button class="btn big soft" @click="emit('again')">{{ t('Again') }}</button>
        </div></template
      >
      <template v-else-if="kids"
        ><img class="fr" :src="friend(info.id)" alt="" width="150" height="150" /><Stars
          :n="stars"
          :size="72"
          pop
        />
        <h2>{{ ['', t('Well done!'), t('Great!'), t('Bravo!')][stars] }}</h2>
        <p v-if="heard && heard.accuracy > 0.5">{{ t('I heard {0} notes in place.', heard.ok) }}</p>
        <p>{{ tip }}</p>
        <div class="acts">
          <button class="btn main big" @click="emit('again')">
            <Icon name="play" :size="28" />{{ t('Again') }}</button
          ><button v-if="next" class="btn big soft" @click="follow">{{ t('Next') }}</button
          ><button class="btn big soft" @click="emit('leave')">{{ t('Leave') }}</button>
        </div></template
      >
      <template v-else>
        <template v-if="heard"
          ><p class="pc num">{{ pc }} %</p>
          <h2>{{ t('of the notes, at {0}% speed', pct) }}</h2>
          <div v-if="mark" class="mk" :class="{ ok: mark.mark >= PASSED, top: mark.mark >= TOP }">
            <p>
              <span>{{ t('Your mark') }}</span><b class="num">{{ figure(mark.mark) }}</b
              ><span>{{ t(word(mark.mark)) }}</span>
            </p>
            <MarkBars :of="mark" />
          </div>
          <p v-else-if="almost" class="dim">{{ almost }}</p>
          <p v-if="bits" class="dim">{{ bits }}</p>
          <p v-if="lean(heard) || tuned(heard, settings.a4)" class="dim">
            {{ lean(heard) }} {{ tuned(heard, settings.a4) }}
          </p></template
        >
        <h2 v-else>
          {{ suite ? t('The whole work, from beginning to end') : t('From beginning to end, at {0}%', pct) }}
        </h2>
        <p v-if="!heard && settings.ear && session.solo" class="dim">
          {{ t('With the guide sounding I did not listen to you. Without it, I will tell you how it went.') }}
        </p>
        <div v-if="thinking" class="th" role="status">
          <Face v-if="teaching" class="fc" :size="112" mood="think" />
          <i />
          <p>{{ t('Going over what you played…') }}</p>
        </div>
        <template v-else-if="silent"
          ><p>{{ t('I have not heard you play, so I do not write it down.') }}</p>
          <div class="acts">
            <button
              class="btn soft"
              @click="
                yes = true;
                emit('played');
              "
            >
              {{ t('I did play it') }}</button><button class="btn soft" @click="emit('listened')">
              {{ t('I was only listening') }}
            </button>
          </div></template
        >
        <template v-else-if="!mine"
          ><p v-if="report?.deaf" class="dim">
            {{
              report.nobody
                ? t('For next time: get closer to the microphone and turn down what sounds.')
                : t(
                    'I could not hear you well this time. Try headphones, or get closer to the microphone and turn the band down.',
                  )
            }}
          </p>
          <div v-if="teaching" class="tch">
            <Face :size="112" mood="listen" />
            <p>{{ t('And how did it go? Be honest: it is for you.') }}</p>
          </div>
          <p v-else class="dim">{{ t('How did it go?') }}</p>
          <div class="acts">
            <button v-for="(name, r) in RATINGS" :key="r" class="btn soft" @click="choose(r as Rating)">
              {{ t(name) }}
            </button>
          </div>
          <button v-if="!yes" class="btn quiet" @click="emit('listened')">
            {{ t('I was only listening') }}
          </button></template
        >
        <template v-else
          ><div v-if="teaching" class="tch">
            <Face
              :size="112"
              :pose="mine === 'clean' && said?.do !== 'again' ? 'clap' : undefined"
              :mood="mine === 'clean' ? 'happy' : mine === 'lost' ? 'serious' : 'proud'"
            />
            <div>
              <p v-if="won" class="won">{{ won }}</p>
              <p>{{ advice }}</p>
            </div>
          </div>
          <p v-else class="dim">{{ advice }}</p>
          <div class="acts col">
            <button v-if="said" class="btn main" @click="obey">
              <Icon :name="SIGNS[said.do]" />{{ command(said, lesson) }}
            </button>
            <button v-if="!same" class="btn" :class="said ? 'soft' : 'main'" @click="emit('again')">
              <Icon name="play" />{{ t('Again') }}
            </button>
            <button class="btn soft" @click="emit('look')">
              <Icon name="copies" />{{
                heard && heard.wrong + heard.missing
                  ? t('See the slips on the score')
                  : t('Back to the score')
              }}
            </button>
            <button v-if="onward && !work" class="btn soft" @click="follow">
              {{ t('Next: {0}', next!.title) }}
            </button>
            <button v-if="extras" class="btn quiet" :aria-expanded="more" @click="more = !more">
              {{ more ? t('Less') : t('More options') }}
            </button>
            <template v-if="more">
              <button v-if="other" class="btn soft" @click="emit('again', after)">
                <Icon name="play" />{{ t('Again at {0}%', Math.round(after * 100)) }}
              </button>
              <button v-if="bars" class="btn soft" @click="emit('again', undefined, hard!)">
                <Icon name="loop" />{{ t('Repeat bars {0}–{1}', hard![0] + 1, hard![1] + 1) }}
              </button>
              <button v-if="kept" class="btn soft" @click="emit('listen')">
                <Icon name="ear" />{{ t('Listen to myself') }}
              </button>
              <button v-if="taken" class="btn soft" @click="emit('save')">
                <Icon name="download" />{{ t('Save the recording') }}
              </button>
              <button v-if="onward && work" class="btn soft" @click="follow">
                {{ t('Next: {0}', next!.title) }}
              </button>
            </template>
          </div></template
        >
        <button v-if="kept && !mine" class="btn soft" @click="emit('listen')">
          <Icon name="ear" />{{ t('Listen to myself') }}
        </button>
        <button v-if="taken && !mine" class="btn soft" @click="emit('save')">
          <Icon name="download" />{{ t('Save the recording') }}
        </button>
        <button v-if="lesson && said && said.do !== 'on'" class="btn quiet" @click="start(lesson, true)">
          {{ t('Go on with the class: {0}', lesson.title) }}
        </button>
        <button v-else class="btn quiet" @click="emit('leave')">
          {{ lesson === undefined ? t('Leave') : t('Back to class') }}
        </button>
      </template>
    </div>
  </div>
</template>
<style scoped>
.res {
  position: absolute;
  inset: 0;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  place-items: center;
  padding: 16px;
  background: #04101573;
  animation: f 0.4s ease;
  color: var(--ink);
  overflow: auto;
}
.x {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: var(--dim);
}
.box {
  position: relative;
  background: var(--bg2);
  border-radius: 32px;
  padding: 32px 28px 22px;
  text-align: center;
  width: min(520px, 100%);
  animation: b 0.5s var(--ease);
}
h2 {
  font-size: 32px;
  margin: 6px 0 10px;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
  margin: 20px 0 6px;
}
.col {
  flex-direction: column;
  align-items: stretch;
}
.box > h2:first-of-type,
.box > .pc {
  padding-inline: 30px;
}
.col .btn,
.box > .btn {
  white-space: normal;
  height: auto;
  padding-block: 10px;
}
.res .btn.soft {
  background: var(--card2);
  color: var(--ink);
}
.tch {
  display: flex;
  align-items: center;
  gap: 16px;
  text-align: left;
  font-size: 18px;
  line-height: 1.35;
  margin-top: 14px;
}
.kt {
  --fig: 30vh;
}
.quiet {
  background: none;
  color: var(--dim);
  margin-top: 4px;
}
.pc {
  font: 800 84px/1 var(--display);
  margin-bottom: 4px;
}
.pc + h2 {
  font-size: 21px;
}
.th {
  padding: 18px 0;
}
.fc {
  margin: 0 auto 18px;
}
.th i {
  display: block;
  height: 6px;
  border-radius: 3px;
  margin-bottom: 14px;
  background: linear-gradient(90deg, var(--card2) 30%, var(--amber) 50%, var(--card2) 70%) 0/300% 100%;
  animation: t 1.4s linear infinite;
}
@keyframes t {
  from {
    background-position: 100% 0;
  }
  to {
    background-position: 0 0;
  }
}
@keyframes f {
  from {
    opacity: 0;
  }
}
@keyframes b {
  from {
    transform: translateY(40px) scale(0.96);
    opacity: 0;
  }
}
@keyframes hop {
  0%,
  to {
    transform: translateY(0) scale(1.06, 0.94);
  }
  50% {
    transform: translateY(-26px) rotate(5deg);
  }
}
.fr {
  display: block;
  margin: 0 auto 6px;
  animation: hop 0.8s ease-in-out 6;
}
@media (max-height: 480px) {
  .fr {
    width: 80px;
    height: 80px;
  }
  .box {
    padding: 16px 22px 10px;
    border-radius: 24px;
  }
  h2 {
    font-size: 25px;
  }
  .pc {
    font-size: 52px;
  }
  .acts {
    margin: 10px 0 4px;
  }
  .col {
    flex-direction: row;
  }
}
</style>
