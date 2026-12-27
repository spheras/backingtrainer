# Lessons one does

**Agreed 2026-12-27; being built.** The first lessons were sentences with a picture now and then. The owner tried those of the melodica: "nobody can learn like this; *your fingers are 1 2 3 4 5* is something no child understands". They are right. A teacher in a room does not read out instructions: shows, takes the hand of the child, puts the finger where it goes, says *now you*, looks, and says *that is it*.

So a lesson is a chain of things **to do**. Each page has one idea, something to look at or listen to, and something to touch, blow or play. What is done is answered at once.

## What a page can be

A page is a step of the lesson. It always has `says`: one or two short sentences, read aloud, that a child of seven understands. Besides it, **one** of these:

| | What the student sees and does |
|---|---|
| (nothing), `picture` | Only looks. For the first page and the last, and little else |
| `show` | The instrument with these parts pressed, and the hands on it: `{"press": ["g4"]}`. With `"off": true` the fingers rest and nothing is pressed |
| `finger` | A drawn hand. The teacher says a finger and the child touches it on the drawing; it waves. `{"hand": "right", "ask": [1, 3, 5, 2]}`: the thumb is always 1, whatever number the instrument writes on it (`numbers`) |
| `find` | Touch it on the drawing of the instrument, and it sounds. `{"notes": [67, 69, 71]}` one after another, with the next one lit up; with `"hidden": true` it is not lit until it goes wrong; with `"any": true` all of them in any order ("find every C"). `parts` instead of `notes` for what is not a note: the two black keys, the mouthpiece |
| `tune` | A little tune in three times: **listen** (the notes light up on the stave and the fingers move on the instrument), **touch it** on the drawing, **play it** on the real one, by microphone or saying so. `{"music": "G4 A4 B4:2", "bpm": 60}`. `words` are syllables or numbers of fingers, one for each note. `"ways": ["listen", "play"]` leaves some of the three out |
| `blow` | A boat that sails while the sound holds: by microphone, or by holding a finger on the screen while one blows. `{"seconds": 4, "times": 3}`; with `note`, that one, and with `exact`, in its octave. `air`: only air, without the instrument, and then the microphone is not offered |
| `clap` | A rhythm with the finger, after hearing it: `{"music": "C5 C5:0.5 C5:0.5", "bpm": 72}`. `words`, one for each note, are written under it and light up as it is heard: `["ta", "ti", "ti"]` |
| `ask` | A question with drawings, music or words for answers, as in the exams: `{"ask": "...", "say": ["right", "wrong"], "why": "..."}`. A wrong answer is explained and asked again |
| `help`, with any of these | What may go wrong there, as whoever it happens to would say it: `[{"if": "It squeaks", "do": "Blow less."}]`. A button for each, and the teacher answers |
| `order` | Cards out of order, to be put right: how the flute is put together, what is done first. A list of `{"says": "...", "picture": "..."}` as it should be |
| `check` | What to look at in oneself, with the instrument in the hands or in a mirror: `["My shoulders are down", "..."]`. Nothing is ticked: the app cannot see it. Only for the body and the instrument, once in a lesson at the most, and never in theory |
| `staff` | A line of music to look at and touch: each note sounds. `{"music": "...", "names": true}` |
| `place` | Put a note on the stave with the finger, or on the drawn keyboard: `{"notes": [67, 71]}` |
| `tell` | Music on the wall that stays there while the teacher explains it, one thing after another: `{"music": "...", "by": "...", "beats": [...]}`. Each beat says something and lights up the notes it speaks about, or plays them. For what does not fit in a sentence |
| `mend` | A line that sounds wrong until the student finds the notes that need a sharp or a flat: `{"music": "...", "gather": 1}` gathers them at the end into the signature |
| `score` | A whole page of music, tapped on a drum and touched on the drawn instrument, for as long as it takes: `{"title": "...", "music": "...", "ways": ["drum", "keys"]}` |
| `drill` | Questions written by the app itself: `{"subject": "reading", "grade": 1, "long": 5}` |

After the steps come, as before, the new `notes` one by one, the same ones without looking, and the `game`.

## The hands

A child learns from seeing the hand on the instrument, and has to see a hand that could be theirs.

- **On a flute, real ones.** The teacher brings a picture of two hands that hold it, `instrument.grip`, with the place of each fingertip. The keys are lit on the drawing of the instrument, and the same fingers on the picture: full, the ones that go down; a ring, the ones that wait. Hands were first drawn flat over the tube, as on a piano, and that is not how anybody holds a flute: the owner laughed at them. A wrong posture is worse than none.
- **On a keyboard**, where they do lie flat, or without that picture, the app draws them: five fingers, each with its number. It has to know where they rest:

- On an instrument where each finger has its own hole or key (flute, recorder), from `hand` and `finger` of each part of the `board`.
- On a keyboard the hand moves: `hands` in the lesson, or in one step, from the thumb to the little finger: `{"right": ["g4", "a4", "b4", "c5", "d5"]}`. An empty text is a finger that touches nothing.

`numbers` in the instrument says what is written on each finger, from the thumb to the little one, if it is not 1 to 5: `{"left": ["0", "1", "2", "3", ""], "right": ["", "4", "5", "6", "7"]}`.

## Does this page stay?

The owner opened a lesson of Maestro Tutti, read *“Walk with a slow beat. Inside each step say ti-ti, and then ti-ka-ti-ka”*, with two boxes under it, *“Two syllables fit in each step”* and *“And four, all equal”*, and asked: what is this? Do I tick it? What for? Is it an exercise? They were right, and no reader of the text had seen it: it reads well, and nothing happens in it. So each page has to pass these, in this order, looking at the **screen** and not at the text:

1. **Without reading, one sees what to touch.** One thing to do, and only one.
2. **The app answers.** It hears it, sees it or knows it. What it cannot check is not an exercise: it is said in passing, in the page where it is of use, or it is left out.
3. **No word before its sound.** “Ti-ka”, “upbeat”, “syncopation”: first it is heard and seen moving, then it is done, and then it is given its name.
4. **Somebody would miss it.** If the lesson is the same without the page, the page goes. A question whose answer was in the sentence above it teaches nothing.
5. **A question asks something.** *“Nearly all of us run in the same places. Where does one usually run? In what is easy / Only at the end / In the long rests, never”*: the owner did not see what one learns from it, and was right. A hundred and forty questions like that one, of a hundred and ninety with only words, whose answer was an opinion or could be guessed by whoever had never held the instrument, were taken out of the three teachers on 2026-12-27. The good advice that was in them is now where it is needed: under the exercise, with a button that says what happens to one (`help`: *“It squeaks”*, *“I get lost”*).
6. **It is not the third one the same.** After two questions, something with the hands or the ears.

A lesson that a stranger of ten years cannot get through without asking anybody is not finished.

## How to write a good one

1. **One idea in each page**, and after at most two pages of looking, one of doing.
2. **See it, do it slowly, do it alone.** The same thing three times, with less help each time: lit up, hidden, on the real instrument.
3. **Say what to do, not how things are.** "Put your thumb on the yellow key", and not "the thumb corresponds to G".
4. **What it feels like**, for what cannot be drawn: mist on a window, a hot soup, holding a bird.
5. **What goes wrong, and how one notices.** The two or three mistakes everybody makes, each with a page of its own where they come up: the hole that is not covered and squeaks, blowing too hard, the flat fingers.
6. **What is hard is not said in one sentence.** Why it matters, where it is seen in real music, what it is made of, and a long page to use it. If a concept fits in one line, it is not the concept, but its definition.
7. **It ends with music.** Two notes are already a tune. No lesson ends without something that can be shown at home.
8. **Five minutes.** Eight to fourteen pages. What does not fit is another lesson.
9. **Nothing is lost by going wrong**, nobody is told off, and nothing is compared.
10. Without a microphone, without an instrument in the hands, and without reading, one can get to the end.

## Not there yet

What was missed while two hundred and sixty lessons were being written:

- In `music`: slurs, staccato dots and accents, dynamics, repeats, ornaments, and an upbeat in a line with `meter`. The engraver knows most of them (`core/snippet.ts`); the text has no way to write them.
- Loudness on being heard, and two or three notes at once.
- Beams and claps for five and seven quavers.
- Other fingerings of a note in `find` and `tune`: the B flat of the lever, the harmonics.
- The hand that moves in the middle of a tune, and the thumb that passes under.
- Accidentals in `place`, the name of a flat in `find`, drawings as the answers of `ask`.
- A dictation: to hear a bar and write it.

## The academy itself

Reading and theory need no instrument, so their teacher is the head of the academy, Maestro Tutti, who is always there, whichever other teachers one has. It is the only class that lives in the app: `docs/design/theory.md`.
