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

/* ── New versions ── */
/** There is a new one, waiting for a yes */
export const newer = ref(false),
  /** this page can look for one */ canCheck = ref(false);
export const built = new Date(__BUILT__);
let reg: ServiceWorkerRegistration | undefined,
  update = async (_reload?: boolean) => {},
  looked = Date.now();
let mine = false;
export const renew = () => {
  mine = true;
  // Another window may have let it in already
  if (!reg?.waiting) return location.reload();
  void update(true);
  setTimeout(() => void force(), STUCK);
};
/** The browser may leave the change half done, for as long as it likes: then all of it is brought again. What is kept of the person is not there. */
async function force() {
  try {
    await fetch(location.href, { method: 'HEAD', cache: 'no-store' }); // without a network there would be nothing to open
    await reg?.unregister();
    location.reload();
  } catch {
    // the next time
  }
}
/** Loaded, and quiet: Chrome never finishes a change that is asked for while the page is still asking for its files */
const settled = () =>
  new Promise<void>((ok) => {
    const then = () => setTimeout(ok, QUIET);
    if (document.readyState === 'complete') then();
    else addEventListener('load', then, { once: true });
  });
/** Just opened, and nobody has touched anything behind the splash screen: there is nothing to lose */
let fresh = true;
const FRESH = 8e3,
  QUIET = 1200,
  STUCK = 5e3;
const used = () => {
  if (document.querySelector('#splash:not(.gone)')) return;
  fresh = false;
  removeEventListener('pointerdown', used, true);
  removeEventListener('keydown', used, true);
};
/** Asks now. -> whether there is one; null if it could not be asked */
export async function check(): Promise<boolean | null> {
  if (!reg) return null;
  looked = Date.now();
  try {
    await reg.update();
  } catch {
    return null; // without a network
  }
  // It has to be brought whole before it can be offered
  const w = reg.installing;
  if (w)
    await new Promise<void>((ok) => {
      const f = () => /installing/.test(w.state) || ok();
      w.addEventListener('statechange', f);
      f();
    });
  if (reg.waiting) newer.value = true;
  return newer.value;
}
/**
 * New versions wait until the user accepts: nobody loses a take because of an update. The one that was already waiting on opening
 * the app comes in by itself: left alone it would wait for every window of the app to be closed, which on a tablet can be never.
 */
export function startPwa() {
  addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    ask.value = e as Prompt;
  });
  addEventListener('appinstalled', () => {
    done.value = true;
    ask.value = null;
  });
  const offer = () => {
    newer.value = true;
    toast('There is a new version', 'Update', renew);
  };
  // A screen of a version that is no longer there
  addEventListener('vite:preloadError', () => navigator.onLine && offer());
  if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return;
  addEventListener('pointerdown', used, true);
  addEventListener('keydown', used, true);
  // If it was another window that let it in, somebody may be playing in this one: it is told, and no more
  const before = navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (mine) location.reload();
    else if (before) offer();
  });
  void import('virtual:pwa-register')
    .then(({ registerSW }) => {
      update = registerSW({
        onNeedRefresh: () => {
          if (!fresh || performance.now() > FRESH) return offer();
          void settled().then(() => (fresh ? renew() : offer()));
        },
        onNeedReload: () => {}, // above
        onRegisteredSW: (_, r) => {
          reg = r;
          canCheck.value = !!r;
        },
      });
      // An app is not opened again and again, as a page is: it looks on coming back to it, twice an hour at the most
      document.addEventListener('visibilitychange', () => {
        if (!document.hidden && Date.now() - looked > 18e5) void check();
      });
    })
    .catch(() => {});
}
