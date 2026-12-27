<script setup lang="ts">
import { computed, ref } from 'vue';
import { t } from '../core/i18n';
import { LADDERS, rungs, type Ladder } from '../core/ladder';
import { back, go, route } from '../core/nav';
import { profile } from '../core/state';
import { climbOf, practice, rungIn, trainedToday } from '../core/training';
import Icon from '../ui/Icon.vue';
import Teacher from '../ui/Teacher.vue';
import Climbing from '../ui/train/Climbing.vue';
import Meet from '../ui/train/Meet.vue';
import Rung from '../ui/train/Rung.vue';
/** The training of reading and of rhythm (docs/design/training.md): two ladders, and a few pages every day. “rhythm.7” is a rung, and
 *  “rhythm.7.new”, what is new in it. The pages themselves are read at the stand. */
const where = computed(() => {
  const [l, n, how] = (route.train ?? '').split('.'),
    at = rungIn(`${l}.${n}`);
  return at && { ...at, how };
});
const NAMES: Record<Ladder, string> = { rhythm: 'Rhythm', reading: 'Reading' },
  SAYS: Record<Ladder, string> = {
    rhythm: 'Whole scores, on the drum',
    reading: 'Whole scores, note after note',
  };
const shown = ref<Ladder>('rhythm');
const says = computed(() =>
  trainedToday.value
    ? trainedToday.value === 1
      ? t('One page today already. Another one?')
      : t('{0} pages today already. Well done!', trainedToday.value)
    : t(
        'Reading is learnt by reading, {0}. A few whole pages a day, and each thing when the one before is yours.',
        profile.value?.name ?? '',
      ),
);
</script>
<template>
  <Meet v-if="where?.how === 'new'" :key="route.train!" :ladder="where.ladder" :rung="where.rung" />
  <Rung v-else-if="where" :key="route.train!" :ladder="where.ladder" :rung="where.rung" />
  <div v-else class="screen">
    <div class="wide tr">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('Reading and rhythm, every day') }}</h1>
      </header>
      <Teacher class="tea" :text="says" head="book" :size="120" />
      <section v-for="l in LADDERS" :key="l" class="panel now">
        <p class="kick">{{ t(NAMES[l]) }} · {{ t('Rung {0} of {1}', climbOf(l).at, rungs(l).length) }}</p>
        <h2>{{ t(rungs(l)[climbOf(l).at - 1].title) }}</h2>
        <p class="dim">{{ t(SAYS[l]) }}</p>
        <Climbing :of="climbOf(l)" />
        <div class="acts">
          <button class="btn main big" @click="go(practice(l, climbOf(l).at))">
            <Icon name="play" />{{ t('Practise') }}</button
          ><button class="btn soft big" @click="go({ train: `${l}.${climbOf(l).at}` })">
            {{ t('See the rung') }}
          </button>
        </div>
      </section>
      <section class="panel all">
        <h2>{{ t('The whole ladder') }}</h2>
        <div class="seg" role="group">
          <button v-for="l in LADDERS" :key="l" :aria-pressed="shown === l" @click="shown = l">
            {{ t(NAMES[l]) }}
          </button>
        </div>
        <button
          v-for="(r, i) in rungs(shown)"
          :key="i"
          class="row"
          :class="{ on: i + 1 === climbOf(shown).at }"
          @click="go({ train: `${shown}.${i + 1}` })"
        >
          <span class="no num" :class="{ ok: i + 1 < climbOf(shown).at }"
            ><Icon v-if="i + 1 < climbOf(shown).at" name="check" :size="20" /><template v-else>{{
              i + 1
            }}</template></span
          ><span class="grow"
            ><b>{{ t(r.title) }}</b></span
          ><Icon name="next" :size="20" />
        </button>
      </section>
    </div>
  </div>
</template>
<style scoped>
.tr {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
  align-items: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
  line-height: 1.12;
}
h2 {
  font-size: 24px;
}
.panel {
  margin: 0;
}
.kick {
  margin-bottom: 6px;
  color: var(--gold);
  font-weight: 600;
}
.now .dim {
  margin: 4px 0 14px;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
}
.acts .btn {
  flex: 1 1 auto;
}
.seg {
  margin: 10px 0 4px;
}
.seg button {
  min-height: 46px;
}
.row {
  width: 100%;
  min-height: 56px;
  text-align: left;
}
.row b {
  font-weight: 600;
}
.row svg {
  flex: none;
}
.on b {
  color: var(--gold);
}
.no {
  display: grid;
  flex: none;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--card2);
  font-weight: 700;
}
.no.ok {
  color: var(--leaf);
}
@media (min-width: 900px) {
  .tr {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }
  header,
  .tea,
  .all {
    grid-column: 1 / -1;
  }
}
</style>
