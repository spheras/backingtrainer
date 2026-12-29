import { shallowRef } from 'vue';
import { offers } from './coach';
import { pieceScore } from './content';
import { db, getKV } from './db';
import { isDrill, read } from './drills';
import { exists } from './exercises';
import { lines, played, today } from './goals';
import { excerpt, kept, type Look, type Take, type Thing, type What } from './look';
import { known } from './notes';
import { profile, saveTutor } from './state';
import { card, growth } from './teacher';
import { instrument, teacherId } from './teachers';

/** The recordings of the look back (core/look.ts): what is asked for, and the drawer where they are. They stay on the device: they are not in the
 *  copies either, where they would weigh more than all the rest. */
const key = () => `look/${profile.value?.id}/${teacherId.value}`;
/** Those of this teacher, the first one first */
export const album = shallowRef<Look[]>([]);
export async function openAlbum() {
  album.value = (await getKV<Look[]>(key())) ?? [];
}
async function put(l: Look[]) {
  album.value = l;
  // As they are: `setKV` would make text of them, and a sound is not text
  await (await db()).put('kv', l, key());
}
/** What has been recorded today. It is kept at once, and again with what is said of it. */
export async function keepLook(takes: Take[], said: Pick<Look, 'best' | 'words'> = {}) {
  await put(kept(album.value, { day: today(), takes, ...said }));
  if (growth.value.looked !== today()) await saveTutor({ growth: { ...growth.value, looked: today() } });
}
export const forget = (day: number) => put(album.value.filter((x) => x.day !== day));

const there = (id: string) => (isDrill(id) ? exists(id) : !!card(id)),
  isScale = (id: string) => read(id)?.kind === 'scale';
/** The three things: the same as the last time, for they are heard side by side. The first time, what one has at hand. */
export function things(): Thing[] {
  const before = (what: What) =>
      album.value
        .flatMap((l) => l.takes.filter((x) => x.what === what && (!x.piece || there(x.piece))))
        .at(-1),
    whole = played.value.filter((s) => s.completed && there(s.piece)).reverse(),
    plain = [...known.value]
      .filter((m) => ![1, 3, 6, 8, 10].includes((m + (instrument.value.transpose ?? 0)) % 12))
      .sort((a, b) => a - b),
    scale =
      whole.find((s) => isScale(s.piece))?.piece ??
      lines.value.flatMap((x) => x.step?.practice ?? []).find((id) => isScale(id) && there(id)),
    works = whole.filter((s) => !isDrill(s.piece)).map((s) => s.piece),
    // One that has been played whole more than once is one that one knows
    work =
      works.find((id, i) => works.indexOf(id) !== i) ??
      offers.value.find((o) => o.slot === 'friend')?.piece ??
      works[0];
  const all: (Thing | null)[] = [
    before('note') ?? (plain.length ? { what: 'note', note: plain[Math.floor(plain.length / 2)] } : null),
    before('scale') ?? (scale ? { what: 'scale', piece: scale } : null),
    before('bars') ?? (work ? { what: 'bars', piece: work } : null),
  ];
  // Without what was heard the other time
  return all.flatMap((x) => (x ? [{ what: x.what, note: x.note, piece: x.piece }] : []));
}
/** What is played of a work: its first eight bars with something in them */
export const barsOf = async (id: string) => excerpt(new TextDecoder().decode(await pieceScore(card(id)!)), 8);
