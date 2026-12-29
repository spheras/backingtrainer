# How one teaches: the mechanisms of the academy

**Agreed 2026-12-29; built.** The owner: "once the syllabuses match, you will have to make standard ways of teaching for every instrument. Mechanisms, I mean: teachers can propose how the classes are shared out in the week and in the day, which kinds of exercise they use, with which tools. The core has the mechanisms and the tools; the teachers use them with the contents they choose, some fixed (scores) and some dynamic, which may be exercises invented for that very moment. But always with the mechanisms that the academy offers."

So there are two sides, and the line between them does not move:

| The academy (code, the same for everybody) | The teacher (data, in their own library) |
|---|---|
| How a class is shared out among its parts, and what is left out when there is little time | Which parts there are, what they are called, what each one is for and how much it weighs |
| How the week goes round, and what happens to a class that could not be | Which parts each class of the week has |
| How an exercise is written, engraved, played, heard and marked | Which ones, for what, and in which unit |
| How the notes learnt this week, or the bar that resists, become an exercise | That it should be so: `new`, `known`, `hard` |
| Which one comes today, and when it is done | How many there are to choose from |
| The kinds of page of a lesson, the dictation, the homework, the tests | What they say |
| What has to be known before, and what happens if it is not | `needs` |

Nothing in the app knows the name of a part, of a teacher or of an instrument. A teacher that says nothing of this has the class of before: an exercise of sound, one of technique, a study and a work.

## The parts of a class: `plan`

```json
"plan": {
  "strands": [
    { "id": "body", "title": "Breath and posture", "why": "Before the flute, the body: it is what blows.", "share": 0.5 },
    { "id": "sound", "title": "Sound", "why": "Long notes: each one as good as the best.", "share": 1.2 },
    { "id": "fingers", "title": "Fingers", "why": "The change that does not come out, slowly.", "share": 1, "room": 15 },
    { "id": "keys", "title": "Scales", "why": "The key of the week, by heart.", "share": 1, "room": 20 }
  ],
  "week": [["sound", "fingers"], ["sound", "keys"], ["body", "sound", "keys"]]
}
```

A **strand** is something that is worked on all the year, a little each day: the breath, the sound, the fingers, the tongue, the keys, reading. They come in the order in which they are written, before the study and the work, which go on being chosen as before. `share` is how much of the time, against the others (a study is 2.2 and the work 3.6), and `room`, from how many minutes of class on. With little time there are fewer things, and none is done in a minute.

`week` says which strands the first class of the week has, the second, and so on; after the last one it begins again. Without it all of them are in every class. A unit may have a `week` of its own, for whoever wants the first month different, and `weeks`, how long it usually takes: it is said in the syllabus, and nobody is hurried or held back by it.

## With what each one is worked on: `practice`

```json
"practice": {
  "sound": ["x.hold.new.long", "x.long.G.major.5.tongued"],
  "fingers": ["x.change.B4-C5.legato", "x.change.hard.legato"],
  "keys": ["x.scale.G.major.5.slur2", "x.scale.G.major.5.two2"]
}
```

It takes the place of `sound` and `technique` in the unit. From each drawer comes **one a day**: the one that has been played least, and among those, the one that was left the longest ago. A strand that a unit does not name goes on with what the last one said: what is worked on every day need not be said every time.

A drawer holds three kinds of thing, all of them called by an id:

1. **Fixed**: a piece of the library, a scale, an arpeggio (`core/drills.ts`).
2. **Made to order**, with the notes that the teacher writes: `x.change.C5-D5.legato` (`core/workshop.ts`).
3. **Made on the day**, with a word in the place of the notes, and it is the app that knows which they are:
   - `new`: those of the last lesson of notes that has been given; if it was one alone, with its neighbours;
   - `known`: the ones there are, near the new ones and in a key that holds them; the first is the one that a tune goes home to;
   - `hard`: those of the bar that resists in what is being studied (`core/memory.ts`). When nothing resists, that exercise is not there today.

## The tools of the workshop

`x.` + tool + notes + how. Notes go from low to high or as they are to be played, joined with a hyphen; a sharp is an `s` (`Fs4`).

| Tool | Notes | How | What it is for |
|---|---|---|---|
| `hold` | 1 to 8 | `short` (three beats), `long` (eight), `swell`, `fade` | One note after another, with its breath |
| `change` | 2 or 3 | `legato`, `tongued` | A change of fingers, there and back, in minims, crotchets and quavers |
| `leap` | 2 to 8 | `legato`, `tongued` | Two by two, joined by the air alone: octaves, fifths, harmonics |
| `tongue` | 1 to 6 | `crotchets`, `quavers`, `mixed`, `staccato`, `triplets`, `semiquavers` | The tongue, on notes that do not move |
| `rhythms` | 3 to 16 | `all`, `slow` | A passage in even notes, long–short, short–long, and quick: how a hard bar is made even |
| `figure` | 2 to 10 | a step of the ladder of rhythm, and a number | A rhythm that has been learnt, over these notes |
| `tune` | 3 to 10 | a step of the ladder of rhythm, and a number | Eight bars never seen before: reading at sight |

`figure` and `tune` have a number at the end (`x.tune.G4-A4-B4.3.217`): another number is another page. With a word instead of the notes the number is not written, for it is that of the day. **What an id plays never changes**, because the progress of people hangs from it: a rule that has to change gets another name.

They are scores like any other: they are engraved, they have a speed, loops, a metronome and the voice of the instrument, and they are heard and marked.

## How it moves on

A unit is over with four of its strands played in it (or all of them, if there are fewer), one study and one work that go well, or when one says “I know this already”. What was made on the day counts as one exercise whichever notes it had.

An exercise that has never been played begins at the `tempo` of its unit, and not at that of its page: the same scale goes slower in the first year than in the last. From then on, at the speed at which one left it.

A year is closed with an **exam of playing** (`trial`), whose parts, lots and marks are written by the teacher and carried out by the app: [exams.md](exams.md#the-exam-of-playing).

## What has to be known before

`needs`, in a unit and in a lesson: topics of the theory of Maestro Tutti, which is the first course for every instrument. A unit cannot need a topic of a year later than its own, and the checker says so; so the two courses cannot come apart without somebody noticing. What each year has on both sides: [curriculum.md](curriculum.md). The app shows what is missing, and a door to it; nothing is closed (`theory.md`, *One thing on top of another*).

**The teacher of an instrument does not explain what theory explains.** She counts on it, and says how it is done on her instrument: not what 6/8 is, but two pushes of air in each bar.

## The rest of the tools

They were there already, and they are part of the same box:

| | Where |
|---|---|
| Lessons: twenty-seven kinds of page; explaining on the wall, comparing, “is this right?”, writing bars, dictation, finding the bar that is wrong | [lessons.md](lessons.md) |
| Exercises made to measure: a teacher asks for “bars with these notes, and look for this one”, “with the dotted crotchet”, or “with what this person finds hard”, and they come, in phrases that repeat and change, until it comes out (`practise`, `core/maker.ts`) | [lessons.md](lessons.md), [make-a-teacher.md](../make-a-teacher.md) |
| A lesson that is a class, practice, homework or a review | `is`, in the same place |
| Homework of the class, and what is brought from it | [class.md](class.md) |
| Months of rhythm and reading, on whole pages | [training.md](training.md) |
| Echo, question and answer | [by-ear.md](by-ear.md) |
| What resisted comes back some other day | [memory.md](memory.md) |
| Tests of a topic, exams of a course, marks of the works | [exams.md](exams.md) |

## A teacher asks, and the app makes it

Think of a teacher as somebody who gives a class and says to the app: “a page with the dotted crotchet, until it comes out”. They do not write each bar, nor have to know how it is made; and it is not a screen where whoever learns fills in a form. So the order says **what** is practised (`step`, `figures`, `notes`, `music`, or `whose` it is), **how** it is answered (`on`) and **until when** (`goal`), and nothing else. Whether a lesson has a ribbon, and for what, is up to each teacher.

- The notes that go with a new one make a scale with it. Seven neighbours in a row, half a tone apart, are not a tune, and nobody learns to read with them.
- There are no lives and no hurry. What does not come out returns after the next phrase, and the drum slows down a little until it does.
- What is missing: the ribbon in the class of each day, outside the lessons. There, the exercises made to measure are still scores (`core/workshop.ts`).

## Checked

`tools/bt/library.py` (`unplanned`): strands that are not there, the same exercise twice, an exercise that asks for notes that have not been taught yet. `app/tests/workshop.test.ts`: every tool, with many notes and seeds, has bars that add up, ties that join a note with itself, tunes that come home, and the same page for the same id.

## Not there yet

- A strand of **pages of sound and body** without a score: the head joint alone, breathing. Today they are lessons.
- Trills and mordents as a tool, and harmonics with their own fingering.
- That the teacher says a sentence of their own about an exercise made on the day, and not only about its strand.
