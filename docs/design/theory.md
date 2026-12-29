# The class of Maestro Tutti: reading and theory

**Agreed 2026-12-27; built, except what is said at the end.** The owner: "in the academy there should always be a teacher who is not of an instrument, but of musical theory and reading. That one would not be in another repository, but in the main one, with lots of exercises, without an instrument."

It is Maestro Tutti, the head of the academy, who already opens the door and presides over the exams. He is there for everybody: whoever has a teacher, whoever has none, grown-ups and children.

## What it is

- **Five courses**, on the same scale as the pieces and the exams, and each one with its topics. Each topic has an aim, a few lessons made of the pages of [lessons.md](lessons.md), and something to practise without an end, which the app writes itself (`core/exam`). When the topics of a course are done, he proposes its exam.
- **It has an end.** Whoever gets to it knows all the theory that is needed to play, and from then on the whole class is for the instrument.
- **Nothing in the hands.** Where one has to play, there is a keyboard on the screen, two octaves from middle C, or the voice, or clapping.
- **Sound before sign.** First it is heard and done, then it has a name, and only then it is written. Each thing comes back in the next lessons.
- **For those in the middle, too.** Grades 3 to 5 are not a summary: they have what somebody who already plays still doubts, such as compound time, minor scales, intervals, transposing, ornaments and forms.
- One melody at a time, as in the exams. Two notes sound together only to speak of the interval that they make, and chords are played one note after another.

## One thing on top of another

"To explain the key signature", the owner said, "I need to be very sure that they can read each note of the stave, that they know what a sharp is, and the clef. And how do we know it?"

- Each topic says what it `needs`: others, always before it in the course.
- On getting to one, there is a list of what has to be known (`ui/Needs.vue`). **What was passed in the app is ticked already**; the rest is asked, and the student is believed (`known`). A tick stays for ever, and is not asked again. Beside each one there is a door for whoever says *this one I do not know*.
- Some topics have a test of their own (`test`; `core/exam/topic.ts`), partly written by a rule and partly drawn from a bank. Where there is none, its lessons are enough.
- Any topic can be opened at any moment to go over it. **Nobody is locked out**: one is told what is missing, and decides.

## Only what one uses

There is one clef, the treble one, because it is the one that every instrument of the academy reads. The course says once that there are others. The bass clef and those of C come when a teacher brings an instrument that needs them, and not before. In the same way there is nothing about composers, dates, or how instruments that nobody learns here are written. What is worth asking is told in [exams.md](exams.md#what-is-worth-asking), and it holds for what is worth teaching.

Still to be written, and it is all used: common time and cut time with their signs, pages of 12/8, an accidental that crosses the bar line on a tie or that does not count in another octave, courtesy accidentals, a key signature that changes in the middle of a piece, *fp*, *simile*, and dots under a slur.

## Side by side with the instrument

Everybody who enrols learns two things: theory, which is the same for all, and an instrument.

- **The time is shared**: a third of the class is with him, from four minutes to fifteen, while there is any theory left. It can be switched off, as everything.
- **Each unit of a teacher says which topics it needs** (`needs` in teacher.json), and shows the same list. The topics are a list that the checker knows (`THEORY` in `tools/bt/library.py`), and no unit can ask for one of a course above its own level.
- **A work is offered if it can be read**: the build measures the hardest rhythm and the hardest notes of each, and `core/reads.ts` compares them with what is known.
- **And if it can be played**: never with a note beyond those that the teacher has taught (`within` in `core/coach.ts`). That is the other lock, and it is of the teacher: high G may have been read months ago and still be too hard for the fingers.

Reading itself is not learnt in a lesson, but in the ladders of [training.md](training.md).

## Where it is

In the class. Whoever has a teacher finds him in the plan of the day, with his part of the time, and beside it whenever they like. Whoever has no teacher finds him in their place, since the page of the class is there for everybody now. Children have his lessons as another thing to do.

## How it is made

`core/theory.ts` brings the course when somebody goes to the class, and knows what is done; `screens/Theory.vue` is the page (`route.theory`: empty, the road; if not, a lesson, in `ui/TheoryLesson.vue`), and `ui/LessonPage.vue` a page of a lesson, the same for him and for the teachers. `ui/tool.ts` puts the keyboard of `core/keyboard.ts` where the others have their instrument.

`app/src/core/academy/course.json`, with the lessons in the format of the teachers, and `es.json`, their Spanish. The app does not bring all of it at once: `app/scripts/academy.ts` parts it when it is built, the contents on one side and the pages of each year on another, and a year comes when one of its lessons or tests is opened. It is data in the app, checked by the same rules (`python -m bt.academy`); `python tests/theory_shots.py` photographs them. What is done is kept as the lessons of any teacher are, under `academy`, in the student and not in what each teacher knows of them. Ids are for ever.

## In which course one is

It is said, and it stays in sight. On enrolling, Maestro Tutti asks how one reads and the teacher how far one has got; then comes a page with the two courses that come of it, what is learned in each, and a button to go one down or one up (`ui/Placed.vue`). From then on they are at the top of the class (`ui/Seats.vue`), with the topic of today: a touch opens the syllabus, where one's place is marked and can be changed. Theory and the instrument need not be in the same course: whoever plays by ear reads less than they play.

## Proving a course

Whoever knows a course already can say so and be believed, or prove it: each course has an exam that gives it whole, without its lessons, together with those before it. It is long, it is about doing things and not about choosing among three answers, and its parts are kept from one day to another. It is offered where one says where to begin, at the end of each course in the syllabus, and in the class when all the topics of a course are over. It is described in [exams.md](exams.md#the-exam-of-a-course).
