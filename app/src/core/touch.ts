/** Fingers on the score. One finger scrolls (the browser does it) and taps; two fingers resize; a finger that stays still and then moves, selects. */
export interface Fingers {
  /** two fingers down, halfway between them */ pinch(x: number, y: number): void;
  /** how many times wider than at the start */ spread(k: number): void;
  release(): void;
  /** a finger has stayed still; false if it means nothing now */ hold(x: number, y: number): boolean;
  drag(x: number, y: number): void;
  drop(): void;
}
const STILL = 9,
  LONG = 380;
export function fingers(el: HTMLElement, f: Fingers): () => void {
  let mode: '' | 'pinch' | 'hold' = '',
    x0 = 0,
    y0 = 0,
    gap = 1,
    timer = 0,
    swallow = false;
  const wide = (t: TouchList) =>
      Math.max(20, Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY)),
    stop = (e: Event) => {
      if (e.cancelable) e.preventDefault();
    };
  const end = () => {
    clearTimeout(timer);
    const m = mode;
    mode = '';
    if (m === 'pinch') f.release();
    else if (m === 'hold') f.drop();
  };
  const start = (e: TouchEvent) => {
    clearTimeout(timer);
    if (e.touches.length === 1) {
      mode = '';
      swallow = false;
      x0 = e.touches[0].clientX;
      y0 = e.touches[0].clientY;
      timer = window.setTimeout(() => {
        if (f.hold(x0, y0)) {
          mode = 'hold';
          swallow = true;
          navigator.vibrate?.(12);
        }
      }, LONG);
      return;
    }
    stop(e);
    swallow = true;
    if (e.touches.length === 2 && mode !== 'hold') {
      mode = 'pinch';
      gap = wide(e.touches);
      f.pinch(
        (e.touches[0].clientX + e.touches[1].clientX) / 2,
        (e.touches[0].clientY + e.touches[1].clientY) / 2,
      );
    }
  };
  const move = (e: TouchEvent) => {
    if (mode === 'pinch' && e.touches.length >= 2) {
      stop(e);
      f.spread(wide(e.touches) / gap);
    } else if (mode === 'hold') {
      stop(e);
      f.drag(e.touches[0].clientX, e.touches[0].clientY);
    } else if (Math.hypot(e.touches[0].clientX - x0, e.touches[0].clientY - y0) > STILL) clearTimeout(timer);
  };
  const up = (e: TouchEvent) => {
    if (swallow) stop(e);
    if (mode === 'pinch' ? e.touches.length < 2 : !e.touches.length) end();
  }; // no tap after a gesture
  const menu = (e: Event) => {
    if (matchMedia('(pointer:coarse)').matches || mode) e.preventDefault();
  };
  // The same on a laptop: pinching the trackpad arrives as a wheel with the control key
  let k = 1,
    rest = 0;
  const wheel = (e: WheelEvent) => {
    if (!e.ctrlKey) return;
    e.preventDefault();
    if (!rest) {
      k = 1;
      f.pinch(e.clientX, e.clientY);
    }
    k *= Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.004));
    f.spread(k);
    clearTimeout(rest);
    rest = window.setTimeout(() => {
      rest = 0;
      f.release();
    }, 220);
  };
  el.addEventListener('touchstart', start, { passive: false });
  el.addEventListener('touchmove', move, { passive: false });
  el.addEventListener('touchend', up, { passive: false });
  el.addEventListener('touchcancel', end);
  el.addEventListener('contextmenu', menu);
  el.addEventListener('wheel', wheel, { passive: false });
  return () => {
    clearTimeout(timer);
    clearTimeout(rest);
    el.removeEventListener('touchstart', start);
    el.removeEventListener('touchmove', move);
    el.removeEventListener('touchend', up);
    el.removeEventListener('touchcancel', end);
    el.removeEventListener('contextmenu', menu);
    el.removeEventListener('wheel', wheel);
  };
}
