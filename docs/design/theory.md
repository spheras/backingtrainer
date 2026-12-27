# The class of Maestro Tutti: reading and theory

**Agreed 2026-12-27; being built.** The owner: "in the academy there should always be a teacher who is not of an instrument, but of musical theory and reading. That one would not be in another repository, but in the main one, with lots of exercises, without an instrument."

It is Maestro Tutti, the head of the academy, who already opens the door and presides over the exams. He is there for everybody: whoever has a teacher, whoever has none, grown-ups and children.

## What it is

- **A course in five grades**, on the same scale as the pieces and the exams, in short units. Each unit has an aim, a few lessons of five minutes made of the pages of [lessons.md](lessons.md), and something to practise without an end, which the app writes itself (`core/exam`). When the units of a grade are done, he proposes the exam of that grade.
- **Nothing in the hands.** Where one has to play, there is a keyboard on the screen, two octaves from middle C, or the voice, or clapping.
- **Sound before sign.** First it is heard and done, then it has a name, and only then it is written. Each thing comes back in the next lessons.
- **For those in the middle, too.** Grades 3 to 5 are not a summary: they have what somebody who already plays still doubts, such as compound time, minor scales, intervals, transposing, ornaments and forms.
- One melody at a time, as in the exams. Two notes sound together only to speak of the interval that they make, and chords are played one note after another.

## Where it is

In the class. Whoever has a teacher finds him beside their own class, and it does not count against its time: it is another lesson, for when one likes. Whoever has no teacher finds him in their place, since the page of the class is there for everybody now. Children have his lessons as another thing to do.

## How it is made

`core/theory.ts` brings the course when somebody goes to the class, and knows what is done; `screens/Theory.vue` is the page (`route.theory`: empty, the road; if not, a lesson, in `ui/TheoryLesson.vue`), and `ui/LessonPage.vue` a page of a lesson, the same for him and for the teachers. `ui/tool.ts` puts the keyboard of `core/keyboard.ts` where the others have their instrument.

`app/src/core/academy/course.json`, with the lessons in the format of the teachers, and `es.json`, their Spanish. It is data in the app, checked by the same rules (`python -m bt.academy`); `python tests/theory_shots.py` photographs them. What is done is kept as the lessons of any teacher are, under `academy`, in the student and not in what each teacher knows of them. Ids are for ever.
