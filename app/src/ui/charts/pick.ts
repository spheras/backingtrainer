/** A finger that goes along a chart chooses what is under it, and up and down still scrolls the page (`touch-action: pan-y` in the chart). With the keyboard, the arrows. */
export function picker(n: () => number, now: () => number, set: (i: number) => void) {
  const at = (e: PointerEvent) => {
      const r = (e.currentTarget as HTMLElement).getBoundingClientRect();
      return Math.min(n() - 1, Math.max(0, Math.floor(((e.clientX - r.left) / r.width) * n())));
    },
    move = (e: PointerEvent) => {
      if (n() && (e.pointerType === 'mouse' || e.buttons)) set(at(e));
    };
  return {
    pointerdown: (e: PointerEvent) => n() && set(at(e)),
    pointermove: move,
    keydown: (e: KeyboardEvent) => {
      const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (!d) return;
      e.preventDefault();
      set(Math.min(n() - 1, Math.max(0, now() + d)));
    },
  };
}
