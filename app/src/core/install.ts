/** How this browser installs an app: it asks by itself, or somebody has to follow a few steps in a menu */
export type Way = 'ask' | 'ios' | 'mac' | 'menu' | null;

/** `points`: how many fingers the screen takes. An iPad says it is a Mac. */
export function byHand(agent: string, points: number): Way {
  const apple = /iPhone|iPad|iPod/.test(agent) || (/Macintosh/.test(agent) && points > 1);
  if (apple) return 'ios';
  if (/Android/.test(agent) && /Firefox|SamsungBrowser/.test(agent)) return 'menu';
  if (/Macintosh/.test(agent) && /Version\/(1[7-9]|[2-9]\d)[\d.]* Safari/.test(agent)) return 'mac';
  return null;
}
/** Chrome on Android offers it by itself, but not always, nor again if it was turned down: then the menu is still there. Only the settings say so, because it may be installed already. */
export const quiet = (agent: string): Way =>
  /Android/.test(agent) && /Chrome\//.test(agent) && !/; wv\)/.test(agent) ? 'menu' : null;
const DAY = 864e5;
/** Put off once, it comes back in a week; twice, in a month; the third time it is for good: it stays in the settings */
export const later = (no: number, now: number) => ({
  no: no + 1,
  until: no >= 2 ? Number.MAX_SAFE_INTEGER : now + (no ? 30 : 7) * DAY,
});
