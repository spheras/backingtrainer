import { computed } from 'vue';
import { plot, prize, type Plan, type Thing } from './child';
import { playable } from './games';
import { STICKERS } from './friends';
import { leftIn, known, learnt, lessons, positionsOf } from './notes';
import { kids, saveTutor, sessions, stateOf, tutorPrefs } from './state';
import { card, course, unit, worksOf } from './teacher';
import { dayNo } from './tutor';

/** The class of a child, as it is today. What goes in it, core/child.ts; how it looks, screens/KidClass.vue. */
/** Those of the unit; at the end of the road, all of them */
const songs = computed(() =>
  (unit.value ? [unit.value] : course.value).flatMap((u) => worksOf(u).map((c) => c.id)),
);
function fresh(): Plan {
  const u = unit.value;
  return {
    day: dayNo(Date.now()),
    at: Date.now(),
    did: [],
    things: plot({
      lessons: u ? leftIn(u).map((l) => ({ id: l.id, notes: l.notes?.length ?? 0 })) : [],
      songs: songs.value,
      old: [...new Set([...sessions.value].reverse().flatMap((s) => (s.completed ? s.piece : [])))]
        .reverse()
        .filter((id) => card(id) && !card(id)!.made),
      stars: (id) => stateOf(id).stars,
      notes: [...known.value].filter((n) => positionsOf(n).length).length,
      rains: (id) => {
        const c = card(id);
        return !!c && playable(c);
      },
      classes: stickers.value.length,
    }),
  };
}
export const stickers = computed(() => tutorPrefs.value.stickers ?? []);
/** The one of today, as it was made, or a new one. A song that is no longer there leaves its place. */
export const plan = computed<Plan>(() => {
  const x = tutorPrefs.value.child;
  return x?.day === dayNo(Date.now()) && x.things.every((y) => !('piece' in y) || card(y.piece))
    ? x
    : fresh();
});
const over = (x: Thing, i: number) =>
  plan.value.did.includes(i) ||
  (x.is === 'lesson'
    ? learntId(x.id)
    : (x.is === 'song' || x.is === 'friend') &&
      sessions.value.some((s) => s.piece === x.piece && s.completed && s.at > plan.value.at));
const learntId = (id: string) => {
  const l = lessons.value.find((y) => y.id === id);
  return !l || learnt(l);
};
export const overs = computed(() => plan.value.things.map(over));
export const place = computed(() => overs.value.indexOf(false));
export const thing = computed<Thing | null>(() => plan.value.things[place.value] ?? null);
/** It does not change under whoever is doing it */
export const begin = () =>
  tutorPrefs.value.child === plan.value ? undefined : saveTutor({ child: plan.value });
export async function did(i = place.value) {
  if (i < 0) return;
  await saveTutor({ child: { ...plan.value, did: [...plan.value.did, i] } });
}
/** A game says so when it is over: it counts if it was what came now */
export const didIf = (is: Thing['is']) =>
  kids.value && thing.value?.is === is && tutorPrefs.value.child ? did() : undefined;
/** The class is over: its sticker, once */
export async function reward() {
  if (plan.value.sticker || !plan.value.things.length) return;
  const sticker = prize(STICKERS, stickers.value);
  await saveTutor({ child: { ...plan.value, sticker }, stickers: [...stickers.value, sticker] });
}
/** Another one, at once: nobody is told to wait until tomorrow */
export const another = () => saveTutor({ child: fresh() });
