import { onBeforeUnmount, onMounted, ref, type Ref } from 'vue';

/** Three hundred covers are twenty thousand shapes, and only a dozen are in sight: each one is drawn when it is about to be seen. One observer for all. */
const waiting = new WeakMap<Element, () => void>();
let eye: IntersectionObserver | null = null;
const watcher = () =>
  (eye ??= new IntersectionObserver(
    (l) => {
      for (const e of l)
        if (e.isIntersecting) {
          eye!.unobserve(e.target);
          waiting.get(e.target)?.();
        }
    },
    // `scrollMargin` is for the rows that move sideways; who does not know it draws them on entering
    { rootMargin: '400px', scrollMargin: '400px' } as IntersectionObserverInit,
  ));
/** True from when the element is near the screen, for ever. `now`: from the beginning. */
export function useNear(el: Ref<Element | undefined>, now: boolean) {
  const near = ref(now || !('IntersectionObserver' in window));
  let seen: Element | undefined;
  onMounted(() => {
    if (near.value || !el.value) return;
    waiting.set((seen = el.value), () => (near.value = true));
    watcher().observe(seen);
  });
  onBeforeUnmount(() => seen && eye?.unobserve(seen));
  return near;
}
