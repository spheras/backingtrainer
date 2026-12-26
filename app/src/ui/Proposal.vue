<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { another, play, reason, speedOf } from '../core/coach';
import { pieces } from '../core/state';
import type { Offer } from '../core/tutor';
import { mmss } from '../core/time';
import { engine } from '../audio/engine';
import Cover from './Cover.vue';
import Icon from './Icon.vue';
import Level from './Level.vue';
/** One of the proposals of the tutor: what, why, and a way out */
const p = defineProps<{ offer: Offer; big?: boolean; label: string }>();
const emit = defineEmits<{ open: []; why: []; more: [] }>();
const card = computed(() => pieces.value.find((c) => c.id === p.offer.piece)!),
  speed = computed(() => Math.round(speedOf(p.offer) * 100));
function go() {
  void engine().unlock();
  play(p.offer);
}
</script>
<template>
  <article class="pr" :class="{ big }">
    <button class="what press" :aria-label="`${label}: ${card.title}`" @click="emit('open')">
      <span class="art"><Cover :card="card" :wide="big" /></span
      ><span class="tx"
        ><small>{{ label }}</small
        ><strong>{{ card.title }}</strong
        ><span class="m"
          ><Level :n="card.level" /><span class="by">{{ t(card.composer) }}</span
          ><span class="num">{{ mmss(card.duration) }}</span></span
        ></span
      >
    </button>
    <button class="why" @click="emit('why')">
      {{ reason(offer) }} <b>{{ t('Why?') }}</b>
    </button>
    <div class="acts">
      <button
        class="btn go"
        :class="big ? 'main' : 'soft'"
        :aria-label="t('Play {0}', card.title)"
        @click="go"
      >
        <Icon name="play" />{{ t('Play') }}<span v-if="speed !== 100" class="num at">{{ speed }} %</span>
      </button>
      <button v-if="offer.others" class="btn soft" @click="another(offer)">
        {{ t('Another one') }}</button><button
        class="btn soft round"
        :aria-label="t('More options')"
        @click="emit('more')"
      >
        <Icon name="more" />
      </button>
    </div>
  </article>
</template>
<style scoped>
.pr {
  display: flex;
  flex-direction: column;
  background: var(--card);
  border-radius: 24px;
  padding: 14px 16px 16px;
}
.what {
  display: flex;
  gap: 14px;
  align-items: center;
  text-align: left;
}
.art {
  flex: none;
  width: 84px;
  height: 84px;
  border-radius: 16px;
  overflow: hidden;
  contain: paint;
}
.tx {
  display: grid;
  gap: 3px;
  min-width: 0;
}
small {
  color: var(--amber);
  font-weight: 600;
  font-size: 15px;
}
strong {
  font: 700 20px/1.12 var(--display);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.m {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--dim);
  font-size: 15px;
  white-space: nowrap;
  min-width: 0;
}
.by {
  overflow: hidden;
  text-overflow: ellipsis;
}
.why {
  flex: 1;
  min-height: 44px;
  margin: 8px 0 10px;
  text-align: left;
}
.why b {
  color: var(--amber);
  font-weight: 600;
  white-space: nowrap;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.acts .btn {
  padding: 0 17px;
  gap: 8px;
}
.acts .round {
  padding: 0;
}
.go {
  flex: 1 0 auto;
}
.at {
  opacity: 0.75;
}
.big {
  padding: 0 0 18px;
  overflow: hidden;
}
.big .what {
  position: relative;
  display: block;
}
.big .art {
  display: block;
  width: 100%;
  height: clamp(180px, 27vh, 270px);
  border-radius: 0;
}
.big .tx {
  position: absolute;
  inset: auto 0 0;
  padding: 70px 20px 14px;
  background: linear-gradient(#07161c00, #07161cd9);
}
.big strong {
  font-weight: 800;
  font-size: clamp(26px, 4.4vw, 38px);
}
.big .m {
  color: #dbe6e6;
}
.big .why {
  margin: 12px 20px 12px;
  font-size: 18px;
}
.big .acts {
  padding: 0 16px;
}
.go.soft :deep(svg) {
  color: var(--coral);
}
</style>
