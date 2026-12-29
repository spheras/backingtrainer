import { nextTick, reactive, ref } from 'vue';
import type { Game } from './echo';
import type { Ladder } from './ladder';

export type Tab = 'class' | 'library' | 'progress' | 'tuner' | 'settings';
export interface Route {
  tab: Tab;
  piece: string | null;
  stand: boolean;
  /** at the stand, its rhythm or its notes are read with a finger, instead of being played */ hand: Ladder | null;
  importing: boolean;
  /** choosing an exercise */ bench: boolean;
  /** a lesson about the instrument; '', all its notes */ learn: string | null;
  /** the class of reading and theory: a lesson; '', its page */ theory: string | null;
  /** the training of reading and rhythm: “rhythm.7”, a rung; '', both ladders */ train: string | null;
  /** playing by ear with the teacher, the machine of rhythms, or the circles of rhythm */ game:
    Game | 'beat' | 'slices' | null;
  /** all the games together */ games: boolean;
  /** the rain of notes, with this work; '', to choose one */ hero: string | null;
  /** the score in the wind, with this work; '', to choose one */ wind: string | null;
  /** an exam, “rhythm.2”; '', all of them */ exam: string | null;
  /** the medals and the certificates */ prizes: boolean;
  loop: [number, number] | null;
  /** playing a whole work, one movement after another; `flowing`: this one starts by itself */ suite: boolean;
  flowing: boolean;
  /** only to be listened to: nothing is written down */ listen: boolean;
  /** part of the class of today: on finishing, what comes next in it */ lesson: boolean;
}
const HOME: Route = {
  tab: 'library',
  piece: null,
  stand: false,
  hand: null,
  importing: false,
  bench: false,
  learn: null,
  theory: null,
  train: null,
  game: null,
  games: false,
  hero: null,
  wind: null,
  exam: null,
  prizes: false,
  loop: null,
  suite: false,
  flowing: false,
  listen: false,
  lesson: false,
};
/** The first page: the class, for whoever has a teacher */
export const home = ref<Tab>('library');
export const route = reactive<Route>({ ...HOME });
/** A screen may refuse to be left (somebody is playing) and pause instead */
export const guards = new Set<() => boolean>();

type Move = 'open' | 'close' | 'tab';
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
async function change(kind: Move, f: () => void) {
  const d = document as Document & {
    startViewTransition?: (cb: () => Promise<void>) => { ready: Promise<void>; finished: Promise<void> };
  };
  if (!d.startViewTransition || calm() || document.hidden) {
    f();
    return;
  }
  const el = document.documentElement;
  el.dataset.move = kind;
  const t = d.startViewTransition(async () => {
    f();
    await nextTick();
  });
  t.ready.catch(() => {}); // another change came before this one was drawn
  await t.finished.catch(() => {});
  if (el.dataset.move === kind) delete el.dataset.move;
}

// Our own stack is the truth. The browser history only lends us the back button and the back gesture.
const stack: Route[] = [];
const snap = (): Route => JSON.parse(JSON.stringify(route));
const push = () => {
  try {
    history.pushState({ bt: 1 }, '');
    return true;
  } catch {
    return false;
  }
};
export const depth = ref(0);

export function go(x: Partial<Route>) {
  stack.push(snap());
  depth.value = stack.length;
  push();
  return change('open', () => Object.assign(route, x));
}
/** Straight to the stand. On coming back, the page of the piece is on the way, as if it had been opened from there. */
export function perform(piece: string) {
  const here = snap();
  stack.push(here, { ...here, piece, stand: false });
  depth.value = stack.length;
  push();
  push();
  return change('open', () =>
    Object.assign(route, {
      piece,
      stand: true,
      hand: null,
      loop: null,
      suite: false,
      flowing: false,
      listen: false,
      lesson: false,
    }),
  );
}
/** Changes screen without leaving a step to come back to */
export function swap(x: Partial<Route>, drop = 0) {
  stack.splice(stack.length - drop, drop);
  depth.value = stack.length;
  return change('open', () => Object.assign(route, x));
}
export function tab(t: Tab) {
  if (route.tab === t && !stack.length) return;
  stack.length = 0;
  depth.value = 0;
  void change('tab', () => Object.assign(route, HOME, { tab: t }));
}
function leave() {
  const to = stack.pop();
  depth.value = stack.length;
  if (to) void change('close', () => Object.assign(route, to));
  else if (route.tab !== home.value) {
    push();
    void change('tab', () => Object.assign(route, HOME, { tab: home.value }));
  }
}
export function back() {
  if (!stack.length) return leave();
  let real = false;
  try {
    real = history.state?.bt === 1;
  } catch {
    /* sandboxed page */
  }
  if (real) history.back();
  else leave();
}
export function startNav() {
  window.addEventListener('popstate', () => {
    for (const g of guards)
      if (g()) {
        push();
        return;
      }
    leave();
  });
}
