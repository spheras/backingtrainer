import { computed, ref, watch, type Ref } from 'vue';
import type { Page } from '../core/teachers';

/** How far one had got in each lesson, since the app was opened: a long one is not begun again because one went to look at something else */
const places = new Map<string, number>();

/** The pages of a lesson, one after another, and the way there and back of whoever goes to look something up in one that they have passed */
export function walk(id: () => string | undefined, steps: () => (Page | undefined)[], at: Ref<number>) {
  /** where one was before going back to look something up */ const from = ref<number | null>(null);
  // The lessons may still be on their way
  const stop = watch(
    () => steps().length,
    (n) => {
      if (!n) return;
      const was = places.get(id() ?? '');
      if (was && steps()[was]) at.value = was;
      queueMicrotask(() => stop());
    },
    { immediate: true },
  );
  watch(at, (n) => {
    const k = id();
    if (!k) return;
    if (steps()[n]) places.set(k, n);
    else places.delete(k);
    if (from.value !== null && n >= from.value) from.value = null;
  });
  return {
    from,
    /** which part of the lesson this is, and how many there are */ part: computed(() => {
      const l = steps().flatMap((s, i) => (s?.part ? [{ i, says: s.part }] : [])),
        k = l.filter((x) => x.i <= at.value).length - 1;
      return k < 0 ? null : { n: k + 1, of: l.length, says: l[k].says };
    }),
    leap(name: string) {
      const i = steps().findIndex((s) => s?.id === name);
      if (i < 0 || i === at.value) return;
      from.value = at.value;
      at.value = i;
    },
    back() {
      if (from.value !== null) at.value = from.value;
      from.value = null;
    },
  };
}
