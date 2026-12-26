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

- **Recorder and melodica**, for the children who learn them at school: very easy scores, in the first notes. They need little music, so either could be the second teacher; what they ask of the app is a class for children, who today have their own way without a teacher.
- **Saxophone**, perhaps, with the help of somebody who is studying it.

They are drawn in `docs/icon-instruments.webp`. A clarinet, a violin and a trumpet are drawn too, in `docs/instruments.webp`, in case somebody wants to be their teacher.

## What a teacher is

A library (`docs/make-a-library.md`), which already has its card, its texts in several languages, its checks and its way in, with one more file, `teacher.json`, and a folder of drawings:

| Part | What it says | Where it is today |
|---|---|---|
| Who | name, a line about them, the languages they speak, pitch of the voice | `TEACHERS` in `core/teacher.ts`, `core/speech.ts` |
| How they look | mouths, lids, moods and gestures, and where each patch goes | `assets/teacher` (0.8 MB), written by `bt/teacher.py` |
| What they say | every sentence, by its occasion, several for each, with gaps for what is counted | `core/teacher.ts`, `core/es-class.ts`, `core/brief.ts` |
| What they teach | units, exercises, studies, works, duets, notes on pieces | `core/course.ts`, `core/es-course.ts`, `core/path.ts` |
| The instrument | what is written against what sounds, comfortable range by level, fingerings, the notes for its live voice, what the ear has to expect | `core/instruments.ts`, `core/fingerings.ts`, `assets/flute.mp3`, `audio/ear.ts` |
| How they behave | how the minutes are shared out, how clean is clean, how many times before going on, how slow at the slowest, how much homework, how often they praise | constants in `core/lesson.ts` and `core/tutor.ts` |

A sentence that is missing is said in the words of the app, and a rule that is missing has the value of today: a teacher can begin with a name, a face and a course.

It goes through the same door as any library (`core/door.ts`, `core/guard.ts`): a schema with limits for each number, texts shown as text, drawings of a kind and a size that are checked, sounds counted before they are decoded.

## Steps

1. **Done.** The name, and a page to choose the teacher when one arrives (`Welcome.vue`), with a list of one.
2. Aurelia as data, still inside the app: `teacher.json` with its schema, and the class reading from it. Nothing changes for whoever plays; the tests of the class are the proof.
3. Aurelia moves to `tutti-flute`, and with her the music for the flute. The app keeps none of it, and is small. Each instrument has then its own gigabyte of GitHub Pages: the flute alone takes 650 MB.
4. The guide and the checks for whoever wants to make a teacher, as there are for libraries.
5. The second teacher.

## To be settled in step 3

- **Ids.** Pieces of the app are called `greensleeves`, and those of a library, `library:piece`. The progress hangs from the id, so whoever comes from before needs a table from one to the other, as `core/once.ts` does.
- **The first time without a connection.** The app will open, but there will be no teacher until there is one: it has to say so well.
- **Children.** The recorder and the melodica of the school are for them, so a teacher has to be able to teach children. Sixty tunes are only for them. They are for the flute too, so they should go with her; the pencils, the covers and the stars are of the app.
- **Whoever changes teacher.** The minutes, the streak and the statistics belong to the person; the level, the course and the homework, to the person with that teacher.
- **Two copies of the same repertoire.** Tunes that any instrument plays could be in a library of their own that several teachers name.
