<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue';
import type { PieceCard, PieceInfo } from '../core/types';
import { hardest, LEVELS } from '../core/practice';
import { folk } from '../core/catalog';
import { first } from '../core/further';
import { pace, pulses, signature, written } from '../core/filter';
import { anatomy, fastest } from '../core/skills';
import { mmss } from '../core/time';
import { notable, others, VERSIONS } from '../core/versions';
import { pieceInfo, sample, theirSample } from '../core/content';
import { link } from '../core/guard';
import { libraryOf, licenceName, writeTo } from '../core/libraries';
import { db } from '../core/db';
import {
  dropMarks,
  kids,
  offline,
  patchState,
  pieces,
  profile,
  refreshPieces,
  sessions,
  settings,
  stateOf,
  toast,
} from '../core/state';
import { back, go, tab } from '../core/nav';
import { NAME, takeUp, teaching, today } from '../core/teacher';
import { within } from '../core/coach';
import { known as taught, taughtIn } from '../core/notes';
import { fits } from '../core/instruments';
import type { Ladder } from '../core/ladder';
import { toRead } from '../core/reads';
import { openBook } from '../core/theory';
import { playable } from '../core/games';
import { figure, said } from '../core/audition';
import { markOfWork } from '../core/honours';
import { Ear } from '../audio/ear';
import WorkMark from '../ui/WorkMark.vue';
import { warmUp } from '../score/client';
import { engine } from '../audio/engine';
import { out } from '../audio/out';
import Asks from '../ui/Asks.vue';
import Beat from '../ui/Beat.vue';
import Cover from '../ui/Cover.vue';
import ForWhom from '../ui/ForWhom.vue';
import Unsure from '../ui/Unsure.vue';
import DrillCover from '../ui/DrillCover.vue';
import KidCover from '../ui/KidCover.vue';
import GameCards from '../ui/GameCards.vue';
import Further from '../ui/Further.vue';
import Faint from '../ui/Faint.vue';
import Icon from '../ui/Icon.vue';
import KeySignature from '../ui/KeySignature.vue';
import Level from '../ui/Level.vue';
import PrintSheet from '../ui/PrintSheet.vue';
import Stars from '../ui/Stars.vue';
import Sheet from '../ui/Sheet.vue';
const p = defineProps<{ card: PieceCard }>();
/** what it was written for, if it was not for this */
const origin = computed(() => first(p.card, info.value?.rights));
const alike = computed(() => others(p.card, pieces.value));
const info = shallowRef<PieceInfo>(),
  asking = shallowRef(false),
  st = computed(() => stateOf(p.card.id));
const read = async () => (info.value = await pieceInfo(p.card).catch(() => undefined));
onMounted(() => {
  warmUp();
  if (profile.value?.academy) void openBook().catch(() => {});
  void read();
});
const hard = computed(() => (info.value ? hardest(st.value.heat, info.value.bars) : null));
/** What makes it easy or hard besides the notes: how fast they come */
const rush = computed(() => (info.value?.solo?.length ? Math.round(fastest(anatomy(info.value).long)) : 0));
const mine = computed(() => sessions.value.filter((s) => s.piece === p.card.id));
/** The one of the score that will be read, which some instruments have transposed */
const keyName = computed(() => written(p.card.keyName, profile.value?.transpose ?? 0));
const fifths = computed(() => signature(keyName.value));
const stand = (
  x: { loop?: [number, number] | null; rate?: number; hand?: Ladder; listen?: boolean } = {},
) => {
  hush();
  void engine().unlock();
  if (x.rate) void patchState(p.card.id, { rate: x.rate });
  void go({
    stand: true,
    hand: x.hand ?? null,
    loop: x.loop ?? null,
    listen: !!x.listen,
    suite: false,
    flowing: false,
  });
};
/** The first note of it that one has not been taught, and where it is */
const beyond = computed(() => {
  if (!teaching.value || p.card.made || !fits(p.card) || within(p.card)) return null;
  const n = (info.value?.solo ?? []).map((s) => s[2]).find((m) => !taught.value.has(m) && taughtIn(m));
  return { lesson: n === undefined ? undefined : taughtIn(n) };
});
/** As in an exam: the ear on, the guide off, and at its speed */
const examinable = computed(() => Ear.possible && !p.card.made && !!info.value?.solo?.length),
  mark = computed(() => markOfWork(p.card.id)),
  open = ref(false),
  printing = ref(false);
function perform() {
  settings.ear = true;
  stand({ rate: 1 });
}
const taste = sample(p.card),
  tasting = ref(false);
let sound: { pause: () => void } | null = null;
function hush() {
  tasting.value = false;
  sound?.pause();
  sound = null;
}
function listen() {
  if (tasting.value) {
    hush();
    return;
  }
  if (p.card.library) return void hear();
  const a = new Audio(taste!);
  // As loud as the work will be
  a.volume = settings.volAll ** 2;
  sound = a;
  tasting.value = true;
  a.onended = () => {
    if (sound === a) hush();
  };
  a.play().catch(() => {
    if (sound === a) {
      hush();
      toast(
        navigator.onLine === false
          ? t('The sample cannot be heard without a connection')
          : t('The sample could not be played'),
      );
    }
  });
}
/** The one of a library is brought by us, and not by an element of the page, which would say who is asking */
async function hear() {
  const e = engine(),
    mine = (sound = { pause: () => {} });
  tasting.value = true;
  try {
    void e.unlock(); // it has to be now, while the finger is still there
    const b = await e.ctx.decodeAudioData(await theirSample(p.card));
    if (sound !== mine) return;
    const n = e.ctx.createBufferSource();
    n.buffer = b;
    n.connect(out(e.ctx));
    n.onended = () => {
      if (sound === mine) hush();
    };
    mine.pause = () => n.stop();
    n.start();
  } catch {
    if (sound !== mine) return;
    hush();
    toast(t('The sample could not be played'));
  }
}
/** Who made it, if it is not ours */
const library = computed(() => libraryOf(p.card.library)),
  source = computed(() => link(info.value?.source));
onBeforeUnmount(hush);
/** From exploring to studying: the class is prepared again around this piece */
const chosen = computed(() => today.value.steps.some((s) => s.kind === 'work' && s.piece === p.card.id));
async function study() {
  await takeUp(p.card.id);
  toast('It will be the work of your class', 'To class', () => tab('class'));
}
async function remove() {
  await (await db()).delete('pieces', p.card.id);
  await dropMarks(p.card.id);
  asking.value = false;
  await refreshPieces();
  back();
}
</script>
<template>
  <div class="screen pc">
    <div class="art" style="view-transition-name: cover">
      <DrillCover v-if="card.made" :card="card" wide /><KidCover v-else-if="kids" :card="card" wide /><Cover
        v-else
        :card="card"
        wide
      />
    </div>
    <div class="top row">
      <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button
      ><span class="grow" /><button
        v-if="!kids"
        class="btn round soft"
        :aria-pressed="st.fav"
        :aria-label="st.fav ? t('Remove from favourites') : t('Add to favourites')"
        @click="patchState(card.id, { fav: !st.fav })"
      >
        <Icon name="heart" :fill="st.fav" /></button
      ><button
        v-if="card.imported && !kids"
        class="btn round soft"
        :aria-label="t('Delete piece')"
        @click="asking = true"
      >
        <Icon name="trash" />
      </button>
    </div>
    <div class="body mid">
      <h1>{{ card.title }}</h1>
      <p class="sub">{{ [folk(card) ? '' : t(card.composer), card.subtitle].filter(Boolean).join(' · ') }}</p>
      <p v-if="origin" class="origin">
        <Icon name="music" :size="18" />{{ t('Adaptation: the original is for {0}', t(origin)) }}
      </p>
      <p v-if="notable(card)" class="origin ver">
        <Icon name="file" :size="18" />{{ t(notable(card))
        }}{{ card.version?.kind === 'short' ? t(': only a part of the work') : '' }}
      </p>
      <Faint />
      <template v-if="kids"
        ><Stars :n="st.stars" :size="54" class="st" />
        <div class="acts">
          <button class="btn main big" @click="stand({ rate: st.stars ? 1 : 0.7 })">
            <Icon name="play" :size="30" />{{ t('Play') }}</button
          ><button v-if="!info || info.solo.length" class="btn big soft hk" @click="stand({ listen: true })">
            <Icon name="ear" />{{ t('Just listen to it') }}</button
          ><button v-if="taste" class="btn big soft" :aria-pressed="tasting" @click="listen">
            <Icon :name="tasting ? 'pause' : 'speaker'" />{{ tasting ? t('Stop') : t('Hear a bit') }}
          </button>
        </div>
        <GameCards v-if="playable(card)" class="gms" :card="card"
      /></template>
      <template v-else>
        <div class="acts">
          <button class="btn main big" @click="stand()">
            <Icon name="play" :size="30" />{{ t('Play')
            }}<span v-if="st.plays && st.rate !== 1" class="at num"
              >{{ Math.round(st.rate * 100) }} %</span
            ></button
          ><button
            v-if="!card.made && (!info || info.solo.length)"
            class="btn big soft hk"
            @click="stand({ listen: true })"
          >
            <Icon name="ear" />{{ t('Just listen to it') }}</button
          ><button v-if="taste" class="btn big soft" :aria-pressed="tasting" @click="listen">
            <Icon :name="tasting ? 'pause' : 'speaker'" />{{
              tasting ? t('Stop the sample') : t('Hear a sample')
            }}
          </button>
        </div>
        <Unsure :of="[card]" />
        <ForWhom v-if="!card.made" :card="card" :part="card.duo ? st.part : undefined" @changed="read" />
        <p v-for="u in toRead(card.id)" :key="u.id" class="dim by">
          {{ t('To read it one needs to know: {0}.', u.title) }}
          <button class="lk" @click="go({ theory: `@${u.id}` })">{{ t('See it with Maestro Tutti') }}</button>
        </p>
        <p v-if="beyond" class="dim by">
          {{ t('It has notes that {0} has not taught you yet.', NAME) }}
          <button v-if="beyond.lesson" class="lk" @click="go({ learn: beyond.lesson.id })">
            {{ t('Lesson: {0}', beyond.lesson.title) }}
          </button>
        </p>
        <button v-if="teaching && !card.made" class="btn soft hard" :disabled="chosen" @click="study">
          <Icon :name="chosen ? 'check' : 'class'" />{{
            chosen ? t('It is the work of your class') : t('Study it in class')
          }}
        </button>
        <div v-if="alike.length" class="rd vs">
          <p class="dim">{{ t('Other versions of this work') }}</p>
          <button v-for="c in alike" :key="c.id" class="btn soft" @click="go({ piece: c.id })">
            {{ t(VERSIONS[c.version!.kind]) || c.title }}<Level :n="c.level" /><small class="num">{{
              mmss(c.duration)
            }}</small>
          </button>
        </div>
        <GameCards v-if="playable(card)" class="gms" :card="card" />
        <div v-if="!card.moves && info?.solo.length" class="rd">
          <p class="dim">{{ t('First you read it, and then you play it') }}</p>
          <button class="btn soft" @click="stand({ hand: 'rhythm' })">
            <Icon name="metronome" />{{ t('Its rhythm, on the drum') }}</button
          ><button class="btn soft" @click="stand({ hand: 'reading' })">
            <Icon name="music" />{{ t('Its notes, on the keyboard') }}
          </button>
        </div>
        <button v-if="examinable" class="btn soft hard" @click="perform">
          <Icon name="pencil" />{{ mark ? t('Play it again for a better mark') : t('Play it for a mark') }}
        </button>
        <button v-if="hard" class="btn soft hard" @click="stand({ loop: hard })">
          <Icon name="loop" />{{
            t('Practise bars {0}–{1}, the ones you repeat most', hard[0] + 1, hard[1] + 1)
          }}
        </button>
        <button class="btn soft hard" @click="printing = true">
          <Icon name="file" />{{ t('Print it or save it as a PDF') }}
        </button>
        <dl>
          <div>
            <dt>{{ t('Level') }}</dt>
            <dd><Level :n="card.level" /> {{ t(LEVELS[card.level]) }}</dd>
          </div>
          <div>
            <dt>{{ t('Length') }}</dt>
            <dd class="num">{{ mmss(card.duration) }}</dd>
          </div>
          <div v-if="card.bpm">
            <dt>{{ t('Speed') }}</dt>
            <dd><Beat :of="card" /> {{ t(pace(pulses(card))).split(',')[0] }}</dd>
          </div>
          <div v-if="rush && card.made">
            <dt>{{ t('Fast notes') }}</dt>
            <dd>{{ t('up to {0} a second', rush) }}</dd>
          </div>
          <div v-if="card.keyName">
            <dt>{{ t('Key') }}</dt>
            <dd>{{ t(keyName) }}</dd>
            <KeySignature v-if="fifths !== null" :fifths="fifths" />
          </div>
          <div v-if="mark">
            <dt>{{ t('Your best mark') }}</dt>
            <dd>
              <button class="btn soft mk num" @click="open = true">
                {{ figure(mark.mark) }} · {{ t(said(mark.mark)) }}
              </button>
            </dd>
          </div>
          <div v-if="st.best">
            <dt>{{ t('Your best speed') }}</dt>
            <dd class="num">
              {{ Math.round((st.clean || st.best) * 100) }} %{{ st.clean ? ' ' + t('clean') : '' }}
            </dd>
          </div>
          <div v-if="mine.length">
            <dt>{{ t('You have practised') }}</dt>
            <dd class="num">{{ t('{0} min', Math.max(1, Math.round(st.seconds / 60))) }}</dd>
          </div>
        </dl>
        <template v-if="info"
          ><p v-if="card.about ?? info.about" class="about">{{ card.about ?? info.about }}</p>
          <Further :card="card" :rights="info.rights" />
          <Asks v-if="info.solo?.length && !card.made" :of="info" :up="profile?.transpose ?? 0" />
          <p v-if="card.alone && !card.made" class="dim">
            {{ t('A score to play on your own: no accompaniment, and a metronome if you want it.') }}
          </p>
          <p v-if="info.round" class="dim rnd">
            {{
              t(
                'It can be played round and round: at the end of bar {0} the band goes back to the beginning, without stopping, as many times as you like.',
                Math.round(info.round.to / ((info.meter[0] * 4) / info.meter[1])),
              )
            }}
            {{
              info.round.coda === 'ours'
                ? t(
                    'What comes after it, only the last time, is an ending of our arrangement and not of the tune.',
                  )
                : ''
            }}
          </p>
          <p v-if="card.duo" class="dim">
            {{ t('For two: choose which part you play, and the other one plays along.') }}
          </p>
          <p v-else-if="info.parts?.length" class="dim">
            {{ t('Playing with you: {0}.', info.parts.map((x) => t(x).toLowerCase()).join(', ')) }}
          </p>
          <p class="dim small end">
            {{ offline.has(card.id) ? t('Saved to play without a connection. ') : '' }}{{ t(info.rights) }}
            {{ t(info.credits) }}
          </p></template
        >
        <aside v-if="library" class="panel lib" :aria-label="t('Library')">
          <p>
            {{ t('From the library') }} <b>{{ library.name }}</b>
          </p>
          <p class="dim small">
            {{
              t(
                '{0} answers for it. Licence: {1}.',
                library.by,
                licenceName(info?.licence ?? library.licence),
              )
            }}
          </p>
          <p class="links">
            <a v-if="source" :href="source.href" target="_blank" rel="noopener noreferrer"
              >{{ t('Where the music comes from') }} <small>{{ source.host }}</small></a
            ><a v-if="writeTo(library)" :href="writeTo(library)!" target="_blank" rel="noopener noreferrer"
              >{{ t('Say that something is wrong') }}
              <small>{{ link(library.contact)?.host ?? library.contact }}</small></a
            >
          </p>
        </aside>
      </template>
    </div>
    <PrintSheet v-if="printing" :card="card" @close="printing = false" />
    <WorkMark v-if="open && mark" :of="mark" @close="open = false" />
    <Sheet v-if="asking" :title="t('Delete this piece?')" @close="asking = false"
      ><p>
        {{ t('Everything you added for it is deleted from this device. Your practice time is kept.') }}
      </p>
      <div class="row" style="margin-top: 18px">
        <button class="btn soft grow" @click="asking = false">{{ t('Keep') }}</button><button
          class="btn main grow"
          @click="remove"
        >
          {{ t('Delete') }}
        </button>
      </div></Sheet
    >
  </div>
</template>
<style scoped>
.pc {
  padding: 0 0 calc(30px + var(--sb));
}
.art {
  height: clamp(190px, 42vh, 420px);
  overflow: hidden;
  mask: linear-gradient(#000 62%, #0000);
}
.top {
  position: absolute;
  inset: calc(12px + var(--st)) calc(14px + var(--sr)) auto calc(14px + var(--sl));
}
.top .btn {
  background: #07161c99;
  color: var(--snow);
}
.body {
  position: relative;
  margin-top: -54px;
  padding: 0 22px;
}
h1 {
  font-size: clamp(34px, 7vw, 56px);
  font-weight: 800;
}
.sub {
  font-size: 18px;
  margin-top: 8px;
  color: var(--dim);
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 24px 0 14px;
}
.acts .big {
  flex: 1 1 190px;
}
.at {
  font: 600 17px var(--body);
  opacity: 0.75;
}
.rd {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 14px 0;
}
.rd p {
  flex: 1 0 100%;
}
.rd .btn {
  flex: 1 1 auto;
  padding-block: 10px;
  white-space: normal;
}
.gms {
  margin: 18px 0;
}
.hard + .hard {
  margin-top: 10px;
}
.hard {
  white-space: normal;
  text-align: left;
  padding-block: 10px;
  width: 100%;
  justify-content: flex-start;
}
dl {
  display: flex;
  flex-wrap: wrap;
  gap: 16px 30px;
  margin: 26px 0;
}
dt {
  color: var(--dim);
  font-size: 15px;
}
dd {
  margin: 2px 0 0;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
}
.origin {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
  padding: 7px 14px;
  border-radius: 14px;
  background: var(--card2);
  font-weight: 600;
}
.about {
  font-size: 18px;
  margin-bottom: 14px;
}
.body > p.dim {
  margin-bottom: 8px;
}
.end {
  margin-top: 24px;
}
.lib {
  margin-top: 22px;
}
.lib b {
  font: 700 19px/1.2 var(--display);
}
.links {
  display: flex;
  flex-wrap: wrap;
  gap: 0 26px;
  margin-top: 6px;
}
.links a {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  align-content: center;
  gap: 0 8px;
  min-height: 44px;
  max-width: 100%;
  color: var(--gold);
  font-weight: 600;
}
.links small {
  color: var(--dim);
  font-weight: 400;
  overflow-wrap: anywhere;
}
.st {
  margin-top: 18px;
}
.kids .art {
  height: clamp(200px, 48vh, 460px);
  mask: none;
  border-radius: 0 0 44px 44px;
  box-shadow: 0 8px 0 #17324d1f;
}
.kids .body {
  margin-top: 26px;
  text-align: center;
}
.kids .acts {
  justify-content: center;
}
.kids .top .btn {
  background: #fff;
}
@media (max-height: 480px) {
  .art {
    height: 46vh;
  }
  .acts {
    margin: 14px 0 10px;
  }
}
</style>
