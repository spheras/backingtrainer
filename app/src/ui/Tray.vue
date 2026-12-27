<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, nextTick, ref, watch } from 'vue';
import type { MarkKind } from '../core/types';
import { kids } from '../core/state';
import { positionsOf } from '../core/notes';
import { pitch } from '../core/teacher';
import { called } from '../core/teachers';
import { circle, stamp } from '../core/strokes';
import { LEADS } from '../fx/looks';
import Icon from './Icon.vue';
import NoteCard from './NoteCard.vue';
import Sheet from './Sheet.vue';
import { hearing } from './hearing';
import { KID_TOOLS, TOOLS, type Jotter } from './jotter';
/** The pencil case: what can be written on the score, and what can be done with what is written */
const p = defineProps<{ jot: Jotter }>();
defineEmits<{ done: [] }>();

/** the note whose position is being looked at */
const looking = ref<number | null>(null),
  ear = hearing();
const now = computed(() => [...TOOLS, ...KID_TOOLS].find((x) => x.kind === p.jot.tool)!),
  text = computed(() => p.jot.mark?.text ?? (p.jot.mark ? '' : (p.jot.said[p.jot.tool] ?? ''))),
  words = computed(() => p.jot.tool === 'text' || p.jot.tool === 'finger'),
  hint = computed(() =>
    p.jot.mark && !kids.value
      ? t('Move it with the arrows')
      : !p.jot.at || !words.value
        ? t('Tap a note')
        : p.jot.tool === 'text'
          ? t('Write a word or two')
          : p.jot.offers.length
            ? t('Choose the fingering')
            : t('Write the fingering'),
  );
const NAMES: Record<string, string> = {
  '’': 'Breath',
  '(’)': 'Breath only if it is needed',
  'N.B.': 'No breath',
  '♯': 'Sharp',
  '♭': 'Flat',
  '♮': 'Natural',
};
/** What is on the buttons is drawn by the same hand that writes on the score */
function art(kind: MarkKind, s = '') {
  if (kind === 'ring')
    return { box: '-13 -11 26 22', d: circle(0, 0, 11, 9, 3), fat: 1.7, w: 26, h: 22, note: true };
  const k = kind === 'text' || kind === 'finger' ? 11 : 10,
    g = stamp({ kind }, s, k, 11);
  if (!g) return null;
  const w = g.w + 6,
    h = g.h + 6;
  return { box: `${-w / 2} ${-g.h - 3} ${w} ${h}`, d: g.d, fat: Math.max(1.5, g.fat * k), w, h, note: false };
}
const FACE: Partial<Record<MarkKind, string>> = { finger: '1+1', text: 'abc' };
const tools = computed(() =>
  TOOLS.map((x) => ({ ...x, art: art(x.kind, FACE[x.kind] ?? p.jot.said[x.kind]) })),
);
const chips = computed(() =>
  (now.value.kind === 'finger' ? p.jot.offers : ((now.value as (typeof TOOLS)[number]).chips ?? [])).map(
    (c) => ({
      c,
      name: NAMES[c] ? t(NAMES[c]) : now.value.kind === 'finger' ? called(c) : t(c),
      art: art(now.value.kind, now.value.kind === 'finger' ? called(c).replace(/ \+ /g, '+') : t(c)),
    }),
  ),
);

const field = ref<HTMLInputElement>(),
  own = computed(() => (chips.value.some((c) => c.c === text.value) ? '' : text.value));
watch(
  () => [p.jot.at, p.jot.tool, p.jot.mark?.id],
  async () => {
    await nextTick();
    if (field.value) field.value.value = own.value;
    if (p.jot.tool === 'text' && p.jot.at && !p.jot.mark) field.value?.focus();
  },
  { immediate: true },
);
function typed(e: Event) {
  const el = e.target as HTMLInputElement;
  if (el.value.trim() !== own.value) p.jot.say(el.value);
}
function quit() {
  field.value!.value = own.value;
  field.value!.blur();
}
</script>
<template>
  <footer class="tray" :class="{ kid: kids }" role="toolbar" :aria-label="t('Write on the score')">
    <p class="cap" role="status">
      <b>{{ t(now.name) }}</b> {{ hint }}
    </p>
    <div v-if="!kids" class="opts">
      <button
        v-if="p.jot.tool === 'finger' && jot.sounding && positionsOf(jot.sounding).length"
        class="ch"
        @click="looking = jot.sounding"
      >
        {{ t('See the position') }}
      </button>
      <button
        v-for="c in chips"
        :key="c.c"
        class="ch"
        :aria-label="c.name"
        :aria-pressed="text === c.c"
        @click="jot.say(c.c)"
      >
        <svg v-if="c.art" :viewBox="c.art.box" :width="c.art.w" :height="c.art.h">
          <path :d="c.art.d" :stroke-width="c.art.fat" /></svg
        ><template v-else>{{ c.name }}</template>
      </button>
      <input
        v-if="words && jot.at"
        ref="field"
        type="text"
        enterkeyhint="done"
        autocomplete="off"
        autocapitalize="off"
        :maxlength="jot.tool === 'text' ? 24 : 12"
        :aria-label="t(now.name)"
        :placeholder="jot.tool === 'finger' && jot.offers.length ? t('Another…') : t('Write here')"
        @change="typed"
        @keydown.enter="field!.blur()"
        @keydown.esc.stop.prevent="quit"
      /><span class="leads" role="group" :aria-label="t('Colour of the pencil')"
        ><button
          v-for="[id, name] in LEADS"
          :key="id"
          :aria-label="t(name)"
          :aria-pressed="jot.lead === id"
          @click="jot.tint(id)"
        >
          <i :class="id" /></button
      ></span>
    </div>
    <div class="low">
      <div class="tools">
        <template v-if="kids"
          ><button
            v-for="k in KID_TOOLS"
            :key="k.kind"
            class="big"
            :aria-pressed="jot.tool === k.kind"
            @click="jot.pick(k.kind, k.color)"
          >
            <svg v-if="k.kind === 'ring'" viewBox="-13 -11 26 22" width="38" height="32">
              <ellipse rx="4.6" ry="3.4" transform="rotate(-20)" />
              <path :class="k.color" :d="circle(0, 0, 11, 9, 3)" stroke-width="2" /></svg
            ><svg v-else :viewBox="art(k.kind, '’')!.box" width="38" height="32" :class="k.kind">
              <path :class="k.color" :d="art(k.kind, '’')!.d" stroke-width="2.6" /></svg
            >{{ t(k.name) }}
          </button></template
        ><template v-else
          ><button
            v-for="x in tools"
            :key="x.kind"
            :aria-label="t(x.name)"
            :title="t(x.name)"
            :aria-pressed="jot.tool === x.kind"
            @click="jot.pick(x.kind)"
          >
            <svg
              v-if="x.art"
              :viewBox="x.art.box"
              :width="Math.min(x.art.w, 40)"
              :height="Math.min(x.art.h, 32)"
            >
              <ellipse v-if="x.art.note" rx="4.4" ry="3.2" transform="rotate(-20)" />
              <path :d="x.art.d" :stroke-width="x.art.fat" />
            </svg></button
        ></template>
      </div>
      <div class="acts">
        <template v-if="!kids"
          ><button :aria-label="t('Move to the note before')" :disabled="!jot.at" @click="jot.move(-1)">
            <Icon name="back" /></button
          ><button :aria-label="t('Move to the note after')" :disabled="!jot.at" @click="jot.move(1)">
            <Icon name="next" /></button
        ></template>
        <button :aria-label="t('Delete this mark')" :disabled="!jot.mark" @click="jot.erase()">
          <Icon name="trash" /></button
        ><button :aria-label="t('Undo')" :disabled="!jot.can[0]" @click="jot.undo()">
          <Icon name="undo" /></button
        ><button v-if="!kids" :aria-label="t('Redo')" :disabled="!jot.can[1]" @click="jot.redo()">
          <Icon name="redo" /></button
        ><button class="ok" @click="$emit('done')">{{ t('Done') }}</button>
      </div>
    </div>
    <Sheet v-if="looking !== null" :title="pitch(looking)" @close="looking = null">
      <NoteCard :midi="looking" :ear="ear" />
    </Sheet>
  </footer>
</template>
<style scoped>
.tray {
  position: absolute;
  left: 50%;
  bottom: calc(14px + var(--sb));
  transform: translateX(-50%);
  display: grid;
  justify-items: center;
  gap: 8px;
  width: max-content;
  max-width: calc(100% - 12px);
  padding: 10px 12px 12px;
  border-radius: 28px;
  background: #17212b;
  color: #f7f0e1;
  box-shadow: 0 8px 30px #0005;
  animation: rise 0.3s var(--ease);
  z-index: 3;
}
.night .tray {
  background: linear-gradient(#ffffff2e 0 0), var(--edge);
}
.cap {
  font-size: 15px;
  line-height: 1.2;
  color: #f7f0e1b8;
}
.cap b {
  color: #f7f0e1;
  margin-right: 6px;
}
.opts,
.low {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 6px;
}
.low {
  gap: 6px 18px;
}
.tools,
.acts,
.leads {
  display: flex;
  align-items: center;
}
.leads {
  margin-left: 6px;
}
button {
  display: grid;
  place-items: center;
  min-width: 48px;
  min-height: 48px;
  border-radius: 16px;
  flex: none;
}
svg {
  fill: none;
  stroke: currentColor;
  stroke-linecap: round;
  stroke-linejoin: round;
}
svg ellipse {
  fill: currentColor;
  stroke: none;
}
.ch {
  min-height: 44px;
  padding: 0 8px;
  background: #ffffff1c;
  font-weight: 600;
}
.tools [aria-pressed='true'],
.ch[aria-pressed='true'] {
  background: var(--amber);
  color: #2a1c04;
}
.leads button {
  min-width: 42px;
  min-height: 44px;
}
.leads i {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: radial-gradient(currentColor 47%, var(--edge) 52%);
}
.leads [aria-pressed='true'] i {
  box-shadow:
    0 0 0 3px #17212b,
    0 0 0 6px var(--amber);
}
.ok {
  padding: 0 20px;
  margin-left: 6px;
  border-radius: 24px;
  background: #ffffff24;
  font-weight: 600;
}
input[type='text'] {
  width: 150px;
  min-height: 44px;
  padding: 0 14px;
  background: #ffffff14;
  border-color: #ffffff3a;
  color: inherit;
  font-size: 16px;
}
input::placeholder {
  color: #f7f0e1a8;
}
button:active {
  transform: scale(0.94);
}
.kid {
  bottom: calc(84px + var(--sb));
  background: #fff;
  color: #17324d;
  box-shadow: 0 6px 0 #17324d24;
}
.kid .cap {
  color: #4a6780;
  font-size: 17px;
}
.kid .cap b {
  color: #17324d;
}
.kid .big {
  min-width: 100px;
  min-height: 76px;
  padding: 6px 10px;
  border-radius: 22px;
  font: 700 17px var(--display);
}
.kid .tools {
  gap: 6px;
}
.kid button:not(.big, .ok) {
  min-width: 58px;
  min-height: 58px;
}
.kid .ok {
  min-height: 58px;
  border-radius: 29px;
  padding: 0 26px;
  background: var(--coral);
  color: var(--on);
  font: 700 20px var(--display);
}
@media (max-height: 480px) {
  .tray {
    bottom: calc(6px + var(--sb));
    gap: 4px;
    padding: 6px 12px;
  }
  .kid {
    bottom: calc(18px + var(--sb));
  }
  .kid .big {
    min-height: 58px;
    display: flex;
    gap: 6px;
  }
}
@media (max-width: 420px) {
  .tray {
    padding-inline: 6px;
  }
}
@keyframes rise {
  from {
    transform: translate(-50%, 40px);
    opacity: 0;
  }
}
</style>
