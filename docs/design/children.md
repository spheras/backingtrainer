# The class of a child

**Built, 2026-12-27.** `core/child.ts` (what a class is made of, without the page), `core/nursery.ts` (the class of today), `screens/KidClass.vue`, `ui/KidQuiz.vue`, and the album in `ui/stats/Prizes.vue`.

A child does not read a plan of six steps, nor wants to know the minutes. So the class is the same course as that of anybody, told in another way.

- **The teacher is large and speaks.** What they say is one or two short sentences, read aloud from the start (`aloud`, which can be turned off in the settings). In each place there is one large button, and it does what the teacher has just said.
- **One thing at a time.** The next one appears by itself when coming back. On the way above there is a circle for each thing, and nothing else to read.
- **Who has the next word is the teacher, always**: after a lesson, after a song, and also if the child stops halfway.

## What a class has

`plot()` puts it together from the unit of the course they are on:

1. **A lesson**, if there is one left. Before the first notes are known there may be more than one, so that the first day ends with a song and not with words.
2. **Songs of the unit**, three at most, those not finished first. They begin slowly, at normal speed once they have a star.
3. **The game of the notes** (`KidQuiz`), when there are at least three known: which one is this, or where do the fingers go. Five stars. A wrong answer takes nothing away: the good one is shown, and that note comes back.
4. **An old friend**, a song of before, the one left alone the longest.
5. **The rain of notes**, now and then, with a song they know.

Anything can be passed over with "Something else", without a word about it.

## What there is not

- **Marks.** Neither numbers nor certificates: an exam is the game above. The stars of a song come by finishing it, as always, and the microphone is not asked for.
- **Homework, minutes, streaks, or anything lost** by not coming.
- **Weak sides named.** The memory of the teacher (`memory.md`) works for children too, but only chooses: it is never told to them.

## The prize

At the end there is a sticker (`STICKERS` in `core/friends.ts`) that is not in the album yet; when all are there, they begin to repeat. The album is in their prizes, with the empty places in grey, so that one sees there are more. It is saved in `TutorPrefs.stickers`, with the copy of the data. A medal won during the class is not announced over it.

## How a unit goes on

`grown()`: when its lessons are taken and most of its songs have a star. Nobody is asked whether they are ready.

## What a teacher can bring

The words of the occasions `kid…` (`docs/make-a-teacher.md`). Whoever brings none has those of the app, in their voice.
