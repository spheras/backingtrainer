/* The reminder of a class, inside the service worker: the browser wakes it up when it likes, a few times a day at most. What it says and on
   which days is written by the app (src/core/remind.ts); here nothing is known but the date. */
const STORE = 'tutti-remind',
  KEY = 'remind-plan';
async function remind() {
  const c = await caches.open(STORE),
    r = await c.match(KEY);
  if (!r) return;
  const p = await r.json(),
    now = new Date(),
    day = Math.round(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 864e5);
  if (!p.days.includes(day) || p.told === day || now.getHours() < 8 || now.getHours() > 21) return;
  // Whoever has it in front of them does not need to be told
  const open = await self.clients.matchAll({ type: 'window' });
  if (open.some((x) => x.visibilityState === 'visible')) return;
  await c.put(KEY, new Response(JSON.stringify({ ...p, told: day })));
  await self.registration.showNotification(p.title, {
    body: p.body,
    icon: 'icons/icon-192.png',
    badge: 'icons/badge.png',
    tag: 'class',
  });
}
self.addEventListener('periodicsync', (e) => e.tag === 'class' && e.waitUntil(remind()));
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  e.waitUntil(
    self.clients
      .matchAll({ type: 'window' })
      .then((l) => (l[0] ? l[0].focus() : self.clients.openWindow(self.registration.scope))),
  );
});
