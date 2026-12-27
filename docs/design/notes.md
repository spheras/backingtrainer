# The instrument itself

Built on 2026-12-27. The course had music for every level and nothing about the instrument: how it is put together, how it is held, where the fingers go. On a flute one learns the notes one by one, and each brings its position. The owner asked for it for every instrument.

## What was agreed

- **It belongs to the teacher.** The drawing, the positions and the lessons are data of their library, as the course is. The app knows how to draw shapes, to play a note and to listen to one, and does not know what a flute is.
- **A lesson comes with the unit that needs it**, and before the class of the day: the notes of a unit are learnt before they have to be played. `tests/course.test.ts` checks it note by note, in the exercises, the studies and the works.
- **Nothing is closed.** “I know this already” is always beside it, whoever starts the course further on is taken to know what comes before, and any lesson can be opened again from the map.
- **Short.** At the most a few sentences, each in its page, with her face; a picture where words are not enough.
- **From the score too**: with the pencil of the fingerings, the position of the note that was touched.

## A lesson

1. What there is to know, one thing on each page.
2. Each new note: on the staff, its name, the fingers on the drawing (each hand with its own colour, and also said in words, for whoever does not tell the colours apart), one piece of advice, how it sounds, and whether it comes out.
3. Without looking: the new ones twice each and some of before, in any order. If the microphone is on, the one that comes out goes on by itself; if not, one says so.

The ear asks for the note held for about half a second. It says which one it hears instead, and if it is the same an octave away, which on a wind instrument is a matter of the air and not of the fingers. It is not marked, and nothing of it goes to the statistics.

## The map

All the notes of the instrument, by octaves: those that are known, painted. Touching one shows its position, and the lesson where it is taught. It is reached from the class and from the exercises.

## The drawing answers

Asked for by the owner afterwards: to see the instrument as it is, and move its keys. A teacher may bring a drawing of the whole instrument, `board.webp`, with every key where it is (`tools/blender/boards.py` makes in three dimensions those of the recorder and the melodica; that of the flute is a picture of a real one, body and foot, with a window for the keys of the thumb, which are behind. The first one was a fingering chart dressed in metal, and whoever plays the flute did not recognise it), and the shapes of `board` go over it, where the keys are. On a narrow screen a long instrument goes in two rows.

Any key can be pressed with a finger, and it says what sounds with that position, or that it is none (`core/fingers.ts`). `ui/Explorer.vue` goes both ways: from the note to the fingers and from the fingers to the note. The last part of a lesson asks for the position on the drawing itself, and so does the exam of positions. On a keyboard each key has its name on it.

## More than one kind

A German and a Baroque recorder look the same and differ in F and F sharp. `kinds` has them with how to know which one it is; the first one is what most people have, and each student says which one they have before the first lesson with notes, and may change it in the map.

## Left for later

- Practising the change between two notes that are hard together, which is where fingers really fail.
