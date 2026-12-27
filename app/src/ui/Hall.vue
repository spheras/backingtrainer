<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import { dated } from '../core/coach';
import { attend, desk, enrolled, HEAD, standing } from '../core/teacher';
import { go } from '../core/nav';
import { teachers, type Teacher } from '../core/teachers';
import Face from './Face.vue';
import Desk from './Desk.vue';
import Icon from './Icon.vue';
import Maestro from './Maestro.vue';
/** The hall of the academy: a door for each teacher one is enrolled with, and the desk of the head, who enrols */
const free = computed(() => teachers.value.some((x) => !enrolled.value.includes(x)));
/** One thing about each class, the one that matters most before going in */
function news(x: Teacher): string {
  const s = standing(x);
  if (s.free) return t('Day off today');
  if (s.done) return t('Today’s class is done');
  if (s.owed) return t('There is homework');
  return s.last ? t('Last class: {0}', dated(s.last)) : t('The first class awaits you');
}
</script>
<template>
  <Desk v-if="desk" />
  <div v-else class="wide hall">
    <h1>{{ enrolled.length > 1 ? t('Who do you have class with?') : t('Your classes') }}</h1>
    <div class="doors">
      <button v-for="x in enrolled" :key="x.id" class="door press" :data-id="x.id" @click="attend(x)">
        <span class="room"><Face :who="x.id" stage pose="hold" /></span
        ><span class="plate"
          ><b>{{ x.name }}</b
          ><em>{{ x.instrument.title }}</em
          ><small>{{ news(x) }}</small></span
        >
      </button>
    </div>
    <section class="office">
      <span class="fig"><Maestro pose="book" /></span>
      <div class="tx">
        <h2>{{ HEAD }}</h2>
        <p>
          {{
            free
              ? t('Come to my desk to enrol in another class, or to leave one.')
              : t('Each teacher comes with their library. You can add more in Settings.')
          }}
        </p>
        <div class="acts">
          <button class="btn soft" @click="go({ theory: '' })">
            <Icon name="class" />{{ t('Reading and theory') }}
          </button>
          <button v-if="free" class="btn main" @click="desk = { to: 'in' }">
            <Icon name="plus" />{{ t('Enrol in another class') }}</button
          ><button class="btn soft" @click="desk = { to: 'out' }">{{ t('Leave a class') }}</button>
        </div>
      </div>
    </section>
  </div>
</template>
<style scoped>
.hall {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
  align-content: start;
}
h1 {
  font-size: clamp(28px, 5vw, 40px);
}
h2 {
  font-size: 22px;
}
.doors {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 10px;
  justify-content: center;
}
.door {
  flex: 1 1 130px;
  max-width: 240px;
  text-align: center;
}
/* Whoever teaches is seen through the door, against the light of the room */
.room {
  display: grid;
  align-items: end;
  padding: 26% 8% 0;
  border: 7px solid var(--card2);
  border-bottom: 0;
  border-radius: 999px 999px 0 0;
  background: linear-gradient(170deg, var(--amber), var(--coral));
  overflow: hidden;
  contain: paint;
}
.plate {
  position: relative;
  display: grid;
  gap: 2px;
  padding: 14px 10px 16px;
  border-radius: 0 0 24px 24px;
  background: var(--card);
}
b {
  font: 700 24px/1.1 var(--display);
}
em {
  font-style: normal;
  font-weight: 600;
  color: var(--amber);
}
small {
  font-size: 16px;
  line-height: 1.3;
  color: var(--dim);
}
.office {
  display: flex;
  align-items: flex-end;
  gap: 18px;
  margin-top: 18px;
  padding: 18px 20px 0;
  border-radius: 28px;
  background: var(--bg2);
}
.fig {
  flex: none;
  width: clamp(92px, 24vw, 170px);
}
.tx {
  flex: 1;
  min-width: 0;
  align-self: center;
  display: grid;
  gap: 10px;
  padding-bottom: 18px;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn {
  max-width: 100%;
  padding-inline: 18px;
  white-space: normal;
}
@media (max-width: 479px) {
  .office {
    gap: 12px;
    padding-inline: 14px;
  }
}
@media (min-width: 700px) {
  .doors {
    justify-content: start;
  }
}
</style>
