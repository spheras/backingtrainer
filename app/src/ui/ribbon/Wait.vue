<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, triggerRef } from 'vue';
import { Ear } from '../../audio/ear';
import paper from '../../assets/paper.webp';
import { Notes } from '../../core/echo';
import { t, tone } from '../../core/i18n';
import { finger } from '../../core/notes';
import type { Bar, Ribbon } from '../../core/ribbon';
import { LETTERS, midiOf, nameOf, parse, signature } from '../../core/snippet';
import type { Hands } from '../../core/teachers';
import Board from '../Board.vue';
import Icon from '../Icon.vue';
import Names from '../doing/Names.vue';
import { nearHands } from '../doing/near';
import type { Hearing } from '../hearing';
import { noteOf, placesOf, useTool } from '../tool';
import { tones } from '../tones';
import RibbonBar from './Bar.vue';
import { GLYPHS } from './glyphs';
/** A ribbon of notes on a stave, that waits: each one is said by its name, touched on the drawn instrument, or played, and then the next one comes. */
const p = defineProps<{
  of: Ribbon;
  fifths: number;
  way: 'names' | 'keys' | 'play';
  /** the ones that may come: the paper makes room for the highest and the lowest */ notes?: string[];
  hands?: Hands;
  ear: Hearing;
}>();
const emit = defineEmits<{ over: [bar: Bar]; say: [text: string, well?: boolean] }>();
const tool = useTool(),
  key = tones(),
  game = shallowRef(p.of),
  bar = ref(0),
  at = ref(0),
  tries = ref(0),
  no = ref<string[]>([]),
  band = ref<HTMLElement>(),
  wide = ref(360),
  /** over a drawing there is less room */ HIGH = p.way === 'keys' ? 140 : 172,
  /** places above the middle line, the B of the fourth octave */ rows = (p.notes ?? []).map((n) => {
    const x = parse(n);
    return x.octave * 7 + x.step - 34;
  }),
  top = Math.max(4, ...rows),
  low = Math.min(-4, ...rows),
  SPACE = Math.min(11, HIGH / ((top - low) / 2 + 3)),
  /** where the middle line is */ MID = HIGH / 2 + ((top + low) / 4) * SPACE;
const here = computed(() => game.value.bar(bar.value)),
  names = computed(() => here.value.of.on!.map(parse)),
  want = computed(() => names.value[at.value]),
  /** as it sounds */ midi = computed(() => midiOf(want.value) - (tool.value.instrument.transpose ?? 0)),
  place = computed(() => placesOf(tool.value, midi.value)[0]),
  near = computed(() =>
    nearHands(
      p.hands,
      [here.value, game.value.bar(bar.value + 1)].flatMap((b) =>
        b.of.on!.flatMap(
          (n) =>
            placesOf(tool.value, midiOf(parse(n)) - (tool.value.instrument.transpose ?? 0))[0]?.press ?? [],
        ),
      ),
    ),
  );
/* ── The paper: what is asked for stays under the mark ── */
/** where the signs of a signature go, in places above the middle line */
const SIGNS = p.fifths > 0 ? [4, 1, 5, 2, -1, 3, 0] : [0, 3, -1, 2, -2, 1, -3],
  signs = SIGNS.slice(0, Math.abs(p.fifths)),
  left = 2.9 * SPACE + signs.length * SPACE * 0.95 + 10,
  unit = computed(() => Math.max(74, Math.min(110, wide.value / 7))),
  mark = computed(() => Math.max(left + 26, wide.value * 0.24)),
  size = (b: Bar) => (b.of.meter[0] * 4) / b.of.meter[1],
  starts = [0],
  start = (k: number) => {
    while (starts.length <= k)
      starts.push(starts[starts.length - 1] + size(game.value.bar(starts.length - 1)));
    return starts[k];
  },
  where = computed(
    () => start(bar.value) + (here.value.notes[at.value].at - here.value.from) / here.value.quarter,
  ),
  seen = computed(() => {
    const l: Bar[] = [];
    for (
      let k = Math.max(0, bar.value - 1);
      k <= bar.value || (start(k) - where.value) * unit.value < wide.value;
      k++
    )
      l.push(game.value.bar(k));
    return l;
  });
/* ── An answer ── */
function right() {
  const b = here.value,
    i = at.value;
  if (!b.notes[i].how) b.notes[i].how = 'exact';
  if (tries.value) emit('say', t('That is it!'), true);
  tries.value = 0;
  no.value = [];
  if (i + 1 < b.notes.length) at.value++;
  else {
    game.value.settle(b);
    bar.value++;
    at.value = 0;
    emit('over', b);
  }
  triggerRef(game);
}
function wrong(id?: string) {
  here.value.notes[at.value].how = 'no';
  tries.value++;
  no.value = id ? [id] : [];
  const w = want.value;
  if (w.alter && w.alter === signature(p.fifths, w.step) && tries.value === 1)
    emit('say', t('Look at the signature: here it is {0}.', tone(nameOf(w))));
  else if (tries.value < 2) emit('say', t('Not that one. Look: in which line is it, or in which space?'));
  else emit('say', t('It is {0}.', tone(nameOf(w))));
  triggerRef(game);
}
function call(step: number) {
  if (want.value.step !== step) return wrong();
  void key.touch(midi.value);
  right();
}
function tap(id: string) {
  const n = noteOf(tool.value, id);
  if (n === undefined) return;
  void key.touch(n);
  if (n === midi.value) right();
  else wrong(id);
}
/* By microphone: one is looked for on the instrument, and a note that passes by is not a mistake. One that stays, is. */
let last = -1;
const hear = new Notes((m, _, held) => {
  const ok = (m - midi.value) % 12 === 0;
  if (ok && (!held || last === midi.value)) {
    last = midi.value;
    right();
  } else if (!held && !ok && (m - last) % 12 !== 0) wrong();
});
let room: ResizeObserver | undefined;
onMounted(() => {
  if (p.way === 'play') p.ear.follow((m, now, dt) => hear.hear(m, now, dt));
  room = new ResizeObserver(() => band.value?.clientWidth && (wide.value = band.value.clientWidth));
  room.observe(band.value!);
  /* for the automatic checks */ (window as unknown as { __wait: object }).__wait = {
    next: () => ({ midi: midi.value, step: LETTERS[want.value.step] }),
  };
});
onBeforeUnmount(() => {
  room?.disconnect();
  p.ear.follow(null);
});
</script>
<template>
  <div class="wa">
    <div ref="band" class="band" :style="{ height: `${HIGH}px`, backgroundImage: `url(${paper})` }">
      <div class="belt" :style="{ transform: `translate3d(${mark - where * unit}px,0,0)` }">
        <div
          v-for="b in seen"
          :key="b.n"
          class="one"
          :style="{ left: `${start(b.n) * unit}px`, width: `${size(b) * unit}px` }"
        >
          <RibbonBar
            :of="b.of"
            :unit="unit"
            :high="HIGH"
            :space="SPACE"
            :mid="MID"
            :fifths="fifths"
            :how="b.notes.map((x) => x.how)"
          />
        </div>
      </div>
      <i class="nd" :style="{ left: `${mark}px` }" />
      <svg class="hd" :width="left + 14" :height="HIGH" aria-hidden="true">
        <line
          v-for="k in [-2, -1, 0, 1, 2]"
          :key="k"
          x1="0"
          :x2="left + 14"
          :y1="MID + k * SPACE"
          :y2="MID + k * SPACE"
        />
        <path
          :d="GLYPHS.clef"
          :transform="`translate(8 ${MID + SPACE}) scale(${SPACE / 250} ${-SPACE / 250})`"
        />
        <path
          v-for="(row, k) in signs"
          :key="`s${k}`"
          :d="fifths > 0 ? GLYPHS.sharp : GLYPHS.flat"
          :transform="`translate(${8 + SPACE * (2.8 + k * 0.95)} ${MID - (row * SPACE) / 2}) scale(${SPACE / 250} ${-SPACE / 250})`"
        />
      </svg>
    </div>
    <Names v-if="way === 'names'" :lit="tries > 1 ? want.step : undefined" @call="call" />
    <Board
      v-else-if="way === 'keys'"
      :press="[]"
      :lit="tries > 1 ? place?.press : undefined"
      :no="no"
      :near="near"
      :call="finger"
      touch
      @tap="tap"
    />
    <template v-else>
      <p v-if="ear.error.value" role="alert" class="er">{{ ear.error.value }}</p>
      <Board
        v-if="tries > 1 && place && tool.instrument.board"
        :press="place.press"
        :half="place.half"
        :hands="hands"
      />
      <div class="acts">
        <button v-if="Ear.possible && !ear.on.value" class="btn main big" @click="ear.start()">
          <Icon name="mic" />{{ t('Listen to me') }}
        </button>
        <p v-else-if="ear.on.value" class="ls1" role="status"><Icon name="mic" />{{ t('I am listening') }}</p>
        <button class="btn soft" @click="right">{{ t('It came out') }}</button><button
          class="btn soft"
          @click="wrong()"
        >
          {{ t('It did not') }}
        </button>
      </div>
    </template>
  </div>
</template>
<style scoped>
.wa {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
}
.band {
  position: relative;
  overflow: hidden;
  border-radius: 16px;
  background: #f6eeda;
  background-size: 420px;
  color: #17130f;
}
.belt {
  position: absolute;
  inset: 0;
  transition: transform 0.28s ease-out;
}
.one {
  position: absolute;
  top: 0;
}
.hd {
  position: absolute;
  inset: 0 auto 0 0;
  background: linear-gradient(90deg, #f6eeda 88%, #f6eeda00);
  fill: #17130f;
}
.hd line {
  stroke: #17130f;
  stroke-width: 1.3;
}
.nd {
  position: absolute;
  top: 8px;
  bottom: 8px;
  width: 34px;
  margin-left: -17px;
  border-radius: 12px;
  background: #e0870033;
}
</style>
