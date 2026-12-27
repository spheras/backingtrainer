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

**Of a teacher.** `exams` in `teacher.json`: a bank of questions written by hand, about anything (the history of their instrument, how it is taken care of, the tunes of the course), from which some are drawn each time. With a drawing, or a line of music that is seen or heard. See [make-a-teacher.md](../make-a-teacher.md#exams).

**The works** (`core/audition.ts`). The best exam is to play. When a work is played from the first bar to the last, with the microphone on and without the guide, it gets a mark out of ten: 70 % the right notes, 30 % the notes in their moment. Half of the notes right is a zero, since that comes out by chance. Below 80 % of the speed there is no mark, and between that and the whole speed up to one point is taken off.

The ear has its doubts, and they are never the fault of the player: a doubtful note does not count, and if more than a third are doubtful there is no mark, and the page says why. Marks are not stored: they come out of the sessions, so a better rule corrects the past too.

## Prizes

- A **certificate** for each exam and for each work with a pass, and a **diploma** for a whole grade. It is an image with the name of the student, to save, share or print. It is something between the student and the app: it has no official value, and nothing in it pretends otherwise.
- **Medals** (`core/medals.ts`), of several steps, for playing days, works, the course, the exams, marks and games. They are worked out from what is kept; only the date is written down.

## The teacher proposes them

When half of the units of a level are done, the class shows an exam of that grade, one at a time. “Later” leaves it for a week. Never two, and never before the music.

## What hangs for ever

The ids: `theory.1`, `positions-flute.2`, `tutti-flute:tunes`. If the questions of an exam change so much that it is another one, give it another id.

## Left for later

- Sight-reading: a short tune never seen, played with the microphone on, once.
- Dictation: writing what is heard on the staff, note by note.
- Asking again, in the class, what was failed in the last exam.
