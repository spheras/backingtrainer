<script setup lang="ts">
import { reactive } from 'vue';
import { t } from '../core/i18n';
import { fileName, wav, type Facts, type Raw, type Told } from '../core/recording';
import { download, saveFile } from '../core/save';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
/** A take goes out as a file, for whoever looks after the ear. What was really played is what makes it useful. */
const p = defineProps<{ raw: Raw; facts: Facts }>();
defineEmits<{ close: [] }>();
const f = reactive<{ told?: Told; where?: Facts['where']; words: string }>({ words: '' }),
  coarse = matchMedia('(pointer:coarse)').matches;
const TOLD: [Told, string][] = [
    ['nothing', 'I did not play at all'],
    ['well', 'As well as I could'],
    ['faults', 'With mistakes on purpose'],
    ['other', 'Something else'],
  ],
  WHERE = [
    ['speaker', 'Through the speaker'],
    ['headphones', 'With headphones'],
  ] as const;
function out(how: (name: string, data: Blob, type: string) => unknown) {
  const x: Facts = {
    ...p.facts,
    told: f.told,
    where: f.where,
    words: f.words.trim() || undefined,
    aligned: p.facts.sounding ? p.facts.report?.delay || p.facts.device.lag : 0,
  };
  how(fileName(x), wav(p.raw, x), 'audio/wav');
}
</script>
<template>
  <Sheet :title="t('Save this recording')" @close="$emit('close')">
    <p class="dim">
      {{
        t(
          'A sound file with what the microphone heard, what the app was playing and what it understood. It does not leave this device unless you send it.',
        )
      }}
    </p>
    <p v-if="facts.late" class="dim">
      {{ t('The beginning is not in it: it starts where the microphone began to be heard.') }}
    </p>
    <h3>{{ t('How did you play?') }}</h3>
    <div class="ch">
      <button v-for="[k, n] in TOLD" :key="k" class="chip" :aria-pressed="f.told === k" @click="f.told = k">
        {{ t(n) }}
      </button>
    </div>
    <h3>{{ t('How was the band sounding?') }}</h3>
    <div class="ch">
      <button
        v-for="[k, n] in WHERE"
        :key="k"
        class="chip"
        :aria-pressed="f.where === k"
        @click="f.where = k"
      >
        {{ t(n) }}
      </button>
    </div>
    <label
      >{{ t('Anything worth knowing')
      }}<textarea
        v-model="f.words"
        rows="2"
        maxlength="600"
        :placeholder="t('In bar 3 I played a G instead of an A')"
      />
    </label>
    <div class="acts">
      <button class="btn main" :disabled="!f.told" @click="out(saveFile)">
        <Icon name="download" />{{ coarse ? t('Share it') : t('Save the file') }}</button
      ><button v-if="coarse" class="btn soft" :disabled="!f.told" @click="out(download)">
        <Icon name="file" />{{ t('Save the file') }}
      </button>
    </div>
  </Sheet>
</template>
<style scoped>
h3 {
  font-size: 17px;
  margin: 18px 0 8px;
}
.ch,
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
label {
  display: block;
  font-weight: 600;
  margin-top: 18px;
}
textarea {
  display: block;
  width: 100%;
  margin-top: 6px;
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
.acts {
  margin-top: 20px;
}
.acts .btn {
  flex: 1 1 180px;
}
</style>
