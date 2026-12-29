# Reading and rhythm, for months

**Agreed 2026-12-27; built.** The owner, on the exercises of the lessons: "they are fine, but they are almost an anecdote. We need hard exercises of reading. Four little notes and you know it already? I have gone from crotchets to dotted ones and quavers in an afternoon. That takes time: days, months, one harder figure after another. First they are read, and then they are played." And on where: "do not be afraid of putting a score, a whole one, the one we see when we play a piece, and doing the exercise there."

A lesson says what a dotted note is. This is where one learns to read them.

## Two ladders

`core/ladder.ts` has fifteen rungs of rhythm and thirteen of reading. **Each one brings one new thing**, and hangs from the topic of the class of Maestro Tutti where it is explained ([theory.md](theory.md)).

- A rung is left with **eight whole scores that came out, on three days at least** (`NEED`). It cannot be done in an afternoon, on purpose: what is read slowly with effort one day is not known the next.
- A score comes out with nine notes out of ten. On the drum, tapping where there is nothing counts against it; on the keyboard, below 25 notes a minute it has been spelt and not read, and it does not count.
- The drum goes three beats a minute faster when it comes out, and four slower when it does not. A new rung begins twelve slower.
- **Whoever knows it already says so.** They can begin from any rung, and nobody asks why; or go up at once with one score, if it is nearly perfect.
- Nothing is lost by going wrong, and nothing goes down.

## What is read

Whole scores, never a loose line:

- **Works of the catalogue** whose hardest rhythm, or whose hardest notes, are those of the rung. The build measures them (`scripts/measure.mjs`, `rhythm` and `reading` in the traits), those of the libraries of other people too.
- **Studies written for the matter in hand** (`core/studies.ts`), where the new thing comes in one bar out of two. As the exercises, the recipe is the id (`x.rhythm.7.20814`), and what an id plays never changes.

## Where

On the stand, the same one where one plays (`hand` in the route), with the accompaniment. What changes is what lies at the bottom:

- **Rhythm: a drum.** The music goes on and does not wait. One strikes each note at its moment, **and only that counts**: until 2026-12-29 the finger had to stay for as long as the note lasted, and it was frustrating, for a drum is struck. The pad still fills for as long as the note lasts. The length is asked for in the few lessons that teach it (`"hold": true`), and from whoever wants it (a switch, off). The drum sounds at once, except through a wireless speaker, where it would come late and lead astray.
- **Reading: a small keyboard.** The score waits for each note, as long as it takes. *In time* is for afterwards: then the music does not wait.

The notes are coloured on the score itself as they go, and at the end the bars that resisted are marked, to go over them by themselves. `core/reader.ts` says what is right and what is not; it is pure. `ui/reading.ts` is the conversation, and `screens/Stand.vue` puts the page and the sound.

It works with any score. That is why the page of each work offers it, **first it is read, and then it is played**: its rhythm on the drum, its notes on the keyboard. That is not a session of playing, and moves neither the level nor the statistics.

## Not there yet

- Games with this, with roads and points. The owner likes the idea and wants each one agreed before it is made.
- Singing the notes with their names, heard by the microphone.
- Going over what was learnt long ago, without being asked.
- The bass clef.
