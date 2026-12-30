<script setup lang="ts">
import { lang, plural, t } from '../core/i18n';
import { computed, nextTick, ref, shallowRef } from 'vue';
import type { Profile } from '../core/types';
import { THEMES } from '../core/themes';
import {
  childish,
  enter,
  kids,
  offline,
  pieces,
  profile,
  profiles,
  removeProfile,
  restock,
  saveProfile,
  saveTutor,
  settings,
  speaker,
  toast,
  tutorPrefs,
} from '../core/state';
import { backup, checkBackup, compare, restore, type Backup } from '../core/db';
import { joined } from '../core/exam';
import { alike } from '../core/studied';
import { together } from '../core/hero';
import type { Merge } from '../core/history';
import { saveFile } from '../core/save';
import { canStore, download } from '../core/content';
import { keepAll } from '../core/libraries';
import { home, tab } from '../core/nav';
import { enrolled } from '../core/teacher';
import { teacher, teachers } from '../core/teachers';
import { DRAWN, IMAGINED, PAINTERS } from '../core/portraits';
import { built, canCheck, check, newer, renew, standalone } from '../core/pwa';
import { DRUMS } from '../ui/drums';
import Icon from '../ui/Icon.vue';
import Install from '../ui/Install.vue';
import Sheet from '../ui/Sheet.vue';
import Instruments from '../ui/Instruments.vue';
import Toggle from '../ui/Toggle.vue';
import Overall from '../ui/Overall.vue';
import Slider from '../ui/Slider.vue';
import ProfileForm from '../ui/ProfileForm.vue';
import Graphics from '../ui/Graphics.vue';
import Libraries from '../ui/Libraries.vue';
import SpeakerSheet from '../ui/SpeakerSheet.vue';
const sheet = ref<'' | 'new' | 'edit' | 'speaker' | 'drop' | 'credits'>(''),
  getting = ref(''),
  stopIt = ref(false),
  file = ref<HTMLInputElement>();
const looking = ref(false),
  version = built.toLocaleString(lang.value, {
    day: 'numeric',
    month: 'long',
    hour: '2-digit',
    minute: '2-digit',
  });
async function look() {
  looking.value = true;
  const x = await check();
  looking.value = false;
  if (!x)
    toast(x === null ? 'It could not be checked. Is there a connection?' : 'You have the latest version');
}
const left = computed(() => pieces.value.filter((p) => !offline.value.has(p.id))),
  mb = computed(() => Math.round(left.value.reduce((a, p) => a + p.size, 0) / 1e6));
async function change(p: Profile) {
  await enter(p);
  await nextTick(); // the first page is another one for children, and for whoever goes without a teacher
  tab(home.value);
}
async function getAll() {
  stopIt.value = false;
  const l = left.value;
  // All of it was asked for: nothing is to be thrown away to make room for the rest
  for (const id of new Set(l.map((p) => p.library))) if (id) await keepAll(id);
  for (let i = 0; i < l.length && !stopIt.value; i++) {
    getting.value = t('{0} of {1}', i + 1, l.length);
    try {
      await download(l[i]);
      offline.value = new Set([...offline.value, l[i].id]);
    } catch {
      toast(t('The download was cut off. What is already here is kept.'));
      break;
    }
  }
  await restock(); // there may have been no room for some
  getting.value = '';
}
async function save() {
  await saveFile(
    `tutti-${new Date().toISOString().slice(0, 10)}.json`,
    JSON.stringify(await backup()),
    'application/json',
  );
}
/** What was read from a file, and what it would change, until it is confirmed */
const copy = shallowRef<{ b: Backup; m: Merge }>(),
  /** Scores with marks in it */ written = computed(
    () =>
      new Set(copy.value?.b.marks?.filter((s) => s.marks.some((m) => !('gone' in m))).map((s) => s.piece))
        .size,
  );
async function load(e: Event) {
  const f = (e.target as HTMLInputElement).files?.[0];
  if (!f) return;
  try {
    const b = checkBackup(JSON.parse(await f.text()));
    copy.value = { b, m: await compare(b) };
  } catch (x) {
    toast(x instanceof SyntaxError ? t('That file is not a Tutti Academy copy') : (x as Error).message);
  }
  (e.target as HTMLInputElement).value = '';
}
async function join() {
  const { b } = copy.value!;
  copy.value = undefined;
  try {
    await restore(b);
    for (const p of b.profiles) {
      const here = profiles.value.find((x) => x.id === p.id);
      // What was won on either side stays won
      await saveProfile(
        here
          ? {
              ...p,
              exams: joined(here.exams, p.exams),
              games: here.games || p.games ? together(here.games, p.games) : undefined,
              academy: alike(here.academy, p.academy),
              prizes: here.prizes || p.prizes ? { ...p.prizes, ...here.prizes } : undefined,
            }
          : p,
      );
    }
    await enter(profiles.value.find((p) => p.id === profile.value?.id) ?? profiles.value[0]);
    toast(t('Copy restored'));
  } catch (x) {
    toast((x as Error).message);
  }
}
async function full() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
  } catch {
    toast(t('This browser does not allow full screen'));
  }
}
</script>
<template>
  <div class="screen">
    <div class="mid">
      <h1>{{ t('Settings') }}</h1>
      <section class="panel">
        <h2>{{ t('Who is playing') }}</h2>
        <div class="ps">
          <button
            v-for="p in profiles"
            :key="p.id"
            class="p press"
            :aria-pressed="p.id === profile?.id"
            @click="p.id === profile?.id ? (sheet = 'edit') : change(p)"
          >
            <i :style="{ background: p.color }">{{ p.name[0]?.toUpperCase() }}</i><b>{{ p.name }}</b
            ><small>{{
              p.id === profile?.id ? t('Edit') : p.kids ? t('For children') : t('Switch')
            }}</small></button
          ><button class="p press" @click="sheet = 'new'">
            <i class="add"><Icon name="plus" /></i><b>{{ t('Someone else') }}</b
            ><small>&nbsp;</small>
          </button>
        </div>
      </section>
      <section class="panel">
        <Toggle
          :model-value="kids"
          :label="t('Children’s mode')"
          :note="t('Big buttons, stars and note names')"
          @update:model-value="childish($event)"
        /><Toggle
          v-if="teacher"
          :model-value="!tutorPrefs.off"
          :label="
            kids
              ? t('With a teacher: {0}', teacher.name)
              : enrolled.length
                ? t('With a teacher: {0}', enrolled.map((x) => x.name).join(', '))
                : t('With a teacher')
          "
          :note="
            kids
              ? t('Short classes, one thing at a time, and stickers')
              : t('A class prepared for you every day. It is all worked out on this device.')
          "
          @update:model-value="saveTutor({ off: !$event, free: undefined })"
        />
        <template v-if="(kids || tutorPrefs.off) && teachers.length > +!!teacher"
          ><h3>{{ t('Your instrument') }}</h3>
          <Instruments
        /></template>
        <p v-else-if="!kids && !teacher" class="dim">
          {{ t('Each teacher comes with their library. You can add one below, in Libraries.') }}
        </p>
      </section>
      <section class="panel">
        <h2>{{ t('Sound') }}</h2>
        <Overall />
        <button class="it" @click="sheet = 'speaker'">
          <Icon name="speaker" /><span class="grow"
            ><b>{{ t('Speaker: {0}', t(speaker.name)) }}</b
            ><small>{{
              speaker.delay === null
                ? t('Automatic delay. Adjust it if you use Bluetooth.')
                : t('Delay of {0} ms', Math.round(speaker.delay * 1000))
            }}</small></span
          >
        </button>
        <Toggle
          v-model="settings.ear"
          :label="t('Listen to me play')"
          :note="t('With the microphone, to tell you which notes came out. Nothing leaves this device.')"
        /><Toggle
          v-if="settings.ear"
          v-model="settings.lab"
          :label="t('Let me save the recordings')"
          :note="t('A button after each take, to send it to whoever improves the app')"
        />
        <Toggle
          v-model="settings.keepAwake"
          :label="t('Keep the screen on')"
          :note="t('While the app is open. After half an hour of silence, untouched, it rests.')"
        />
      </section>
      <section class="panel">
        <h2>{{ t('Score') }}</h2>
        <label class="vol"
          >{{ t('Size of the notes')
          }}<Slider
            :label="t('Size of the notes')"
            :min="70"
            :max="170"
            :step="10"
            :model-value="Math.round(settings.zoom * 100)"
            @update:model-value="settings.zoom = $event / 100" /></label
        ><Toggle v-if="!kids" v-model="settings.names" :label="t('Note names')" />
      </section>
      <section class="panel">
        <h2>{{ t('What rhythms are struck on') }}</h2>
        <div class="dm" role="group" :aria-label="t('What rhythms are struck on')">
          <button
            v-for="(x, k) in DRUMS"
            :key="k"
            :aria-pressed="settings.drum === k"
            @click="settings.drum = k"
          >
            <img :src="x.src" alt="" />{{ t(x.name) }}
          </button>
        </div>
        <Toggle
          v-model="settings.struck"
          :label="t('It sounds when it is struck')"
          :note="t('Except through a wireless speaker, where it would come late')"
        />
        <Toggle
          v-model="settings.lengths"
          :label="t('On the drum, the length counts too')"
          :note="
            t(
              'Each note is held down for as long as it lasts. Without this, it is enough to strike it in time.',
            )
          "
        />
      </section>
      <section class="panel gfx">
        <h2>{{ lang === 'es' ? 'Idioma' : 'Language · Idioma' }}</h2>
        <div class="row" style="flex-wrap: wrap; gap: 8px">
          <button
            v-for="[k, n] in [
              ['auto', t('Same as the browser')],
              ['es', 'Español'],
              ['en', 'English'],
            ] as const"
            :key="k"
            class="chip"
            :aria-pressed="settings.lang === k"
            @click="settings.lang = k"
          >
            {{ n }}
          </button>
        </div>
      </section>
      <section class="panel gfx">
        <h2>{{ t('Looks and performance') }}</h2>
        <template v-if="!kids"
          ><h3>{{ t('Background') }}</h3>
          <div class="th" role="group" :aria-label="t('Background')">
            <button
              v-for="x in THEMES"
              :key="x.id"
              :aria-pressed="settings.theme === x.id"
              @click="settings.theme = x.id"
            >
              <i :style="{ background: x.bg, color: x.ink }"
                ><b :style="{ background: x.card }" /><b
                  v-for="c in x.lit"
                  :key="c"
                  :style="{ background: c }" /></i
              ><span :style="{ fontFamily: x.font && `'${x.font}'` }">{{ t(x.name) }}</span>
            </button>
          </div></template
        >
        <Graphics />
      </section>
      <section v-if="!kids" class="panel">
        <h2>{{ t('To know more') }}</h2>
        <Toggle
          v-model="settings.further"
          :label="t('Links to Wikipedia and YouTube')"
          :note="t('On the page of each work. They open outside the app, and children never see them.')"
        />
      </section>
      <Libraries v-if="!kids" />
      <section class="panel">
        <h2>{{ t('On this device') }}</h2>
        <button v-if="newer" class="it" @click="renew()">
          <Icon name="spark" /><span class="grow"
            ><b>{{ t('Update now') }}</b
            ><small>{{ t('There is a new version') }}</small></span
          ></button
        ><button v-else-if="canCheck" class="it" :disabled="looking" @click="look">
          <Icon name="loop" /><span class="grow"
            ><b>{{ looking ? t('Looking for it…') : t('Look for a new version') }}</b
            ><small>{{ t('Version of {0}', version) }}</small></span
          >
        </button>
        <Install v-slot="{ go }">
          <button class="it" @click="go">
            <Icon name="download" /><span class="grow"
              ><b>{{ t('Install the app') }}</b
              ><small>{{ t('With its own icon and full screen') }}</small></span
            >
          </button>
        </Install>
        <button v-if="!standalone" class="it" @click="full">
          <Icon name="full" /><span class="grow"
            ><b>{{ t('Full screen') }}</b></span
          >
        </button>
        <template v-if="canStore()"
          ><button v-if="getting" class="it" @click="stopIt = true">
            <Icon name="close" /><span class="grow"
              ><b class="num">{{ t('Downloading {0}', getting) }}</b
              ><small>{{ t('Tap to stop') }}</small></span
            ></button
          ><button v-else-if="left.length" class="it" @click="getAll">
            <Icon name="download" /><span class="grow"
              ><b>{{ t('Download every piece') }}</b
              ><small>{{ t('{0} MB, to play without a connection', mb) }}</small></span
            >
          </button>
          <div v-else class="it">
            <Icon name="check" /><span class="grow"
              ><b>{{ t('Every piece is downloaded') }}</b></span
            >
          </div></template
        >
        <button class="it" @click="save">
          <Icon name="file" /><span class="grow"
            ><b>{{ t('Save a copy of your progress') }}</b
            ><small>{{ t('The data is only on this device') }}</small></span
          >
        </button>
        <button class="it" @click="file?.click()">
          <Icon name="loop" /><span class="grow"
            ><b>{{ t('Restore a copy') }}</b></span
          ></button
        ><input ref="file" type="file" accept="application/json,.json" hidden @change="load" />
      </section>
      <button class="btn soft cr" @click="sheet = 'credits'">{{ t('Credits and licences') }}</button>
    </div>
    <Sheet v-if="sheet === 'new'" :title="t('Someone else')" @close="sheet = ''"
      ><ProfileForm
        @done="
          sheet = '';
          tab(home);
        "
    /></Sheet>
    <Sheet v-if="sheet === 'edit' && profile" :title="t('Your profile')" @close="sheet = ''"
      ><ProfileForm :edit="profile" @done="sheet = ''" /><button
        v-if="profiles.length > 1"
        class="btn soft"
        style="width: 100%; margin-top: 10px"
        @click="sheet = 'drop'"
      >
        {{ t('Delete this profile') }}
      </button></Sheet
    >
    <Sheet v-if="sheet === 'drop' && profile" :title="t('Delete {0}?', profile.name)" @close="sheet = ''"
      ><p>{{ t('Their minutes, stars and speeds are lost. This cannot be undone.') }}</p>
      <div class="row" style="margin-top: 18px">
        <button class="btn soft grow" @click="sheet = ''">{{ t('Keep') }}</button><button
          class="btn main grow"
          @click="
            removeProfile(profile.id);
            sheet = '';
          "
        >
          {{ t('Delete') }}
        </button>
      </div></Sheet
    >
    <Sheet v-if="copy" :title="t('Restore a copy')" @close="copy = undefined"
      ><p>
        {{
          t(
            'Made on {0}, with {1}.',
            new Date(copy.b.made).toLocaleDateString(lang, {
              day: 'numeric',
              month: 'long',
              year: 'numeric',
            }),
            plural(copy.b.sessions.length, 'session', 'sessions'),
          )
        }}
      </p>
      <p class="sum">
        <b>{{
          copy.m.add.length + copy.m.change.length + copy.m.drop.length
            ? [
                copy.m.add.length && t('{0} new', copy.m.add.length),
                copy.m.change.length && t('{0} changed', copy.m.change.length),
                copy.m.drop.length && t('{0} deleted there', copy.m.drop.length),
              ]
                .filter(Boolean)
                .join(', ')
            : t('No new sessions')
        }}</b>
      </p>
      <p v-if="written">
        {{ t('It also brings what is written on {0}.', plural(written, 'score', 'scores')) }}
      </p>
      <p class="dim">{{ t('It is added to what is already here: nothing of yours is lost.') }}</p>
      <div class="row" style="margin-top: 18px">
        <button class="btn soft grow" @click="copy = undefined">{{ t('Cancel') }}</button><button
          class="btn main grow"
          @click="join"
        >
          {{ t('Restore') }}
        </button>
      </div></Sheet
    >
    <SpeakerSheet v-if="sheet === 'speaker'" @close="sheet = ''" />
    <Sheet v-if="sheet === 'credits'" :title="t('Credits and licences')" @close="sheet = ''"
      ><div class="cred">
        <p>{{ t('Tutti Academy is free software, under the GPL-3.0 licence.') }}</p>
        <p>
          <b>{{ t('Piano:') }}</b> {{ t('Piano in 162, by Ivy Audio.') }}
          {{ t('Salamander Grand Piano V3, by Alexander Holm, under the CC BY 3.0 licence.') }}
        </p>
        <p>
          <b>{{ t('Flute:') }}</b> {{ t('Cams Flute, by Campbell Barton.') }}
        </p>
        <p>
          <b>{{ t('Orchestra:') }}</b> {{ t('VSCO 2 Community Edition, by Versilian Studios (CC0).') }}
        </p>
        <p>
          <b>{{ t('Harpsichord, organ, folk harp and drums:') }}</b>
          {{ t('Versilian Community Sample Library (CC0).') }}
        </p>
        <p>
          <b>{{ t('Guitar:') }}</b> {{ t('Meta Open Sound (CC0).') }}
        </p>
        <p>
          <b>{{ t('Scores:') }}</b> {{ t('drawn with Verovio, by RISM Digital Center (LGPL-3.0).') }}
        </p>
        <p>
          <b>{{ t('Change of speed:') }}</b> {{ t('Signalsmith Stretch, by Geraint Luff (MIT).') }}
        </p>
        <p>
          <b>{{ t('Typefaces:') }}</b> {{ t('Gabarito and Figtree (SIL Open Font License).') }}
        </p>
        <p>
          <b>{{ t('Hands in three dimensions:') }}</b>
          {{ t('by SparrowHawk, at Blend Swap (CC0), with changes of ours.') }}
        </p>
        <p>
          <b>{{ t('Light of the theatre:') }}</b> {{ t('“Theater 01”, at Poly Haven (CC0).') }}
        </p>
        <p>
          <b>{{ t('Applause:') }}</b>
          {{
            t(
              '“clapping then leaving”, by mrrap4food, and “applause-2”, by sandermotions, at Wikimedia Commons (CC0).',
            )
          }}
        </p>
        <p>
          <b>{{ t('Children’s illustrations:') }}</b> {{ t('Fluent Emoji, by Microsoft (MIT).') }}
        </p>
        <p>
          <b>{{ t('Portraits:') }}</b>
          {{
            t(
              'works in the public domain, from Wikimedia Commons, cut out and tinted. They are by {0} and unknown authors.',
              PAINTERS,
            )
          }}
          {{ t('Those of {0} are engravings made for this app with Gemini, by Google.', DRAWN) }}
          {{ t('The faces of {0} are imagined: free drawings, not likenesses.', IMAGINED) }}
        </p>
        <p>
          <b>{{ t('Maestro Tutti, the teachers and the pictures of the pieces:') }}</b>
          {{ t('made for this app with Gemini, by Google.') }}
        </p>
        <p v-for="x in teachers.filter((x) => x.credits)" :key="x.id">
          <b>{{ x.name }}:</b> {{ x.credits }}
        </p>
        <p>
          {{
            t(
              'The works are in the public domain. The arrangements are our own, unless the piece says otherwise.',
            )
          }}
        </p>
      </div></Sheet
    >
  </div>
</template>
<style scoped>
.dm {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.dm button {
  display: grid;
  justify-items: center;
  gap: 8px;
  padding: 14px 10px;
  border-radius: 18px;
  background: var(--card2);
  font-weight: 600;
}
.dm [aria-pressed='true'] {
  box-shadow: inset 0 0 0 3px var(--amber);
}
.dm img {
  height: 92px;
}
h1 {
  font-size: clamp(28px, 5vw, 40px);
  margin-bottom: 20px;
}
h2 {
  font-size: 21px;
  margin-bottom: 10px;
}
section {
  margin-bottom: 12px;
}
h3 {
  font-size: 18px;
  margin: 16px 0 10px;
}
.ps {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}
.p {
  width: 92px;
  text-align: center;
}
.p i {
  display: grid;
  place-items: center;
  width: 68px;
  height: 68px;
  border-radius: 50%;
  margin: 0 auto 8px;
  color: #1b0d08;
  font: 800 28px var(--display);
}
.p .add {
  background: var(--card2);
  color: var(--ink);
}
.p[aria-pressed='true'] i {
  box-shadow:
    0 0 0 3px var(--card),
    0 0 0 6px var(--ink);
}
.p b {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 600;
  line-height: 1.2;
}
.p small {
  color: var(--dim);
  font-size: 15px;
}
.it {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  min-height: 60px;
  text-align: left;
  padding: 8px 0;
}
.it b {
  display: block;
  font-weight: 600;
}
.it small {
  color: var(--dim);
  font-size: 15px;
  display: block;
}
.vol {
  font-weight: 600;
}
.gfx :deep(.chip) {
  background: var(--card2);
  color: var(--ink);
}
.gfx :deep(.chip[aria-pressed='true']) {
  background: var(--ink);
  color: var(--bg);
}
.sum {
  margin: 8px 0;
  font-size: 20px;
}
.cr {
  width: 100%;
}
.cred p {
  margin-bottom: 12px;
}
.th {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(92px, 1fr));
  gap: 12px 10px;
}
.th button {
  color: var(--dim);
  font-size: 15px;
  font-weight: 600;
  text-align: center;
}
.th i {
  display: flex;
  align-items: flex-end;
  gap: 5px;
  height: 58px;
  margin-bottom: 5px;
  padding: 9px;
  border-radius: 14px;
  box-shadow: inset 0 0 0 1px rgb(var(--ink-rgb) / 18%);
}
.th i b {
  flex: 1;
  height: 100%;
  border-radius: 6px;
}
.th i b + b {
  height: 45%;
}
.th [aria-pressed='true'] {
  color: var(--ink);
}
.th [aria-pressed='true'] i {
  box-shadow:
    0 0 0 3px var(--bg2),
    0 0 0 6px var(--amber);
}
</style>
