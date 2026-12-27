<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue';
import { plural, t } from '../core/i18n';
import {
  add,
  drop,
  forChildren,
  host,
  libraries,
  licenceName,
  look,
  shelves,
  turn,
  writeTo,
  type Found,
  type Library,
} from '../core/libraries';
import { HOMES, ours } from '../core/homes';
import { SAID, Trouble } from '../core/door';
import { link } from '../core/guard';
import { tab } from '../core/nav';
import { open as showOnly } from '../screens/Library.vue';
import { forget, lacking, teachers } from '../core/teachers';
import { pieces, renew, restock, toast, told, wording } from '../core/state';
import Cover from './Cover.vue';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
import Toggle from './Toggle.vue';
/** The libraries that the pieces come from: ours, and those of other people that have been added */
const sheet = ref<'' | 'add' | 'one' | 'drop'>(''),
  typed = ref(''),
  busy = ref(false),
  /** one of ours that was removed, and is asked for again */ asked = ref(''),
  error = ref(''),
  detail = ref(''),
  found = shallowRef<Found | null>(null),
  which = ref('');
const own = computed(() => pieces.value.filter((p) => !p.library && !p.imported).length),
  missing = computed(() => HOMES.filter((h) => !libraries.value.some((l) => l.id === h.id))),
  one = computed(() => libraries.value.find((l) => l.id === which.value)),
  sampler = ({ shelf, manifest }: Found) =>
    told(shelf.cards.slice(0, 8), wording(shelf.texts, manifest.languages[0])),
  face = (l: Library) => shelves.value[l.id]?.cards[0];
const about = (l: Library) =>
  [
    l.teacher && t('With {0} as your teacher', l.teacher.name),
    plural(shelves.value[l.id]?.cards.length ?? l.pieces, 'piece', 'pieces'),
  ]
    .filter(Boolean)
    .join(' · ');
/** Who goes with it */
const lost = computed(() => teachers.value.find((x) => x.id === which.value)?.name);
/** Under this name its pieces are together in the library; nothing if it is off */
const shown = computed(() => pieces.value.find((p) => p.library === which.value)?.from);
const facts = (m: Found['manifest'], url: string) => [
  ...(m.teacher ? [[t('Teacher'), m.teacher.name]] : []),
  [t('Made by'), m.by],
  ...(m.instruments?.length ? [[t('For'), m.instruments.map((x) => t(x)).join(', ')]] : []),
  [t('Licence'), licenceName(m.licence)],
  [t('Address'), host({ url })],
];
function open() {
  typed.value = error.value = detail.value = '';
  found.value = null;
  sheet.value = 'add';
}
async function find(text = typed.value) {
  if (busy.value) return;
  busy.value = true;
  error.value = detail.value = '';
  try {
    found.value = await look(text);
    sheet.value = 'add';
  } catch (e) {
    error.value = (e as Error).message;
    detail.value = e instanceof Trouble ? e.detail : '';
  } finally {
    busy.value = false;
  }
}
async function take() {
  const f = found.value!;
  try {
    await add(f);
    void renew(f.manifest.id); // and with it, whoever teaches there
    void navigator.storage?.persist?.().catch(() => {});
    await restock();
    toast(t('{0} is in your library', f.manifest.name));
  } catch {
    toast(t('There is no room left on the device'));
  }
  sheet.value = '';
}
async function flip(l: Library, on: boolean) {
  await turn(l.id, on);
  await restock();
  if (on && (!shelves.value[l.id] || lacking(l) || Date.now() - l.checked > 864e5)) void renew(l.id);
}
async function check(id: string) {
  busy.value = true;
  await renew(id);
  busy.value = false;
  if (!one.value?.trouble) toast(navigator.onLine === false ? SAID.offline : t('It is up to date'));
}
function see() {
  showOnly(shown.value!);
  tab('library');
}
async function away(id: string) {
  sheet.value = '';
  await drop(id);
  await forget(id);
  await restock();
}
</script>
<template>
  <section class="panel">
    <h2>{{ t('Libraries') }}</h2>
    <p class="dim lead">
      {{ t('Where your pieces come from. You can add those that other people make.') }}
    </p>
    <div class="one">
      <img :src="'./icons/icon-192.png'" alt="" class="tile" />
      <div class="grow us">
        <b>Tutti Academy</b><small>{{ plural(own, 'piece', 'pieces') }} · {{ t('always here') }}</small>
      </div>
    </div>
    <div v-for="l in libraries" :key="l.id" class="one" :class="{ off: !l.on }">
      <span class="tile"><Cover v-if="face(l)" :card="face(l)!" /><Icon v-else name="library" /></span>
      <div class="grow">
        <Toggle :model-value="l.on" :label="l.name" :note="about(l)" @update:model-value="flip(l, $event)" />
        <p v-if="l.on && l.trouble" class="bad small">{{ t(SAID[l.trouble.why]) }}</p>
      </div>
      <button
        class="btn round soft"
        :aria-label="t('More about {0}', l.name)"
        @click="
          which = l.id;
          sheet = 'one';
        "
      >
        <Icon name="more" />
      </button>
    </div>
    <div v-for="h in missing" :key="h.id" class="one">
      <img :src="'./icons/stand.webp'" alt="" class="tile fit" />
      <div class="grow us">
        <b>{{ h.name }}</b><small>{{
          t('A teacher, a whole course and the music for it. It is ours too.')
        }}</small>
        <p v-if="error && !sheet && asked === h.url" role="alert" class="bad small">{{ t(error) }}</p>
      </div>
      <button class="btn soft" :disabled="busy" @click="find((asked = h.url))">
        {{ busy && !sheet && asked === h.url ? t('Looking…') : t('Add') }}
      </button>
    </div>
    <button class="btn soft plus" @click="open"><Icon name="plus" />{{ t('Add a library') }}</button>
  </section>

  <Sheet
    v-if="sheet === 'add'"
    :key="found ? 'found' : 'ask'"
    :title="found ? found.manifest.name : t('Add a library')"
    @close="sheet = ''"
  >
    <form v-if="!found" @submit.prevent="find()">
      <p>
        {{ t('Write the address that whoever makes it has given you. Any of these will do:') }}
      </p>
      <p class="eg">
        <code>{{ t('name/library') }}</code> <code>https://…</code>
      </p>
      <input
        v-model="typed"
        type="text"
        inputmode="url"
        autocapitalize="off"
        autocomplete="off"
        spellcheck="false"
        maxlength="300"
        :aria-label="t('Address of the library')"
        :placeholder="t('Address of the library')"
      />
      <div v-if="error" role="alert" class="bad">
        <p>{{ t(error) }}</p>
        <small v-if="detail">{{ detail }}</small>
      </div>
      <button class="btn main wide-b" :disabled="busy || !typed.trim()">
        {{ busy ? t('Looking…') : t('Look at it') }}
      </button>
    </form>
    <template v-else>
      <p v-if="found.manifest.about" class="about">{{ found.manifest.about }}</p>
      <div class="hs few" aria-hidden="true">
        <div v-for="p in sampler(found)" :key="p.id">
          <span><Cover :card="p" /></span><b>{{ p.title }}</b>
        </div>
      </div>
      <p>
        <b>{{ plural(found.shelf.cards.length, 'piece', 'pieces') }}</b>{{ ' '
        }}<span v-if="found.dropped" class="dim">{{
          t('({0} left out because they are not well made)', found.dropped)
        }}</span>
      </p>
      <dl>
        <div v-for="[k, v] in facts(found.manifest, found.url)" :key="k">
          <dt>{{ k }}</dt>
          <dd>{{ v }}</dd>
        </div>
      </dl>
      <p v-if="found.already" class="note">
        {{
          t(
            'This library is already here, with another address: {0}. Use the new one only if whoever makes it has told you so. Your progress is kept.',
            host(found.already),
          )
        }}
      </p>
      <p v-else-if="!ours({ id: found.manifest.id, url: found.url })" class="note">
        {{
          t(
            'Whoever makes it answers for it, not Tutti Academy. Its site will see your internet address when you use it, as any page you visit does.',
          )
        }}
      </p>
      <div class="row acts">
        <button class="btn soft" @click="sheet = ''">{{ t('Cancel') }}</button><button
          class="btn main grow"
          @click="take"
        >
          {{ found.already ? t('Use the new address') : t('Add this library') }}
        </button>
      </div>
    </template>
  </Sheet>

  <Sheet v-if="sheet === 'one' && one" :title="one.name" @close="sheet = ''">
    <p v-if="one.about" class="about">{{ one.about }}</p>
    <div v-if="one.trouble" class="note" role="status">
      <p>{{ t(SAID[one.trouble.why]) }} {{ t('What it had brought is still here.') }}</p>
      <template v-if="one.trouble.to">
        <p class="dim">{{ host({ url: one.trouble.to }) }}</p>
        <button class="btn" :disabled="busy" @click="find(one.trouble.to)">
          {{ t('Look at the new address') }}
        </button>
        <p v-if="error">{{ t(error) }}</p>
      </template>
    </div>
    <dl>
      <div v-for="[k, v] in facts(one, one.url)" :key="k">
        <dt>{{ k }}</dt>
        <dd>{{ v }}</dd>
      </div>
    </dl>
    <button v-if="shown" class="it" @click="see"><Icon name="library" />{{ t('See its pieces') }}</button>
    <Toggle
      :model-value="one.children"
      :label="t('Also in the children’s mode')"
      :note="t('Only its songs for children. Look at them first: nobody else has.')"
      @update:model-value="forChildren(one!.id, $event)"
    />
    <button class="it" :disabled="busy" @click="check(one.id)">
      <Icon name="loop" />{{ busy ? t('Looking…') : t('Look for new pieces') }}
    </button>
    <a v-if="writeTo(one)" class="it" :href="writeTo(one)!" target="_blank" rel="noopener noreferrer"
      ><Icon name="share" /><span class="grow"
        >{{ t('Write to whoever makes it') }}<small>{{ link(one.contact)?.host ?? one.contact }}</small></span
      ></a
    >
    <button class="it" @click="sheet = 'drop'"><Icon name="trash" />{{ t('Remove this library') }}</button>
  </Sheet>
  <Sheet v-if="sheet === 'drop' && one" :title="t('Remove {0}?', one.name)" @close="sheet = ''">
    <p v-if="lost" class="note">
      {{ t('{0} teaches with it, and goes too. Your course will wait for both of them.', lost) }}
    </p>
    <p>
      {{
        t(
          'Its pieces and what was downloaded of them go from this device. What you have practised is kept, and it will be there if you add it again.',
        )
      }}
    </p>
    <div class="row acts">
      <button class="btn soft grow" @click="sheet = ''">{{ t('Keep') }}</button><button
        class="btn main grow"
        @click="away(one.id)"
      >
        {{ t('Remove') }}
      </button>
    </div>
  </Sheet>
</template>
<style scoped>
section {
  margin-bottom: 12px;
}
h2 {
  font-size: 21px;
  margin-bottom: 6px;
}
.lead {
  margin-bottom: 10px;
}
.one {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 72px;
}
.one + .one {
  border-top: 1px solid var(--line);
}
.tile {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  border-radius: 14px;
  overflow: hidden;
  flex: none;
  background: var(--card2);
  transition: opacity 0.2s;
}
.fit {
  object-fit: contain;
}
.off .tile {
  opacity: 0.4;
}
.us b {
  display: block;
  font-weight: 600;
}
.us small,
.it small {
  display: block;
  color: var(--dim);
  font-size: 15px;
}
.one :deep(b),
.one :deep(small) {
  overflow-wrap: anywhere;
}
.bad {
  color: var(--flame);
}
.one .bad {
  margin: -4px 0 10px;
}
.plus {
  width: 100%;
  margin-top: 12px;
}
.eg {
  margin: 8px 0 14px;
}
code {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 9px;
  background: var(--card2);
  font:
    600 15px ui-monospace,
    Consolas,
    monospace;
}
form .bad {
  margin-top: 12px;
}
form .bad small {
  opacity: 0.8;
}
.wide-b {
  width: 100%;
  margin-top: 16px;
}
.about {
  font-size: 18px;
  margin-bottom: 14px;
}
.few {
  --gap: 12px;
  margin: 0 -22px 14px;
  padding: 4px 22px;
}
.few div {
  width: 92px;
}
.few span {
  display: block;
  height: 92px;
  border-radius: 16px;
  overflow: hidden;
}
.few b {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-top: 6px;
  font: 600 14px/1.2 var(--body);
}
dl {
  display: grid;
  gap: 8px;
  margin: 14px 0;
}
dl div {
  display: grid;
  grid-template-columns: 96px 1fr;
  gap: 12px;
}
dt {
  color: var(--dim);
}
dd {
  margin: 0;
  font-weight: 600;
  overflow-wrap: anywhere;
}
.note {
  padding: 14px 16px;
  border-radius: 16px;
  background: var(--card);
}
.note .btn {
  margin-top: 10px;
}
.acts {
  margin-top: 18px;
}
.it {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  min-height: 56px;
  text-align: left;
  font-weight: 600;
  color: inherit;
  text-decoration: none;
}
.it small {
  font-weight: 400;
  overflow-wrap: anywhere;
}
@media (max-width: 420px) {
  .one {
    gap: 10px;
  }
  .tile {
    width: 40px;
    height: 40px;
    border-radius: 12px;
  }
}
</style>
