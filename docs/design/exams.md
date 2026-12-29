# Exams, marks and prizes

Built on 2026-12-27. The class said what to play and listened to it, and nothing asked what one knows. The owner wanted teachers to examine: reading, rhythm, theory, the fingers, the works themselves; with medals and certificates; and made so that more can be added later.

## What was agreed

- **One melody instrument, one note at a time.** Reading is asked with single notes, and several notes always one after another. No stacked chords: whoever plays the flute never reads one.
- **For people in the middle.** Grade 1 exists for school, but the weight is in what somebody who already plays still doubts.
- **It never counts against anybody.** An exam can be repeated as often as one likes, the best result stays, and practising one has no end and leaves no mark. The class goes on whether they are taken or not.
- **It grows.** A new subject is a file of the app; a new exam of a teacher is only data.

## Three kinds

**Of the academy** (`core/exam/`). Four subjects, *reading*, *rhythm*, *theory* and *positions*, with five grades each, on the scale of the pieces. The questions are written by rules, so no two exams are alike: ten each, and eight pass it. The one about positions belongs to the instrument at hand and needs its teacher.

| To add | What it takes |
|---|---|
| Another kind of question to a subject | A function `Make` and a line in its `plan`, with its share in each grade |
| A subject | A file with a `Subject` and a line in `SUBJECTS` (`core/exam/index.ts`). The hall, the grades, the certificates and the proposals come by themselves |
| A way of answering | A `kind` in `question.ts` and how it looks in `ui/Question.vue` |

**Of a teacher.** `exams` in `teacher.json`: a bank of questions written by hand, about what one needs to know to play that instrument (what to do when something does not come out, how it is taken care of), from which some are drawn each time. With a drawing, or a line of music that is seen or heard. See [make-a-teacher.md](../make-a-teacher.md#exams).

**The works** (`core/audition.ts`). The best exam is to play. When a work is played from the first bar to the last, with the microphone on and without the guide, it gets a mark out of ten: 70 % the right notes, 30 % the notes in their moment. Half of the notes right is a zero, since that comes out by chance. Below 80 % of the speed there is no mark, and between that and the whole speed up to one point is taken off.

The ear has its doubts, and they are never the fault of the player: a doubtful note does not count, and if more than a third are doubtful there is no mark, and the page says why. Marks are not stored: they come out of the sessions, so a better rule corrects the past too.

## What is worth asking

The owner met “Which clef does a cello nearly always read?” in an exam of theory. It was right, and it was explained in a lesson, and it was of no use to anybody there. Then “Which note does the scale of G major need?”, and “With one flat, which notes change?”: those were worth asking, and nobody could tell what they were asking. All the questions were read again, twice, and what came out of it holds for every new one, of the academy or of a teacher.

A question is **worth asking** if the one who knows the answer reads, understands or plays better than the one who does not. So these are left out:

- What is only trivia: dates, makers, which composer belongs to which time, how other instruments are written or built.
- What no instrument of the academy uses. There is only the treble clef: that there are others is said once, and they are neither taught nor asked until there is a teacher whose instrument reads them.
- Names that serve for nothing afterwards, such as mediant or supertonic, and words that nearly no score has.
- Opinions, and what anybody answers rightly without knowing anything.
- What nobody can be expected to do, such as telling the name of a song from its first notes on paper. It asks which songs one knows and not whether one reads. Three readers let that one through, and the owner laughed: before anything else, imagine a student answering it.

And it is **well asked** if it is understood by whoever reads it alone, without the lesson, for that is how it comes in an exam:

- It says what it is about: *the key signature has one flat*, and not *with one flat*. It says compared with what, and where one has to look.
- It uses the word of the trade or an everyday one, and never a figure of speech: a scale *has* an F sharp, and does not *need* it. In a lesson, where the sentence above explains it, a melody may want to go home; in an exam, not.
- All the answers are things of the same kind that answer that question, and none of the wrong ones can be defended.
- What it asks has been explained before, in that course or in one before. Nothing asks a flute player about the keys of a piano.
- The reason, afterwards, teaches: it does not repeat the answer.

What can be watched by itself is watched by `app/tests/asked.test.ts`: each fact names the topic that explains it, no word or sign is asked before the course where it appears, no other clef comes out, and some turns of phrase are forbidden. Whether a question makes sense, only somebody who reads it can tell: read it aloud, in both languages, to somebody who has not seen the lesson.

## The exam of a course

`core/exam/course.ts`, and its screens in `ui/exam/`. Seven parts, in any order and on as many days as one likes. What is passed is kept.

| Part | What is done | To pass |
|---|---|---|
| `theory` | Up to 52 questions: 30 about the topics of the course that have a test, at least one of each, and 22 of reading, rhythm and theory of that grade | 80 % |
| `writing` | Notes put on the stave with the finger, with their signs, and the notes of a line that its signature changes | 80 % |
| `dictation` | Three melodies and three rhythms, that are heard as many times as one likes and written down | 80 % |
| `reading.1`, `reading.2` | A whole score at the stand, never seen before, on the keyboard. In course 5, in time | 90 %, at the first touch |
| `rhythm.1`, `rhythm.2` | The rhythm of a whole score, on the drum and with the metronome. From 70 % of its speed in course 1 up to the whole of it in course 5 | 90 % |

How hard the scores are is not written anywhere: it is the last step of each ladder ([training.md](training.md)) whose theory belongs to that course or to one before. So a new step, or a topic that changes course, moves the exam with it.

With the last part the course is **accredited**, and all those before it: their topics count as settled for every teacher, the training goes on from the next step, and there is a certificate. Nothing is ever taken away by failing, and nobody has to take it: seeing the lessons, or saying “this one I know”, still opens the same doors.

## The exam of playing

`core/trial.ts` (the lots and the marks, pure), `core/examiner.ts` and `ui/exam/PlayingExam.vue`. A year of an instrument is closed by playing, and not by answering questions about it. The teacher writes the parts in the last unit of the year (`trial`, in `teacher.json`): scales, long notes, a study, a work, something at sight; with what may come in each and what it is worth, a hundred in all.

- **It is drawn**, and it is drawn again each time that it is taken.
- **It is played at the stand**, as everything else: with its accompaniment, and marked by what the microphone hears (`markIn`). For whoever plays without the microphone, by what they say themselves: “clean”, “some mistakes”, “lost”.
- **A slip is not a failure**: of each thing, the best of the first three times. At sight, only the first.
- **On as many days as one needs.** What is played for the exam is practice too, and counts as such.
- With 60 it is passed, and with 90 it has honours; there is a certificate. If not, it says what is left to work on, and lots are drawn again whenever one likes.
- What cannot be played on this device (a piece that is not there) takes nothing from anybody.
- It is proposed when the rest of the unit is done. The unit is over with it, or with “I know this already”: nobody is held back.

## Prizes

- A **certificate** for each exam and for each work with a pass, and a **diploma** for a whole grade. It is an image with the name of the student, to save, share or print. It is something between the student and the app: it has no official value, and nothing in it pretends otherwise.
- **Medals** (`core/medals.ts`), of several steps, for playing days, works, the course, the exams, marks and games. They are worked out from what is kept; only the date is written down.

## The teacher proposes them

With a teacher of an instrument, when half of the units of a level are done, the class shows an exam of that grade, one at a time; and that of playing, when it is the only thing left in its unit. “Later” leaves it for a week. Never two, and never before the music.

## What hangs for ever

The ids: `play-tutti-flute.famous-tunes` (the unit that brings it), `theory.1`, `course.3.reading.1`, `positions-flute.2`, `tutti-flute:playing`. If the questions of an exam change so much that it is another one, give it another id.

## Left for later

- Sight-reading: a short tune never seen, played with the microphone on, once.
- Asking again, in the class, what was failed in the last exam.
