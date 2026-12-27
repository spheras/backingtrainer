# What the teacher remembers

**Built, 2026-12-27.** `core/memory.ts` (the rules, without texts nor storage), `core/coach.ts` (`memory`, `forget`), `core/teacher.ts` (what is done and said with it), `ui/Notebook.vue`. Tests: `tests/memory.test.ts`, and the scenario `memory`.

A teacher who begins from nothing every day is not a teacher. Ours remembers which places resisted, whether they are getting better, and what does not cost any more; goes back to them; and says so when they come out.

## Where it comes from

From the sessions, like the level: nothing is written down apart, so it is right after deleting a session, bringing a copy or changing these numbers. Only works count. An exercise is the way; the proof is a work.

A **place** is one to eight bars of a piece. What a day says of a bar, from the best witness there is:

1. **The microphone**: wrong most of the times it was heard that day; with as many good as bad, how it ended.
2. **The word of the player**, if nobody was listening: the whole piece, clean.
3. **What they did**: three laps in a row over a passage, or going back twice from the same bar with the score following (`Session.back`). That is no mistake, but it is where they were stuck.

| | |
|---|---|
| Wrong one day | Nothing is said: one slip is nothing. If it comes out the next time, it is forgotten |
| Wrong two days | **It resists** |
| It came out the last day | **It gets better** |
| Clean two days in a row, no slower than when it failed (or from 90 %) | **Overcome**. If it goes wrong again, it resists at once |

Three places of a piece at the most. With more, it is not a place that is hard but the piece, and that is for the tutor.

A **side** of playing is one of the seven of `core/skills.ts` (high notes, fast notes, coming in on time…). It is said to resist when, over three days and at least twenty notes, under 80 % come out *and* it goes worse than the rest of what was played in those same times. That comparison is what makes it fair with an ear that errs: if everything goes badly, or the microphone is bad, it is nobody's weak side.

**Nothing heard before 2026-12-27 is used** (`Hearing.at` is missing there): until then the ear could take the band for the player, and gave perfect marks to silence.

## What is done with it

- **A step of the class**, *Memory*, before the study: one place of another work, from the bar before, a little slower if it resisted. It takes two minutes. What resists in the work of the day is seen to in the work itself.
- **When**: what resists, the next day; what gets better, after two; what is overcome is looked at again after 7, 21 and 60 days. After five days going wrong it rests for a week. Among alike, the one that has waited longest; what was left over 45 days ago, last of all.
- **In that step** the teacher asks for it slower once, if it does not come out, and then goes on: it is one more day, and there will be others.
- **Before the first note** of a work with a place that resists, every other time, the teacher points at it. After it, if it came out, says so.
- **On opening the class**, what was overcome the last day; and some days, how one of the sides goes.
- **The exercises** of the unit that help with the side that lags behind come first, and so do new works that ask for it (`focus` in `core/tutor.ts`).
- **Homework** is the place that resists, if there is one.

## The notebook

In the class, and in the statistics (*Memory*): what resists, what gets better and what is overcome, with a button to play each place. A place can be forgotten, because the ear may have been wrong or because one simply does not care (`TutorPrefs.forgot`). It comes back only if it goes wrong again on two days.

## What it does not do

- It never counts days without playing, nor compares with anybody.
- Children are not told any of it.
- It does not know *why* a place goes wrong. It can say which side of playing goes wrong most in it, and no more.

## Next

- Notes that are always sharp or flat (`Hearing.cents` is already kept).
- What went wrong in the exams of reading, rhythm and theory, topic by topic.
- With the score following, whether a note was wrong, early or late: `live-ear.md`.
