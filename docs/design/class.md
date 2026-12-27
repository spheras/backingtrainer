# The class: a teacher, a course and homework

Built on 2026-12-26. It answers a complaint of the owner: there was plenty of good music and nobody to say what to do with it.

## What was agreed

- **She is optional.** She is hired on the first day, or not; she can be dismissed, given the day off and hired again. Without her the app is what it was: the first page is the library, and nobody gives orders. Nothing in the library is ever closed because of her.
- **While she is there, she is on top of one.** She says what to begin with, prepares for the score, listens, tells how it went, decides whether to repeat or go on, and sets homework. An app that only suggests was already tried (`tutor.md`) and it was not enough.
- **She is not an artificial intelligence, and says nothing she does not know.** Every sentence comes from the score, from the sessions or from the course.
- It was written for one teacher, Aurelia. Since 2026-12-27 there may be many, and each brings all this from their own library: [teachers.md](teachers.md). Where this says *she*, any of them.
- The microphone is asked for once, and she works without it: then she asks how it went.

## The course

In teacher.json, `course`: units in order, each with one theme (the B flat, the third octave, three against two), its exercises of sound and technique, studies, works to choose from and sometimes a duet. Works are few and chosen. `notes` has what a teacher would say of a piece. `tests/course.test.ts` looks after the order, the ids, the range and the bars that are named; `COURSE_TABLE=1 npx vitest run tests/course.test.ts` prints it.

The unit one is in is the first of the level that is not over. It is over with two of its exercises played, and one study and one work that go well, or when one says "I know this already". From the road one can go to any other. Pieces of a library that is not there are as if they were not in the unit.

## A class

`core/lesson.ts` is pure and has the rules: how the minutes are shared out (sound, technique, study, work and an old friend; with ten minutes only sound and a work), when something is done, what comes after each time (`decide`) and what homework there is (`homework`, `handed`).

| How it went | What she says |
|---|---|
| Clean, and slower than it goes | A touch faster |
| Clean at its speed, or an exercise | On to the next |
| Some slips, and it is known where | Only those bars, round and round; then whole again |
| Some slips, not known where | The same again |
| Lost | Slower, never under 50% |
| Three times already, or its minutes are over | On to the next: it goes into the homework |

Homework is two things at most, with their bars and their speed, and a minute on each is enough: there is nobody to cheat.

Before the first note she points at one thing in the score (`core/brief.ts`): the bars that failed last time, the signature, the highest note, where there is nowhere to breathe, where it runs. Another each time.

The class of a day is kept with the profile and is not made again on the same day, except for the parts that are changed.

## How she looks and speaks

`ui/Face.vue`: a face, mouths laid over it, lids, seven moods, and six gestures of two moments each. A gesture means something: the flute, to greet; a finger up, for an advice; the watch, if nobody does anything; the applause, at the end; the beat, in the count-in; playing with her eyes closed, on her day off. With reduced motion everything is still.

`core/speech.ts`: the voice of the system, if there is one in the language, and only if it is turned on. Without voice the mouth moves for as long as it would take to say it. The shapes of the mouth come from the vowels.

The drawings were made with Gemini on a transparent background, in sheets: faces, moods, gestures, and the second moment of each gesture. `python -m bt.teacher FOLDER FACES MOODS GESTURES GESTURES2` cuts them out, aligns each one with the first face, keeps only what changes and writes where each one goes in teacher.json.

## Left for later

- Live remarks while one plays. The microphone already hears, but words over the music distract, and a wrong one is worse than none.
- A report of the month, for a teacher of flesh and blood.
- What the course asks for and the catalogue lacks: easy studies under high C, duets in the first level, works in three and four flats, concert staccato.
