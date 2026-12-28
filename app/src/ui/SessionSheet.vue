<script setup lang="ts">
import { computed, reactive } from 'vue';
import { lang, t } from '../core/i18n';
import type { Rating, Session } from '../core/types';
import { RATINGS } from '../core/practice';
import { cardOf } from '../core/coach';
import { addSession, dropSession, editSession, profile, sessions, toast } from '../core/state';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
import Toggle from './Toggle.vue';
/** A session, to look at it, put it right or delete it; without one, to write down some music made without the app */
const p = defineProps<{ session?: Session }>();
const emit = defineEmits<{ close: [] }>();
const s = p.session,
  pad = (n: number) => String(n).padStart(2, '0'),
  /** as `datetime-local` wants it */ local = (at: number) => {
    const d = new Date(at);
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  },
  was = { when: local(s?.at ?? Date.now()), minutes: s ? Math.max(1, Math.round(s.seconds / 60)) : 30 };
const f = reactive({
  ...was,
  piece: s?.piece ?? '',
  rating: s?.rating as Rating | undefined,
  note: s?.note ?? '',
  count: !s?.skip && !s?.unsure,
});
const mine = computed(() => {
  const ids = [...new Set(sessions.value.map((x) => x.piece))].filter((id) => cardOf(id));
  return ids
    .map((id) => ({ id, title: cardOf(id)!.title }))
    .sort((a, b) => a.title.localeCompare(b.title, lang.value));
});
const heard = computed(() => s?.takes?.findLast((x) => x.heard)?.heard),
  runs = computed(() => (s?.takes ?? []).slice(-12)),
  title = s ? (cardOf(s.piece)?.title ?? (s.title || t('Without the app'))) : t('Music without the app');
async function save() {
  const at = new Date(f.when).getTime(),
    // Seconds are kept when the minutes are not touched, and the moment too
    seconds = s && f.minutes === was.minutes ? s.seconds : Math.max(1, Math.min(600, f.minutes || 0)) * 60,
    when = s && f.when === was.when ? s.at : Math.min(Date.now(), Number.isFinite(at) ? at : Date.now());
  const x = {
    at: when,
    seconds,
    note: f.note.trim() || undefined,
    skip: f.count || s?.unsure ? undefined : true,
    // Saying how it went is saying that it was played
    unsure: (s?.unsure && !f.count && !f.rating) || undefined,
    rating: f.rating,
  };
  if (s) await editSession({ ...s, ...x });
  else
    await addSession({
      profile: profile.value!.id,
      piece: f.piece,
      title: cardOf(f.piece)?.title ?? '',
      rate: 1,
      from: 0,
      to: 0,
      completed: false,
      solo: false,
      loops: 0,
      manual: true,
      ...x,
    });
  emit('close');
}
async function drop() {
  emit('close');
  await dropSession(s!);
  toast('Session deleted', 'Undo', () => void addSession(s!));
}
const step = (d: number) => {
  f.minutes = Math.max(1, Math.min(600, (f.minutes || 0) + d));
};
</script>
<template>
  <Sheet :title="title" @close="emit('close')">
    <form tabindex="-1" autofocus @submit.prevent="save">
      <template v-if="s && !s.manual">
        <p class="dim facts">
          {{
            [
              s.completed ? t('From beginning to end') : t('Bars {0}–{1}', s.from + 1, s.to + 1),
              t('at {0}%', Math.round(s.rate * 100)),
              s.accuracy !== undefined && t('{0}% of the notes', Math.round(s.accuracy * 100)),
            ]
              .filter(Boolean)
              .join(' · ')
          }}
        </p>
        <p v-if="heard" class="dim small">
          {{
            t(
              'Heard: {0} right, {1} wrong, {2} missing, and {3} in doubt. The microphone makes mistakes too.',
              heard.ok,
              heard.wrong,
              heard.missing,
              heard.doubt,
            )
          }}
        </p>
        <ol v-if="runs.length > 1" class="runs">
          <li v-for="(x, i) in runs" :key="i" class="num">
            {{ x.whole ? t('Whole') : `${x.from + 1}–${x.to + 1}` }}
            <b>{{ Math.round(x.rate * 100) }} %</b><template v-if="x.n"> × {{ x.n }}</template>
          </li>
        </ol>
      </template>
      <label v-if="!s" class="l"
        >{{ t('What did you play?')
        }}<select v-model="f.piece">
          <option value="">{{ t('Something else') }}</option>
          <option v-for="m in mine" :key="m.id" :value="m.id">{{ m.title }}</option>
        </select></label
      >
      <label class="l">{{ t('When') }}<input v-model="f.when" type="datetime-local" /></label>
      <div class="l">
        <span id="mins">{{ t('Minutes') }}</span>
        <div class="row">
          <button type="button" class="btn soft round" :aria-label="t('5 minutes less')" @click="step(-5)">
            <Icon name="minus" /></button
          ><input
            v-model.number="f.minutes"
            type="number"
            min="1"
            max="600"
            aria-labelledby="mins"
            class="mins"
          /><button type="button" class="btn soft round" :aria-label="t('5 minutes more')" @click="step(5)">
            <Icon name="plus" />
          </button>
        </div>
      </div>
      <div v-if="s?.completed" class="l">
        {{ t('How it went') }}
        <div class="ch">
          <button
            v-for="(name, r) in RATINGS"
            :key="r"
            type="button"
            class="chip"
            :aria-pressed="f.rating === r"
            @click="f.rating = f.rating === r ? undefined : r"
          >
            {{ t(name) }}
          </button>
        </div>
      </div>
      <label class="l"
        >{{ t('Note')
        }}<textarea v-model="f.note" rows="2" maxlength="600" :placeholder="t('Only if you feel like it')" />
      </label>
      <Toggle
        v-if="s && !s.manual"
        v-model="f.count"
        :label="s.unsure ? t('I did play it') : t('Count it to know my level')"
        :note="
          s.unsure
            ? t('I do not know whether you played it or only listened: until you say so it does not count')
            : t('Turn it off if somebody else was playing')
        "
      />
      <div class="row end">
        <button v-if="s" type="button" class="btn soft" @click="drop">
          <Icon name="trash" />{{ t('Delete') }}</button
        ><button class="btn main grow">{{ s ? t('Save') : t('Add {0} min', f.minutes || 0) }}</button>
      </div>
    </form>
  </Sheet>
</template>
<style scoped>
.facts {
  margin: -8px 0 8px;
}
.runs {
  list-style: none;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 10px 0 0;
  padding: 0;
}
.runs li {
  padding: 4px 12px;
  border-radius: 14px;
  background: var(--card);
  font-size: 15px;
  color: var(--dim);
}
.runs b {
  color: var(--ink);
}
.l {
  display: block;
  font-weight: 600;
  margin-top: 16px;
}
.l > input,
.l > select,
.l > textarea,
.l > .row,
.l > .ch {
  margin-top: 6px;
}
textarea,
input[type='datetime-local'] {
  display: block;
  width: 100%;
  min-height: 50px;
  padding: 12px 16px;
  font: inherit;
  font-weight: 400;
  color: inherit;
  background: var(--bg2);
  border: 1.5px solid var(--line);
  border-radius: 14px;
  user-select: text;
  -webkit-user-select: text;
  resize: vertical;
}
.mins {
  flex: 1;
  text-align: center;
  font-size: 20px;
  font-weight: 700;
}
.ch {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.chip {
  background: var(--card2);
  color: var(--ink);
}
.chip[aria-pressed='true'] {
  background: var(--ink);
  color: var(--bg);
}
form {
  outline: none;
}
.end {
  margin-top: 20px;
}
form > .t {
  margin-top: 10px;
}
</style>
