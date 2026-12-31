<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { first } from '../core/further';
import { pace, pulses, signature, written } from '../core/filter';
import { t } from '../core/i18n';
import { go } from '../core/nav';
import { LEVELS } from '../core/practice';
import { anatomy, fastest } from '../core/skills';
import { pieces, profile } from '../core/state';
import { mmss } from '../core/time';
import type { PieceCard, PieceInfo } from '../core/types';
import { notable, others, VERSIONS } from '../core/versions';
import Beat from './Beat.vue';
import Icon from './Icon.vue';
import KeySignature from './KeySignature.vue';
import Level from './Level.vue';
/** What a work is, at a glance: an icon and a word for each thing, always in the same order, and only those that it has.
 * Touching one says it in a sentence. The golden ones lead to another place. */
const p = defineProps<{ card: PieceCard; info?: PieceInfo }>();
type Fact = { id: string; icon: string; word: string; say: string[]; go?: boolean };
/** The key of the score that will be read, which some instruments have transposed */
const keyName = computed(() => written(p.card.keyName, profile.value?.transpose ?? 0)),
  fifths = computed(() => signature(keyName.value)),
  alike = computed(() => others(p.card, pieces.value));
/** The word of a speed, without its numbers */
const word = (s: string) => t(s).split(',')[0]!;
const facts = computed<Fact[]>(() => {
  const c = p.card,
    info = p.info,
    out: Fact[] = [],
    add = (id: string, icon: string, word: string, say: string[], go = false) =>
      out.push({ id, icon, word, say, go });
  add('level', '', t(LEVELS[c.level]!), [
    t('Level {0} of 5: {1}.', c.level, t(LEVELS[c.level]!).toLowerCase()),
  ]);
  add('length', 'clock', mmss(c.duration), [
    t('It lasts {0}, played once from beginning to end.', mmss(c.duration)),
  ]);
  if (c.bpm)
    add('speed', 'metronome', word(pace(pulses(c))), [
      t('This is its speed. When you play it you can make it slower.'),
    ]);
  // How fast its notes come is what makes an exercise easy or hard
  const rush = c.made && info?.solo?.length ? Math.round(fastest(anatomy(info).long)) : 0;
  if (rush)
    add('rush', 'speed', t('Fast notes'), [t('Its notes are fast: {0}.', t('up to {0} a second', rush))]);
  if (c.keyName) add('key', 'sharp', t(keyName.value), [t('It is in {0}.', t(keyName.value))]);
  // What the card knows is there from the first moment, and only its sentence waits for the rest
  if (c.rounds)
    add(
      'round',
      'loop',
      t('Round and round'),
      info?.round
        ? [
            t(
              'It can be played round and round: at the end of bar {0} the band goes back to the beginning, without stopping, as many times as you like.',
              Math.round(info.round.to / ((info.meter[0] * 4) / info.meter[1])),
            ),
            ...(info.round.coda === 'ours'
              ? [
                  t(
                    'What comes after it, only the last time, is an ending of our arrangement and not of the tune.',
                  ),
                ]
              : []),
          ]
        : [],
    );
  if (c.duo)
    add('duo', 'people', t('Duet'), [
      t('For two: choose which part you play, and the other one plays along.'),
    ]);
  else if (c.alone) {
    if (!c.made)
      add('alone', 'user', t('No band'), [
        t('A score to play on your own: no accompaniment, and a metronome if you want it.'),
      ]);
  } else
    add(
      'band',
      'people',
      t(c.orchestra ? 'With an orchestra' : 'With a band'),
      info?.parts?.length
        ? [t('Playing with you: {0}.', info.parts.map((x) => t(x).toLowerCase()).join(', '))]
        : [],
    );
  const origin = first(c, info?.rights);
  if (origin) add('origin', 'music', t('Adaptation'), [t('Adaptation: the original is for {0}', t(origin))]);
  const name = notable(c),
    n = alike.value.length;
  if (name || n)
    add(
      'versions',
      'copies',
      name ? t(name) : t('{0} versions', n + 1),
      name ? [t(name) + (c.version?.kind === 'short' ? t(': only a part of the work') : '')] : [],
      !!n,
    );
  return out;
});
const open = ref(''),
  said = computed(() => facts.value.find((f) => f.id === open.value));
watch(
  () => p.card.id,
  () => (open.value = ''),
);
</script>
<template>
  <section class="fx" :aria-label="t('What this work is like')">
    <div class="g">
      <button
        v-for="f in facts"
        :key="f.id"
        :class="[f.id, { go: f.go }]"
        :aria-expanded="open === f.id"
        @click="open = open === f.id ? '' : f.id"
      >
        <span class="i"><Level v-if="f.id === 'level'" :n="card.level" /><Icon v-else :name="f.icon" /></span
        ><span class="d num">{{ f.word }}</span>
      </button>
    </div>
    <div v-if="said && (said.say.length || said.go)" class="say" role="status">
      <p v-for="s in said.say" :key="s">{{ s }}</p>
      <Beat v-if="said.id === 'speed'" :of="card" />
      <KeySignature v-if="said.id === 'key' && fifths !== null" :fifths="fifths" />
      <template v-if="said.id === 'versions' && alike.length"
        ><p class="dim">{{ t('Other versions of this work') }}</p>
        <button v-for="c in alike" :key="c.id" class="btn soft" @click="go({ piece: c.id })">
          {{ t(VERSIONS[c.version!.kind]) || c.title }}<Level :n="c.level" /><small class="num">{{
            mmss(c.duration)
          }}</small>
        </button></template
      >
    </div>
  </section>
</template>
<style scoped>
.fx {
  margin-top: 16px;
}
.g {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
}
.g button {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  min-width: 0;
  min-height: 72px;
  padding: 10px 3px 8px;
  border-radius: 16px;
  background: var(--card2);
  text-align: center;
}
.g [aria-expanded='true'] {
  background: rgb(var(--ink-rgb) / 24%);
}
.go {
  color: var(--gold);
}
.i {
  display: grid;
  place-items: center;
  height: 26px;
}
.i :deep(.lv) {
  transform: scale(1.5);
}
.d {
  display: grid;
  place-items: center;
  flex: 1;
  max-width: 100%;
  font-size: 14px;
  font-weight: 600;
  line-height: 1.15;
  overflow-wrap: break-word;
}
.say {
  margin-top: 8px;
  padding: 14px 16px;
  border-radius: 16px;
  background: var(--card2);
  font-size: 17px;
}
.say p + p {
  margin-top: 8px;
}
.say > :not(p) {
  margin-top: 10px;
}
.say .btn {
  width: 100%;
  background: rgb(var(--ink-rgb) / 12%);
}
@media (min-width: 700px) {
  .g {
    grid-template: none;
    grid-auto-flow: column;
    grid-auto-columns: 1fr;
    gap: 6px;
  }
}
</style>
