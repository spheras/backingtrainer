<script setup lang="ts">
import { t, tone } from '../core/i18n';
import { computed, ref } from 'vue';
import { settings } from '../core/state';
import { EFFECTS } from '../fx';
import { CURSORS, SCALE, GOES, HUES, PAPERS, TONES, colours, pageStyle, paperOf } from '../fx/looks';
import Icon from './Icon.vue';
import Sample from './Sample.vue';
import Toggle from './Toggle.vue';
/** How the stand looks while playing. The same controls in the settings and on the stand. */
defineProps<{ brief?: boolean }>();
const QUALITY = [
  ['auto', 'Auto'],
  ['low', 'Fast'],
  ['mid', 'Balanced'],
  ['high', 'Best'],
] as const;
const trying = ref(settings.fx !== 'none'),
  all = [{ id: 'none', name: 'None', note: 'Just the score', eats: false }, ...EFFECTS],
  now = computed(() => all.find((e) => e.id === settings.fx));
const why = computed(
  () =>
    ({
      auto: t('Starts at its best and comes down by itself if this device struggles.'),
      low: t('Effects with less detail. For modest phones, or to save battery.'),
      mid: t('A little less detail, almost as pretty.'),
      high: t('Always in full detail, even if it is a struggle.'),
    })[settings.quality],
);
const cols = computed(() => colours('names', paperOf(settings.paper)));
</script>
<template>
  <div class="see"><Sample /></div>
  <h3>{{ t('Paper') }}</h3>
  <div class="pp" role="group" :aria-label="t('Paper')">
    <button
      v-for="p in PAPERS"
      :key="p.id"
      :aria-pressed="settings.paper === p.id"
      :style="pageStyle(p)"
      @click="settings.paper = p.id"
    >
      <i
        ><svg viewBox="0 0 60 34">
          <path d="M4 9H56M4 14H56M4 19H56M4 24H56M4 29H56" stroke="currentColor" stroke-width=".7" />
          <ellipse cx="29" cy="21.5" rx="3.6" ry="2.6" transform="rotate(-20 29 21.5)" fill="currentColor" />
          <path d="M32.3 21V6" stroke="currentColor" /></svg></i
      >{{ t(p.name) }}
    </button>
  </div>
  <h3>{{ t('Colour of the notes') }}</h3>
  <div class="ch">
    <button
      v-for="h in HUES"
      :key="h.id"
      class="chip"
      :aria-pressed="settings.hue === h.id"
      @click="settings.hue = h.id"
    >
      {{ t(h.name) }}
    </button>
  </div>
  <p class="dim small">{{ t(HUES.find((h) => h.id === settings.hue)?.note ?? '') }}</p>
  <div v-if="settings.hue === 'names'" class="key" :style="{ background: paperOf(settings.paper).edge }">
    <b v-for="(n, i) in SCALE" :key="n" :style="{ color: cols[i] }">{{ tone(n) }}</b>
  </div>
  <h3>{{ t('Cursor') }}</h3>
  <div class="ch">
    <button
      v-for="[k, n] in CURSORS"
      :key="k"
      class="chip"
      :aria-pressed="settings.cursor === k"
      @click="settings.cursor = k"
    >
      {{ t(n) }}
    </button>
  </div>
  <template v-if="settings.cursor !== 'none'"
    ><div class="to" role="group" :aria-label="t('Colour of the cursor')">
      <button
        v-for="[k, n, c] in TONES"
        :key="k"
        :aria-label="t(n)"
        :aria-pressed="settings.tone === k"
        @click="settings.tone = k"
      >
        <i :style="{ background: c }" />
      </button>
    </div>
    <Toggle
      v-if="settings.cursor !== 'frame' && settings.cursor !== 'measure'"
      v-model="settings.tail"
      :label="t('Leave a trail behind')"
  /></template>
  <Toggle v-model="settings.lit" :label="t('Paint the note that sounds')" />
  <button class="exp" :aria-expanded="trying" @click="trying = !trying">
    <span class="grow"
      ><b>{{ t('Experimental') }}</b
      ><small class="dim">{{ t('Notes that evaporate, and other effects being tried out') }}</small></span
    ><Icon :name="trying ? 'minus' : 'plus'" />
  </button>
  <template v-if="trying">
    <h3>{{ t('Effect on the notes') }}</h3>
    <div class="ch fx">
      <button
        v-for="e in all"
        :key="e.id"
        class="chip"
        :aria-pressed="settings.fx === e.id"
        @click="settings.fx = e.id"
      >
        {{ t(e.name) }}
      </button>
    </div>
    <p class="dim small">{{ t(now?.note ?? '') }}</p>
    <template v-if="now?.eats"
      ><h3>{{ t('When the note goes') }}</h3>
      <div class="ch">
        <button
          v-for="[k, n] in GOES"
          :key="k"
          class="chip"
          :aria-pressed="settings.late === k"
          @click="settings.late = k"
        >
          {{ t(n) }}
        </button>
      </div></template
    >
    <template v-if="settings.fx !== 'none'"
      ><h3>{{ t('Quality') }}</h3>
      <div class="ch">
        <button
          v-for="[k, n] in QUALITY"
          :key="k"
          class="chip"
          :aria-pressed="settings.quality === k"
          @click="
            settings.quality = k;
            settings.detail = 1;
          "
        >
          {{ t(n) }}
        </button>
      </div>
      <p class="dim small">{{ why }}</p></template
    >
  </template>
  <Toggle
    v-if="!brief"
    v-model="settings.fps"
    :label="t('Show the frames per second')"
    :note="t('A number in the corner while you play')"
  />
</template>
<style scoped>
h3 {
  font-size: 18px;
  margin: 18px 0 8px;
}
.ch {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
p {
  margin: 8px 0 0;
}
.see {
  position: sticky;
  top: 8px;
  z-index: 2;
  margin-top: 12px;
  border-radius: 18px;
  box-shadow: 0 6px 18px #0006;
}
.pp {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(92px, 1fr));
  gap: 12px 10px;
}
.pp button {
  font-size: 15px;
  font-weight: 600;
  color: var(--dim);
  text-align: center;
}
.pp i {
  display: block;
  height: 58px;
  border-radius: 14px;
  margin-bottom: 5px;
  overflow: hidden;
  background: var(--page);
  color: var(--pen);
  box-shadow: inset 0 0 0 1px #ffffff1f;
}
.pp svg {
  display: block;
  width: 100%;
  height: 100%;
  background: var(--tile) 0 0/300px;
}
.pp [aria-pressed='true'] {
  color: var(--ink);
}
.pp [aria-pressed='true'] i {
  box-shadow:
    0 0 0 3px var(--bg2),
    0 0 0 6px var(--amber);
}
.exp {
  display: flex;
  align-items: center;
  gap: 12px;
  width: 100%;
  min-height: 56px;
  margin-top: 20px;
  padding: 12px 0;
  border-top: 1px solid var(--line);
  text-align: left;
}
.exp b {
  display: block;
  font-size: 18px;
}
.exp small {
  font-size: 15px;
}
.key {
  display: flex;
  justify-content: space-between;
  max-width: 420px;
  margin-top: 10px;
  padding: 8px 16px;
  border-radius: 12px;
}
.key b {
  font: 700 17px var(--display);
}
.to {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 10px 0 2px -4px;
}
.to button {
  width: 46px;
  height: 46px;
  display: grid;
  place-items: center;
}
.to i {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  box-shadow: inset 0 0 0 1px #0003;
}
.to [aria-pressed='true'] i {
  box-shadow:
    0 0 0 3px var(--bg2),
    0 0 0 6px var(--ink);
}
</style>
