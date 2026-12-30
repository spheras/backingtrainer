<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { engine } from '../audio/engine';
import { examine, type Fault, type Found } from '../audio/mic';
import { t } from '../core/i18n';

/** Tries the microphone and says what is wrong with it, and what to do. `before`: whoever is listening lets it go first */
const p = defineProps<{ before?: () => void }>(),
  busy = ref(false),
  level = ref(0),
  found = ref<Found | null>(null);
let gone = false;
onBeforeUnmount(() => (gone = true));
async function look() {
  if (busy.value) return;
  p.before?.();
  busy.value = true;
  found.value = null;
  try {
    const f = await examine(engine().ctx, (l) => (level.value = l));
    if (!gone) found.value = f;
  } catch (x) {
    found.value = { fault: 'taken', lines: [String(x)] };
  } finally {
    busy.value = false;
  }
}
const long = computed(() => Math.min(1, Math.max(0, (20 * Math.log10(level.value + 1e-9) + 60) / 50))),
  said = computed(() => {
    const what: Record<Fault, [string, string]> = {
      none: [t('The microphone works'), t('What sounds near the device comes in.')],
      call: [
        t('The microphone works, but only as in a call'),
        t(
          'The device turns the music down and takes it away from what is heard, with pieces of who plays. With headphones with a cable it goes better.',
        ),
      ],
      faint: [
        t('The microphone works, but hardly anything comes in'),
        t('Try it again making a noise near the device, and look at whether its case covers the microphone.'),
      ],
      unable: [
        t('Here there is no microphone for the app'),
        t('To listen to you, the app has to be opened on an https address.'),
      ],
      site: [
        t('The app does not have permission'),
        t(
          'Open this page in the browser (not the installed app), touch the icon to the left of the address, Permissions, and allow the microphone. Then close the app and open it again.',
        ),
      ],
      phone: [
        t('The device does not let the browser use the microphone'),
        t(
          'The installed app uses the microphone through the browser. In the settings of the device: Applications, the browser (Chrome, or yours), Permissions, Microphone, Allow.',
        ),
      ],
      waits: [
        t('The permission has not been answered'),
        t(
          'A question about the microphone should have appeared. Close the app, open it again and answer Allow.',
        ),
      ],
      absent: [t('No microphone was found.'), t('Disconnect headphones and speakers, and try it again.')],
      taken: [
        t('The microphone could not be opened'),
        t(
          'Another app may be using it: a call, a recorder or a voice assistant. If not, start the device again.',
        ),
      ],
      mute: [
        t('The microphone opens, but the device gives only silence'),
        t(
          'The app has permission. Many phones have a button that turns the microphone off for every app, among the quick settings at the top of the screen: look for “Microphone access”. If it is on, disconnect the Bluetooth, close the other apps and start the device again.',
        ),
      ],
      asleep: [
        t('The sound of the app has not started'),
        t('Close the app completely, open it again and try it once more.'),
      ],
    };
    return found.value && what[found.value.fault];
  });
</script>

<template>
  <div class="check">
    <button class="btn soft" :disabled="busy" @click="look">{{ t('Try the microphone') }}</button>
    <template v-if="busy">
      <p role="status">{{ t('Play or whistle a long note until it ends: up to 20 seconds…') }}</p>
      <span class="level" aria-hidden="true"><i :style="{ transform: `scaleX(${long})` }" /></span>
    </template>
    <div v-else-if="found && said" class="said" role="status">
      <b>{{ said[0] }}</b>
      <p>{{ said[1] }}</p>
      <p class="dim small">{{ t('If it goes on the same, this is what has to be told:') }}</p>
      <pre>{{ found.lines.join('\n') }}</pre>
    </div>
  </div>
</template>

<style scoped>
.check {
  display: grid;
  justify-items: center;
  gap: 10px;
  width: 100%;
}
.level {
  width: min(100%, 320px);
  height: 8px;
  border-radius: 4px;
  overflow: hidden;
  background: #8883;
}
.level i {
  display: block;
  height: 100%;
  background: currentColor;
  transform-origin: left;
}
.said {
  width: min(100%, 560px);
  text-align: left;
  display: grid;
  gap: 8px;
}
.said b {
  font-size: 19px;
}
pre {
  margin: 0;
  padding: 10px;
  border-radius: 10px;
  background: var(--card2);
  font-size: 12px;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  user-select: text;
}
</style>
