# Playing by ear

Built on 2026-12-27. In the first weeks everything came from a page, and a child who only reads learns that music is a drawing. School does the opposite: the teacher plays, and the class gives it back. It also needs nothing: no piece, no recording and no reading.

## The two games

- **The echo.** They play a few notes, and the student gives them back. Each one that is found lights up, and stays; for the others it only says “a little higher” or “lower”. It can be heard again as many times as one likes, and the notes can be shown. Two in a row at the first try, and the next one is a note longer; it can also be made longer or shorter by hand.
- **Question and answer.** They play a tune that stays in the air, and the student invents the end. Nothing is marked, because nothing can be wrong. All that is said is whether it has come home, and then both parts sound one after the other.

They are in the lessons (`game`, in [make-a-teacher.md](../make-a-teacher.md)), in the map of the notes, and in the class of the day, for whoever has already met them.

## What was decided

- **Only notes that are known.** `core/echo.ts` looks for hands of three to five neighbouring notes with a home among them, in whatever has been taught, so there is always something to play and never a finger that nobody has shown.
- **Invented on the spot.** The tunes are not data. They go mostly by step, seldom leap further than a third, and an echo rests at home, which is what makes it possible to remember it.
- **An octave away is right.** Whoever finds the tune lower or higher has found it.
- **The rhythm is not judged.** Only the notes and their order. A child looks for the second note, and that is what the game is about.
- **Without a microphone** it works too: one listens, plays, and says whether it came out.
- **Nothing is counted.** How far one got is kept, to begin there next time; it does not go to the statistics nor to the course.

## Traps already paid for

- The microphone hears the teacher too. It is not listened to until their last note has died away (`ECHOES`, in `ui/hearing.ts`).
- The same note twice is one note if there is no hole between them. It counts as two after a cut, or if it goes on for longer than any single one (`Notes`).
- With only two notes there is no home. The first one counts as such.
