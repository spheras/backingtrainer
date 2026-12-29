<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue';
import { engine } from '../audio/engine';
import { hark } from '../audio/hark';
import { out } from '../audio/out';
import { toHz, toNote } from '../audio/pitch';
import { useBusy } from '../core/awake';
import { read } from '../core/drills';
import { words } from '../core/exercises';
import { today } from '../core/goals';
import { lang, t } from '../core/i18n';
import { Hears, type Best, type Look, type Take, type Thing, type What } from '../core/look';
import { album, barsOf, forget, keepLook, openAlbum, things } from '../core/looks';
import { settings } from '../core/state';
import { card } from '../core/teacher';
import { instrument } from '../core/teachers';
import { lines } from './snippets';
import Icon from './Icon.vue';
import StaffNote from './StaffNote.vue';
/** The look back of each month: three things recorded, and heard beside those of before; or, with `past`, those that there are already
 *  (docs/design/growth.md). */
const p = defineProps<{ past?: boolean }>();
const emit = defineEmits<{ done: [] }>();
type Page = 'intro' | 'record' | 'compare';
const page = ref<Page>('intro'),
  asked = shallowRef<Thing[]>([]),
  n = ref(0),
  takes = shallowRef<Take[]>([]),
  now = computed(() => asked.value[n.value]),
  mine = computed(() => takes.value.find((x) => x.what === now.value?.what)),
  ready = ref(false);
/** Those of before, and the very first one if it is another */
const before = computed(() => album.value.filter((l) => l.day !== today())),
  last = computed(() => before.value.at(-1)),
  first = computed(() => (before.value.length > 1 ? before.value[0] : undefined));
const root = ref<HTMLElement>();
onMounted(async () => {
  await openAlbum();
  asked.value = things();
  ready.value = true;
});

/* ── What is asked for ── */
const NAMES: Record<What, () => string> = {
    note: () => t('A long note'),
    scale: () => t('A scale'),
    bars: () => t('A few bars of a work'),
  },
  titleOf = (x: Thing) => {
    const scale = x.piece && x.what === 'scale' && read(x.piece);
    return scale ? words(scale).title : ((x.piece && card(x.piece)?.title) ?? NAMES[x.what]());
  },
  drawn = shallowRef<string[]>([]);
async function drawIt() {
  const x = now.value;
  drawn.value = [];
  if (!x?.piece) return;
  try {
    const l = await lines(
      `look|${x.piece}`,
      Math.min(760, Math.round((root.value?.clientWidth ?? 340) - 20)),
      () => barsOf(x.piece!),
    );
    if (now.value === x) drawn.value = l;
  } catch {
    /* without its score, its title is enough: one knows it */
  }
}
function begin() {
  page.value = 'record';
  n.value = 0;
  void drawIt();
}

/* ── To record ── */
const live = ref(false),
  sounding = ref(false),
  gone = ref(0),
  error = ref('');
let close: (() => void) | null = null,
  recorder: MediaRecorder | null = null,
  hears: Hears | null = null,
  left = false;
useBusy(() => live.value);
const FORMATS = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/webm'];
async function record() {
  if (live.value) return;
  hush();
  error.value = '';
  gone.value = 0;
  sounding.value = false;
  live.value = true;
  const of = now.value,
    h = (hears = new Hears(of.what)),
    pieces: Blob[] = [];
  let at = performance.now();
  try {
    const shut = await hark(
      (hz) => {
        const moment = performance.now(),
          dt = Math.min(100, moment - at),
          x = hz ? toNote(hz, settings.a4) : null;
        at = moment;
        if (!live.value) return;
        const over = h.hear(x?.midi ?? null, x?.cents ?? 0, dt);
        sounding.value = h.sounded > 0;
        gone.value = h.sounded;
        if (over) stop();
      },
      toHz(instrument.value.low - 3),
      (stream) => {
        const type = FORMATS.find((f) => MediaRecorder.isTypeSupported(f)),
          r = (recorder = new MediaRecorder(stream, { mimeType: type, audioBitsPerSecond: 96_000 }));
        r.ondataavailable = (e) => void (e.data.size && pieces.push(e.data));
        r.onstop = async () => {
          const audio = await new Blob(pieces, { type: r.mimeType }).arrayBuffer();
          if (left || hears !== h) return;
          if (!h.sounded) error.value = t('I have not heard anything. Come nearer, and try again.');
          else
            takes.value = [
              ...takes.value.filter((x) => x.what !== of.what),
              { ...of, audio, type: r.mimeType, ...h.facts },
            ];
        };
        r.start();
      },
    );
    // Gone while the permission was being asked for
    if (left || !live.value) shut();
    else close = shut;
  } catch (e) {
    live.value = false;
    error.value = (e as Error).message;
  }
}
function stop() {
  live.value = false;
  if (recorder?.state === 'recording') recorder.stop();
  recorder = null;
  close?.();
  close = null;
}
const hide = () => {
  if (document.hidden && live.value) stop();
};
document.addEventListener('visibilitychange', hide);
onBeforeUnmount(() => {
  left = true;
  stop();
  hush();
  document.removeEventListener('visibilitychange', hide);
});
async function next() {
  hush();
  if (n.value + 1 < asked.value.length) {
    n.value++;
    error.value = '';
    return void drawIt();
  }
  if (!takes.value.length) return emit('done');
  await keepLook(takes.value);
  page.value = 'compare';
}

/* ── To hear them ── */
const playing = shallowRef<Take | null>(null);
let src: AudioBufferSourceNode | null = null;
function hush() {
  const s = src;
  src = null;
  playing.value = null;
  s?.stop();
}
async function hear(x: Take) {
  if (playing.value === x) return hush();
  hush();
  playing.value = x;
  const c = engine().ctx;
  try {
    await engine().unlock();
    // The one that is kept is not touched: to read it uses it up
    const b = await c.decodeAudioData(x.audio.slice(0)),
      d = b.getChannelData(0);
    if (playing.value !== x || left) return;
    let peak = 0;
    for (const v of d) peak = Math.max(peak, Math.abs(v));
    const from = Math.max(0, d.findIndex((v) => Math.abs(v) > peak * 0.08) / b.sampleRate - 0.15),
      s = c.createBufferSource(),
      g = c.createGain();
    // As loud as each other: how far the device was is of no interest
    g.gain.value = Math.min(12, 0.7 / (peak || 1));
    s.buffer = b;
    s.connect(g).connect(out(c));
    s.onended = () => {
      if (src === s) hush();
    };
    s.start(0, from);
    src = s;
  } catch {
    if (playing.value === x) playing.value = null;
    error.value = t('This recording cannot be played here.');
  }
}
const facts = (x: Take) =>
  x.what === 'note'
    ? [
        t('{0} seconds', x.seconds.toLocaleString(lang.value)),
        x.sway === undefined
          ? ''
          : x.sway < 9
            ? t('its height did not move')
            : t('its height moved some {0} hundredths of a semitone', x.sway),
      ]
        .filter(Boolean)
        .join(' · ')
    : t('{0} seconds', x.seconds.toLocaleString(lang.value));
const month = (l: Look) =>
  new Date(1970, 0, 1 + l.day, 12).toLocaleDateString(lang.value, {
    day: 'numeric',
    month: 'long',
    ...(today() - l.day > 300 && { year: 'numeric' }),
  });
/** The same thing on each of the days, from today backwards */
const sides = computed(() =>
  asked.value
    .map((x) => ({
      x,
      of: [
        { name: t('Today'), take: takes.value.find((k) => k.what === x.what) },
        ...[last.value, first.value].flatMap((l) =>
          l ? [{ name: month(l), take: l.takes.find((k) => k.what === x.what && k.piece === x.piece) }] : [],
        ),
      ].filter((s): s is { name: string; take: Take } => !!s.take),
    }))
    .filter((s) => s.of.length),
);
const best = ref<Best>(),
  said = ref(''),
  BEST = computed((): [Best, string][] => [
    ['now', t('That of today')],
    ['then', t('That of {0}', last.value ? month(last.value) : '')],
    ['alike', t('They are alike')],
  ]),
  ANSWERS: Record<Best, () => string> = {
    now: () => t('Then this month has been worth it, and you have heard it yourself.'),
    then: () =>
      t('It happens: not every day sounds the same. What did that one have? That is what to look for.'),
    alike: () =>
      t('What changes slowly is not heard in a month. Compare with the first one, when you have it.'),
  };
async function finish() {
  hush();
  if (best.value || said.value.trim())
    await keepLook(takes.value, { best: best.value, words: said.value.trim() || undefined });
  emit('done');
}
/** The one that is going to be deleted, if it is said again */
const sure = ref(-1);
async function remove(l: Look) {
  if (sure.value !== l.day) return void (sure.value = l.day);
  hush();
  sure.value = -1;
  await forget(l.day);
}
</script>
<template>
  <div v-if="ready" ref="root" class="lb">
    <template v-if="p.past">
      <p class="dim">{{ t('They are only on this device, and nobody else hears them.') }}</p>
      <section v-for="l in [...album].reverse()" :key="l.day" class="card">
        <h3>{{ month(l) }}</h3>
        <button
          v-for="x in l.takes"
          :key="x.what"
          class="btn soft take"
          :aria-pressed="playing === x"
          @click="hear(x)"
        >
          <Icon :name="playing === x ? 'pause' : 'play'" /><span class="grow"
            ><b>{{ titleOf(x) }}</b
            ><small>{{ facts(x) }}</small></span
          >
        </button>
        <p v-if="l.words">“{{ l.words }}”</p>
        <button class="btn soft del" @click="remove(l)">
          {{ sure === l.day ? t('Yes, delete it for ever') : t('Delete') }}
        </button>
      </section>
      <button class="btn main" @click="emit('done')">{{ t('Done') }}</button>
    </template>
    <template v-else-if="page === 'intro'">
      <p>
        {{
          t(
            'What improves slowly is not noticed from one day to the next. Once a month we record the same things, always the same, and you hear them beside those of before.',
          )
        }}
      </p>
      <ol class="list">
        <li v-for="x in asked" :key="x.what">
          <b>{{ NAMES[x.what]() }}</b><small v-if="x.piece">{{ titleOf(x) }}</small>
        </li>
      </ol>
      <p class="dim">
        {{ t('There is no mark. The recordings stay on this device, and nobody else hears them.') }}
      </p>
      <div class="acts">
        <button v-if="asked.length" class="btn main" @click="begin()">{{ t('Begin') }}</button><button
          class="btn soft"
          @click="emit('done')"
        >
          {{ t('Not today') }}
        </button>
      </div>
    </template>
    <template v-else-if="page === 'record'">
      <p class="dim">{{ n + 1 }}/{{ asked.length }}</p>
      <h3>{{ NAMES[now.what]() }}</h3>
      <template v-if="now.what === 'note'">
        <p>{{ t('This note, in one breath, for as long as it sounds well.') }}</p>
        <StaffNote class="one" :midi="now.note! + (instrument.transpose ?? 0)" />
      </template>
      <template v-else>
        <b>{{ titleOf(now) }}</b>
        <p v-if="now.what === 'scale'">{{ t('At the speed at which it goes well, without stopping.') }}</p>
        <p v-else>{{ t('Only these bars, by yourself, at the speed that you like.') }}</p>
        <!-- eslint-disable-next-line vue/no-v-html -- drawn here, by the engraver -->
        <div v-if="drawn.length" class="sys" v-html="drawn.join('')" />
      </template>
      <div class="foot">
        <p v-if="error" role="alert" class="bad">{{ error }}</p>
        <div v-if="live" class="on" role="status">
          <i :class="{ hot: sounding }" />
          <span class="grow">{{
            sounding
              ? t('{0} seconds', Math.floor(gone / 1000))
              : t('I am listening: begin whenever you like')
          }}</span>
          <button class="btn soft" @click="stop()">{{ t('That is it') }}</button>
        </div>
        <template v-else>
          <button v-if="mine" class="btn soft take" :aria-pressed="playing === mine" @click="hear(mine)">
            <Icon :name="playing === mine ? 'pause' : 'play'" /><span class="grow"
              ><b>{{ t('Hear it') }}</b
              ><small>{{ facts(mine) }}</small></span
            >
          </button>
          <div class="acts">
            <button :class="['btn', mine ? 'soft' : 'main']" @click="record()">
              <Icon name="mic" />{{ mine ? t('Once more') : t('Record') }}</button
            ><button v-if="mine" class="btn main" @click="next()">{{ t('I keep this one') }}</button
            ><button v-else class="btn soft" @click="next()">{{ t('Skip it') }}</button>
          </div>
        </template>
      </div>
    </template>
    <template v-else>
      <p v-if="!last">
        {{
          t('These are the first ones: they are kept for ever. In a month you will hear them beside others.')
        }}
      </p>
      <section v-for="s in sides" :key="s.x.what" class="card">
        <p class="kick">{{ NAMES[s.x.what]() }}</p>
        <b v-if="s.x.piece">{{ titleOf(s.x) }}</b>
        <button
          v-for="o in s.of"
          :key="o.name"
          class="btn soft take"
          :aria-pressed="playing === o.take"
          @click="hear(o.take)"
        >
          <Icon :name="playing === o.take ? 'pause' : 'play'" /><span class="grow"
            ><b>{{ o.name }}</b
            ><small>{{ facts(o.take) }}</small></span
          >
        </button>
      </section>
      <p v-if="error" role="alert" class="bad">{{ error }}</p>
      <template v-if="last">
        <h3>{{ t('Which ones do you like more?') }}</h3>
        <div class="acts">
          <button
            v-for="[k, says] in BEST"
            :key="k"
            class="btn soft"
            :aria-pressed="best === k"
            @click="best = k"
          >
            {{ says }}
          </button>
        </div>
        <p v-if="best">{{ ANSWERS[best]() }}</p>
      </template>
      <label
        ><b>{{ last ? t('What has changed?') : t('What do you hear in them?') }}</b
        ><textarea v-model="said" rows="2" maxlength="600" :placeholder="t('Only if you feel like it')" />
      </label>
      <button class="btn main" @click="finish()">{{ t('Done') }}</button>
    </template>
  </div>
</template>
<style scoped>
.lb,
.card,
.foot,
label {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 12px;
}
.foot {
  position: sticky;
  bottom: 0;
  padding: 10px 0;
  background: var(--bg2);
}
h3 {
  font: 700 20px/1.25 var(--display);
}
.card {
  gap: 8px;
  padding: 16px;
  border-radius: 22px;
  background: var(--card2);
}
.kick,
small {
  color: var(--dim);
  font-size: 14px;
}
.list {
  display: grid;
  gap: 10px;
  padding-left: 24px;
  list-style: decimal;
}
.list small {
  display: block;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.take {
  width: 100%;
  justify-content: flex-start;
  height: auto;
  padding: 8px 18px;
  border-radius: 20px;
  white-space: normal;
  text-align: left;
}
.take small {
  display: block;
  font-weight: 400;
}
.one {
  justify-self: center;
}
/* paper, as in the stand */
.sys {
  padding: 10px;
  border-radius: 14px;
  background: #fbf4e4;
  color: #1d1a16;
}
.sys :deep(svg) {
  display: block;
  max-width: 100%;
  height: auto;
}
.on {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 56px;
}
.on i {
  flex: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  box-shadow: inset 0 0 0 3px var(--dim);
}
.on .hot {
  background: var(--coral);
  box-shadow: none;
}
.bad {
  color: var(--coral);
}
textarea {
  width: 100%;
  padding: 12px;
  border-radius: 14px;
  border: 1px solid var(--line);
  background: transparent;
  color: inherit;
  font: inherit;
}
.del {
  justify-self: start;
}
</style>
