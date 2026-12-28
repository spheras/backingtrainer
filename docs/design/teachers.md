# An academy: each teacher, in a repository of their own

Agreed with the owner on 2026-12-26. The app was turning into one for flautists only, and players of other instruments were being left out. So it becomes **Tutti Academy**: the app is the base, one chooses a teacher among those there are, and the teacher brings the instrument, the course and the music. Tutti Flute is the first one.

## What was agreed

- **An instrument appears when its teacher is ready**, and not before. A list of instruments with pieces that were chosen for the flute, and nobody to teach, is what there was, and it is worse than nothing.
- **How a teacher behaves depends on the repository where the teacher lives.** To change Aurelia, or to add somebody, is to publish there: the app is not touched. Two teachers of the same instrument with different characters are possible.
- **A repository brings data, never a program.** Foreign code would reach the microphone and the progress of whoever uses it, children among them. The app knows how to do things, and the teacher says how much and when. When a teacher needs something that the app cannot do (tuning the strings of a violin), the app learns it first, for all of them.
- The icon is a stand with a cap, which says academy, and no instrument, because it is for all of them. Each one is on the card of its teacher.
- **Whoever arrives is received by the academy, and not by a teacher**: its head, Maestro Tutti, takes the name, how one wants the app and the minutes; asks for the instrument; shows the cards of those who teach it, and leaves one with the teacher, who asks for the level and explains how they work. Whoever prefers to go alone has no teacher, and the library.

## Who comes next

The work goes into the flute. Of the others only these are expected, and only these are announced:

- **Recorder and melodica**, for the children who learn them at school: very easy scores, in the first notes. They need little music, so either could be the second teacher; what they ask of the app is a class for children: `children.md`.
- **Saxophone**, perhaps, with the help of somebody who is studying it.

They are drawn in `docs/icon-instruments.webp`. A clarinet, a violin and a trumpet are drawn too, in `docs/instruments.webp`, in case somebody wants to be their teacher.

## What a teacher is

A folder in a library: [make-a-teacher.md](../make-a-teacher.md) has all of it, for whoever wants to make one. A sentence that is missing is said in the words of the app, a rule that is missing has the value of the app, and a drawing that is missing is not seen: a teacher can begin with a name, a face and a course.

It goes through the same door as any library (`core/door.ts`, `core/guard.ts`): a schema with limits for each number, texts shown as text, drawings of a kind and a size that are checked, sounds counted before they are decoded.

## Steps

1. **Done.** The name, and a page to choose the teacher when one arrives.
2. **Done.** Aurelia as data.
3. **Done, 2026-12-27.** Aurelia moved to `tutti-flute`, and with her the music that is only for the flute.
4. **Done.** The guide and the checks for whoever wants to make a teacher.
5. **Done, 2026-12-27.** Bruno (recorder, `tutti-recorder`) and Lía (melodica, `tutti-melodica`), for school: a course with the easy tunes of the app, and lessons on each note. We do not teach either, so what they lack is in the `TODO.md` of each one, for whoever does. The class for children came the same day: `children.md`. The app brings by itself the libraries of `core/homes.ts`: a new teacher of ours is one more line there.

## How it was settled

- **Music for several instruments.** What any instrument can play stays in the app: folk tunes, songs, dances, carols, the sixty tunes for children. What only one of them plays goes with its teacher: repertoire, sonatas, solos, studies and duets. Each teacher names the common tunes in their course, with their own advice, and the guide plays them with the instrument of the class. A work of one of them that also suits another (a sonata of the flute that fits in the recorder) **lives in one place**: the other library only names it, with `also:` in its `library.txt`. Nothing is copied: the app has the lists of the libraries, which are small, and brings the music of a work when it is opened, from where it lives.
- **As many classes as one likes.** One is enrolled by Maestro Tutti, at his desk, and he also takes one off the list; the course is kept in case one comes back. With more than one class, one chooses the door on opening the app, and can leave a class and go into another at any time.
- **What belongs to whom.** The minutes, the streak and the statistics, to the person; the level, the course and the homework, to the person with that teacher.
- **Ids.** `core/moved.ts` has the pieces that moved, and brings the progress to their new names.
- **Without a connection the first time.** Maestro Tutti says that he cannot reach the teachers, tries again when asked, and lets one go on alone.
