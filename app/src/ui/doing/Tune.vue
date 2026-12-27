<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { Ear } from '../../audio/ear';
import { drawnLine, lineNames, soundLine } from '../../core/doing';
import { Echo, Notes } from '../../core/echo';
import { single } from '../../core/fingers';
import { t, tone } from '../../core/i18n';
import { finger } from '../../core/notes';
import type { Snippet } from '../../core/snippet';
import type { Hands, Page } from '../../core/teachers';
import Board from '../Board.vue';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import type { Hearing } from '../hearing';
import { player } from '../player';
import { nearHands } from './near';
import { noteOf, placesOf, useTool } from '../tool';
import { tones } from '../tones';
/** A little tune in three times: it is heard, it is touched on the drawing, and it is played. The fingers move with it. */
const p = defineProps<{ of: NonNullable<Page['tune']>; hands?: Hands; ear: Hearing }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
type Way = 'listen' | 'touch' | 'play';
const tool = useTool(),
  play = player(),
  key = tones(),
  up = computed(() => tool.value.instrument.transpose ?? 0),
  keys = computed(() => single(tool.value.positions)),
  /** without a drawing, or with a drawing that asks for many fingers at once, only heard and played */ ways =
    computed<Way[]>(() => p.of.ways ?? (keys.value ? ['listen', 'touch', 'play'] : ['listen', 'play'])),
  heard = computed(() => soundLine(p.of, up.value)),
  notes = computed(() => heard.value.notes.map((n) => n[2])),
  /** on a phone, two bars at a time, that can be read */ sheets = computed(() => {
    const all = drawnLine(p.of),
      l = all.bars,
      two = narrow && l.length > 2,
      out: { of: Snippet; from: number; to: number }[] = [];
    for (let i = 0, from = 0; i < l.length;) {
      const next = !two || l.length - i <= 3 ? l.length : i + 2,
        b = l.slice(i, next),
        to = from + b.flat().filter((x) => typeof x.n === 'string').length;
      out.push({ of: { ...all, bars: b, ...(i && { meter: undefined }) }, from, to });
      i = next;
      from = to;
    }
    return out;
  }),
  words = computed(() => p.of.words ?? lineNames(p.of).map(tone)),
  places = computed(() => notes.value.map((n) => placesOf(tool.value, n)[0])),
  near = computed(() =>
    nearHands(
      p.hands,
      places.value.flatMap((x) => x?.press ?? []),
    ),
  );
const narrow = matchMedia('(max-width: 520px)').matches;
const root = ref<HTMLElement>();
const way = ref<Way>(ways.value[0]),
  /** the one that sounds, or that is waited for */ at = ref(-1),
  got = ref(0),
  /** how far one has got: a way is opened by the one before */ open = ref(0),
  sounding = ref(false),
  no = ref<string[]>([]);
let timers: number[] = [],
  echo: Echo | null = null;
const range = (x: { from: number; to: number }) =>
  Array.from({ length: x.to - x.from }, (_, i) => x.from + i);
const still = () => {
  timers.forEach(clearTimeout);
  timers = [];
  play.stop();
  sounding.value = false;
};
const after = (ms: number, f: () => void) => timers.push(window.setTimeout(f, Math.max(0, ms)));
async function listen() {
  still();
  sounding.value = true;
  at.value = -1;
  const x = await play.play(heard.value).catch(() => null);
  if (!x) return void (sounding.value = false);
  const q = 60000 / heard.value.bpm;
  heard.value.notes.forEach(([a], i) => after(x.from + a * q - performance.now(), () => (at.value = i)));
  after(x.to - performance.now() + 150, () => {
    sounding.value = false;
    at.value = way.value === 'listen' ? -1 : got.value;
    if (way.value === 'listen') well();
  });
}
/** This way is done: the next one, or the end */
function well() {
  const i = ways.value.indexOf(way.value);
  open.value = Math.max(open.value, i + 1);
  if (i === ways.value.length - 1) emit('done');
}
function go(w: Way) {
  still();
  way.value = w;
  got.value = 0;
  no.value = [];
  at.value = w === 'listen' ? -1 : 0;
  echo = w === 'play' ? new Echo(notes.value, p.of.exact) : null;
  emit(
    'say',
    w === 'touch' ? t('Now touch it here, slowly.') : w === 'play' ? t('And now for real: play it.') : '',
  );
  if (w === 'listen') void listen();
  // Whoever has chosen what to do has read already: the instrument, whole
  if (narrow) root.value?.scrollIntoView({ block: 'start', behavior: 'smooth' });
}
function end() {
  got.value = notes.value.length;
  at.value = -1;
  emit('say', way.value === 'play' ? t('That was music!') : t('That is it!'), true);
  well();
}
function tap(id: string) {
  const n = noteOf(tool.value, id);
  if (n === undefined) return;
  void key.touch(n);
  if (way.value !== 'touch' || sounding.value || got.value >= notes.value.length) return;
  if (n !== notes.value[got.value]) return void (no.value = [id]);
  no.value = [];
  at.value = ++got.value;
  if (got.value >= notes.value.length) after(450, end);
}
/* By microphone */
const hear = new Notes((midi, _, held) => {
  if (way.value !== 'play' || sounding.value || !echo || echo.done) return;
  echo.hear(midi, held);
  at.value = got.value = echo.at;
  if (echo.done) end();
});
onMounted(() => {
  key.ready([...new Set(notes.value)]);
  p.ear.follow((m, now, dt) => sounding.value || hear.hear(m, now, dt));
  timers.push(window.setTimeout(() => way.value === 'listen' && void listen(), 700));
});
onBeforeUnmount(() => {
  still();
  p.ear.follow(null);
});
const sheet = computed(() => sheets.value.find((x) => at.value < x.to) ?? sheets.value[0]),
  place = computed(() => places.value[at.value]),
  done = computed(() => got.value >= notes.value.length),
  SAID: Record<Way, [icon: string, text: string]> = {
    listen: ['volume', 'Listen'],
    touch: ['finger', 'Touch it'],
    play: ['music', 'Play it'],
  };
</script>
<template>
  <div ref="root" class="dg tu">
    <div v-if="ways.length > 1" class="seg" role="group">
      <button
        v-for="(w, i) in ways"
        :key="w"
        :aria-pressed="way === w"
        :class="{ ok: i < open }"
        @click="go(w)"
      >
        <Icon :name="i < open ? 'check' : SAID[w][0]" :size="20" />{{ t(SAID[w][1]) }}
      </button>
    </div>
    <Music
      :of="sheet.of"
      :at="at < 0 ? -1 : at - sheet.from"
      :got="way === 'listen' ? 0 : got - sheet.from"
      :size="48"
    />
    <div class="ws" aria-hidden="true">
      <span v-for="i in range(sheet)" :key="i" :class="{ now: i === at, ok: way !== 'listen' && i < got }">{{
        words[i]
      }}</span>
    </div>
    <Board
      v-if="tool.instrument.board"
      :press="way === 'touch' ? [] : (place?.press ?? [])"
      :half="way === 'touch' ? [] : place?.half"
      :hands="hands ?? (keys ? undefined : true)"
      :lit="way === 'touch' && !sounding ? place?.press : undefined"
      :no="no"
      :near="near"
      :call="finger"
      :touch="keys"
      @tap="tap"
    />
    <p v-if="ear.error.value" role="alert" class="er">{{ ear.error.value }}</p>
    <div class="acts">
      <button class="btn soft" :disabled="sounding" @click="listen">
        <Icon name="volume" />{{ t('Hear it again') }}
      </button>
      <template v-if="way === 'play' && !done">
        <button v-if="Ear.possible && !ear.on.value" class="btn soft" @click="ear.start()">
          <Icon name="mic" />{{ t('Listen to me') }}
        </button>
        <p v-else-if="ear.on.value" class="ls1" role="status"><Icon name="mic" />{{ t('I am listening') }}</p>
        <button class="btn soft" @click="end">{{ t('It came out') }}</button>
      </template>
      <button
        v-if="open > ways.indexOf(way) && way !== ways[ways.length - 1]"
        class="btn main"
        @click="go(ways[ways.indexOf(way) + 1])"
      >
        {{ t('Now you') }}
      </button>
    </div>
  </div>
</template>
<style scoped>
.ws {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
}
.ws span {
  min-width: 40px;
  padding: 7px 8px;
  border-radius: 13px;
  background: var(--card2);
  text-align: center;
  font: 700 19px/1.1 var(--display);
  transition: background-color 0.12s;
}
.ws .ok {
  background: var(--teal);
  color: #082019;
}
.ws .now {
  background: var(--amber);
  color: var(--on);
}
.seg button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 46px;
  line-height: 1.15;
}
.seg svg {
  flex: none;
}
.seg button.ok svg {
  color: var(--leaf);
}
/* Three ways do not fit with their drawings on a phone */
@media (max-width: 520px) {
  .seg button {
    padding-inline: 4px;
    font-size: 15px;
  }
  .seg:has(:nth-child(3)) button:not(.ok) svg {
    display: none;
  }
}
</style>
