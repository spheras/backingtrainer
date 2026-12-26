import { computed, ref } from 'vue';
import { byHand, later, quiet, type Way } from './install';
import { settings, toast } from './state';

interface Prompt extends Event {
  prompt(): Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}
const apart = matchMedia('(display-mode: standalone)');
/** Already open as an app. A browser made full screen does not count, so it is only looked at on opening. */
export const standalone = ref(
  apart.matches ||
    matchMedia('(display-mode: fullscreen)').matches ||
    !!(navigator as { standalone?: boolean }).standalone,
);
apart.addEventListener('change', (e) => {
  if (e.matches) standalone.value = true;
});

const ask = ref<Prompt | null>(null),
  done = ref(false);
const offered = computed<Way>(() =>
  standalone.value || done.value
    ? null
    : ask.value
      ? 'ask'
      : byHand(navigator.userAgent, navigator.maxTouchPoints),
);
export const way = computed<Way>(
  () => offered.value ?? (standalone.value || done.value ? null : quiet(navigator.userAgent)),
);

export const inviting = computed(() => !!offered.value && Date.now() >= settings.invite.until);
export const putOff = () => {
  settings.invite = { ...settings.invite, ...later(settings.invite.no, Date.now()) };
};

/**
 * On a phone or a tablet, the first thing of all is the advice to install (screens/AsApp.vue): the browser takes a good piece of the score,
 * and on an iPhone what is done in Safari does not go into the app. It is said once; after a no, it is only in the settings.
 * Decided on starting: it never comes up while somebody is doing something.
 */
export const advised = ref(true);
export const advise = () => {
  const hand = byHand(navigator.userAgent, navigator.maxTouchPoints) ?? quiet(navigator.userAgent);
  advised.value = standalone.value || !hand || hand === 'mac' || !!settings.invite.told;
};
export const refuse = () => {
  advised.value = true;
  settings.invite = { no: 3, until: Number.MAX_SAFE_INTEGER, told: true };
};
export const installed = computed(() => done.value);

/** Opens the question of the browser. False if the steps have to be explained instead. */
export async function install(): Promise<boolean> {
  const p = ask.value;
  if (!p) return false;
  await p.prompt();
  ask.value = null; // it can only be asked once
  if ((await p.userChoice).outcome === 'accepted') done.value = true;
  else putOff();
  return true;
}

/** New versions wait until the user accepts: nobody loses a take because of an update */
export function startPwa() {
  addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    ask.value = e as Prompt;
  });
  addEventListener('appinstalled', () => {
    done.value = true;
    ask.value = null;
  });
  if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return;
  void import('virtual:pwa-register')
    .then(({ registerSW }) => {
      const update = registerSW({
        onNeedRefresh: () => toast('There is a new version', 'Update', () => void update(true)),
      });
    })
    .catch(() => {});
}
