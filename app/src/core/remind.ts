import { computed, ref } from 'vue';

/**
 * Being reminded of the classes, for whoever wants it. There is no server that could send anything, so there are two ways: the calendar of the
 * telephone, which rings at its time; and the app itself, where the browser lets it wake up now and then (an app installed on Android), which
 * decides the moment by itself (public/remind.js). Neither of them is on until somebody asks for it. See docs/design/class.md.
 */
const DAYS = ['MO', 'TU', 'WE', 'TH', 'FR', 'SA', 'SU'];
const two = (n: number) => String(n).padStart(2, '0');
const stamp = (d: Date) =>
  `${d.getFullYear()}${two(d.getMonth() + 1)}${two(d.getDate())}T${two(d.getHours())}${two(d.getMinutes())}00`;
export interface Classes {
  /** from Monday (0) */ days: number[];
  /** “18:30” */ at: string;
  minutes: number;
  title: string;
  notes: string;
}
/** The first class from now on */
export function begins(c: Classes, now: Date): Date {
  const [h, m] = c.at.split(':').map(Number);
  for (let i = 0; i < 8; i++) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i, h, m);
    if (d > now && c.days.includes((d.getDay() + 6) % 7)) return d;
  }
  return now;
}
const rule = (c: Classes) => `RRULE:FREQ=WEEKLY;BYDAY=${c.days.map((i) => DAYS[i]).join(',')}`;
const ends = (c: Classes, d: Date) => new Date(d.getTime() + c.minutes * 6e4);
const plain = (s: string) => s.replace(/[\\;,]/g, '\\$&').replace(/\n/g, '\\n');
/** Lines of 75 bytes at most, as the format asks for: the rest goes on in the next one, after a space */
const fold = (s: string) => {
  const out: string[] = [''];
  let n = 0;
  for (const c of s) {
    const k = new TextEncoder().encode(c).length;
    if (n + k > 74) {
      out.push(' ');
      n = 1;
    }
    out[out.length - 1] += c;
    n += k;
  }
  return out.join('\r\n');
};
/** All of them, every week, in a file for any calendar (RFC 5545). Its hours are those of wherever one is. `id`: the same one again puts it right, and does not double it. */
export function calendarFile(c: Classes, id: string, now = new Date()): string {
  const from = begins(c, now);
  return [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//Tutti Academy//Classes//EN',
    'BEGIN:VEVENT',
    `UID:${id}@tutti-academy.github.io`,
    `DTSTAMP:${now.toISOString().replace(/[-:]|\.\d+/g, '')}`,
    `SEQUENCE:${Math.floor(now.getTime() / 1000)}`,
    `DTSTART:${stamp(from)}`,
    `DTEND:${stamp(ends(c, from))}`,
    rule(c),
    `SUMMARY:${plain(c.title)}`,
    `DESCRIPTION:${plain(c.notes)}`,
    'BEGIN:VALARM',
    'ACTION:DISPLAY',
    `DESCRIPTION:${plain(c.title)}`,
    'TRIGGER:-PT10M',
    'END:VALARM',
    'END:VEVENT',
    'END:VCALENDAR',
    '',
  ]
    .map(fold)
    .join('\r\n');
}
/** The same, in the page of Google with everything filled in: nothing is sent until the person saves it there */
export function googleLink(c: Classes, now = new Date()): string {
  const from = begins(c, now),
    q = new URLSearchParams({
      action: 'TEMPLATE',
      text: c.title,
      details: c.notes,
      dates: `${stamp(from)}/${stamp(ends(c, from))}`,
      recur: rule(c),
    });
  return `https://calendar.google.com/calendar/render?${q}`;
}

/* ── From the app itself ─────────────────────────────── */
/** What public/remind.js reads when the browser wakes it up: it cannot reach anything else */
export interface Plan {
  title: string;
  body: string;
  /** the days with a class (see dayNo) */ days: number[];
}
type Sync = {
  register(tag: string, o: { minInterval: number }): Promise<void>;
  unregister(tag: string): Promise<void>;
};
const TAG = 'class',
  STORE = 'tutti-remind',
  KEY = 'remind-plan';
const sync = async () =>
  ((await navigator.serviceWorker?.getRegistration()) as unknown as { periodicSync?: Sync })?.periodicSync;
/** Whether this app can wake up by itself: only an installed one can, and only in some browsers */
const awake = ref(false);
export const able = computed(() => awake.value);
export async function look() {
  try {
    awake.value =
      'Notification' in window &&
      Notification.permission !== 'denied' &&
      !!(await sync()) &&
      (await navigator.permissions.query({ name: 'periodic-background-sync' as PermissionName })).state ===
        'granted';
  } catch {
    awake.value = false;
  }
}
/** -> whether it may show them */
export const allow = async () => (await Notification.requestPermission()) === 'granted';
/** The days of the next weeks are written down beforehand: the app may not be opened in all of them */
export const ahead = (these: number[], wanted: number[], monday: number) => [
  ...these,
  ...[1, 2, 3, 4].flatMap((w) => wanted.map((i) => monday + 7 * w + i)),
];
export async function keep(p: Plan | null) {
  try {
    const s = await sync();
    if (!p) {
      await caches.delete(STORE);
      return await s?.unregister(TAG);
    }
    const c = await caches.open(STORE),
      told = ((await (await c.match(KEY))?.json()) as { told?: number } | undefined)?.told;
    await c.put(KEY, new Response(JSON.stringify({ ...p, told })));
    await s?.register(TAG, { minInterval: 6 * 36e5 });
  } catch {
    // Without a store there are no reminders, and everything else is the same
  }
}
