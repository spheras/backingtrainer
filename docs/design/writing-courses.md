# How the courses are written, and gone over

**Built 2026-12-29**: the course of theory and those of the three teachers were written again in this way. It is for whoever goes on with them, adds an instrument, or mends a lesson; a person or an agent. What a page can be and how a class is written is in [lessons.md](lessons.md), which is the law; what is learnt in each year, in [curriculum.md](curriculum.md); what schools do, in [the syllabuses](../syllabus/README.md).

Why it was done again, said by its owner, who plays the transverse flute and is a beginner in theory:

> “Trying to do something in two sentences is not how music is taught.”
> “Let us learn 6/8, what it is, understand it, I explain it to you again in another way, we see examples, exercises, we write scores in 6/8, is this one right?… do not work like a robot.”
> “The teacher of the instrument does not have to tell you what 6/8 is, because that should be in the course of theory. At most she gives you exercises in 6/8, to practise them on the flute.”
> “Things are not learned with two sentences and on to the next one. There have to be exercises, homework, reading, exams.”

## Whose is each thing

- **Theory explains; the instrument uses.** If a lesson of an instrument says what a beat, a sharp or a bar is, it is in the wrong course. If a lesson of theory speaks of fingers, breath or tongue, too.
- The years go in step, and each unit has in its `needs` the topics that it takes for granted. The checker does not let it ask for one of a later year.
- **Ids are for ever**: of units, lessons and pieces. All the rest of a lesson can change. A new id is short, in English, and in nobody else's course.

## What a unit has

One to three weeks in theory, two to six on an instrument. Between four and eight lessons; in the higher years of an instrument, from three on, because most of the time goes to music.

1. **Classes**: each one teaches *one* thing, in ten to eighteen pages. Heard or done first; then its name; then how it is written or how it is done, slowly, pointing at each thing; **told a second time in another way**; what it is not; is this one right?; done with help, done alone; something of one's own; found in a real work; and two or three questions that go back to the page that explains them.
2. **Practice** (`"is": "practice"`): many exercises and few words.
3. **Homework** (`"is": "homework"`): five to seven pages for another day, that can be done again, some of them away from the instrument.
4. **Review** (`"is": "review"`) at the end of a term or a year.
5. In theory, a **test** for each unit, with half as many questions again as are asked. In theory too, dictation, reading, writing and something made by the student in every unit.
6. In an instrument, `practice` (what is worked on each day, by strands: between two and six in each drawer), `studies`, `works` (three to five to choose from), `notes` before each piece, and a `trial` at the end of each year.

What was learnt comes back: each lesson begins with a page or two of something older.

## How it is written

- By a teacher who speaks to one person, who may be eight or sixty. Common words, one thing at a time, with its reason. `says` may have 300 characters, and a class needs them. No padding, no jokes, no riddles, no praise by the metre.
- **What can be checked**: “three fingers land with one click”, “if you hear a hiss before the note…”. A comparison only for what cannot be drawn: mist on a window.
- Titles say what is learnt.
- Questions are about music, are understood by whoever reads them alone, and never ask for an opinion nor for the sentence that was just above. The first answer is the right one; the app mixes them.
- What is false in general is not taught because it is easier: “a crotchet lasts one beat” → “here, the crotchet is the beat”.
- What schools disagree on is said as it is: “I teach it like this; there are teachers who…”.
- British names in English, with letters for the notes. Spanish as a good teacher speaks it in Spain, never as a translation, and one word for each thing all through a course: *pulso, compás, línea divisoria, plica, nota de reposo* or *tónica* (never “casa”), *grados conjuntos*, *agudo* from D5 and *sobreagudo* from D6 on the flute. Semiquavers are said *ti-ka-ti-ka*.
- The same English sentence may need two translations: `"lesson-id|sentence"` as the key in `es.json` ([make-a-teacher.md](../make-a-teacher.md)).
- Nothing copied from a book: tunes of one's own or in the public domain.

**The body comes first.** Never “it is normal that it hurts”, never a promise, never anything held to the limit. When to stop, when to rest, whom to tell. Dizziness is said before it happens.

**What the app cannot know, it does not pretend to.** Where it can hear (`blow` with a `note`, `tune`), let it hear; a beautiful sound, tight lips or the tongue are for the ear or the mirror of the student (`check`, once in a lesson at the most).

## The way of doing it

1. **The plan** first, of the whole course: units, in order, with what they need, the new notes, the lessons there are and the music. A program checks it: no unit asks for theory that comes later, no piece has a note that has not been taught.
2. **A finished class** as an example, that the owner has liked: `two-big-beats`, in `app/src/core/academy/course.json`.
3. **In parts** of four to eight units, one author each, in folders of their own, and a program that joins them and can be run again. An author finishes one unit before beginning the next, and says in the report what is not finished.
4. **Another one goes over it**, page by page and in Spanish, without having written it, with the doubts of the author in hand. It has never been for nothing: all 27 parts had something false in them.
5. **One more goes over the whole**, for what only shows when the parts are together: the same thing called by two names, explained twice, or said in one part and denied in another.
6. Looked at on a phone, page by page.

## For whoever goes over it

In this order, mending what is found with small and exact changes, and without writing to one's own taste what is already well:

1. **What may hurt.**
2. **What is not true.** Work out each interval, each bar, each fingering, each bar that is named in a real work; do not take the answer on trust. Is the first answer the only one that can be defended? Does the `why` say why? In `spot`, does `heard` differ from `music` exactly where it is said? Do the `notes` of `tell` point at the note that is spoken of (they count from 0, and rests do not count)?
3. **What comes before its time**, and what the syllabus asks for and is not there.
4. **What a beginner alone at home would not understand or could not do.**
5. **The Spanish.**
6. **What is thin or repeated**: the same kind of page four times in a row, three questions in a row.

And what was found again and again:

- `bpm` counts **crotchets**, always: in 6/8, a dotted crotchet at 72 is `"bpm": 108`.
- **A third hand**: silent fingers are done on the instrument *or* on the screen. `blow` without a microphone counts to three and goes by itself; only with `"air": true`, without the instrument, is a finger held on the button.
- In `blow`, `shape` draws how loud the note goes, and `tuned` how high.
- Tunes with nowhere to breathe: a rest or a comma at least every seven or eight seconds.
- Long notes one after another in the highest or the hardest place, without a rest, in `practice` too.
- The answer given away by the page, or always in the same place.
- Drills that begin faster than the lesson taught.
- A bar that is named, and is not that bar: open the score.

## Tools

In `tools/`, with `.venv/Scripts/python` and `PYTHONIOENCODING=utf-8`:

| | |
|---|---|
| `python -m bt.course read [LIBRARY] [unit or lesson …] [--en]` | A course as somebody reads it. Without a library, the one of theory |
| `python -m bt.course fits "D4..D5 -G#4" 1 2 --of LIBRARY` | Which pieces can be played with those notes, the theory of year 1, and up to difficulty 2 |
| `python -m bt.academy [FOLDER]` | Checks the course of theory |
| `python library.py build`, in the library of a teacher | Checks their course: notes that nobody has taught, theory of a later year, texts without translation, pictures that nobody shows |

Pictures of hands: do not draw them, do not deform a drawing, photograph them with `tools/blender/pose.py` (`blender -b -Y --factory-startup -P tools/blender/pose.py -- OUT.webp --teacher LIBRARY/teacher --note B5 --mark`): the hands on the instrument of a teacher, or one alone. What it can do, with examples, is at the top of the file. Look at each one before it goes into a lesson.

In `app/`:

| | |
|---|---|
| `node tests/etudes.mjs PAGES.json OUT` | Studies typed as the music of a lesson, made into scores for a library |
| `python tests/theory_shots.py FOLDER OUT [lesson …]` | A picture of each page of a lesson of theory, on a phone, in Spanish |
| `python tests/lesson_shots.py SITE OUT [lesson …] --of=flute` | The same, of a lesson of a teacher |

What a teacher should still look at, and what the app lacks for a lesson that was wanted, is in the `TODO.md` of each library.
