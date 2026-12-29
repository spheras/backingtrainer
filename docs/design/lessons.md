# Lessons one does

**Agreed 2026-12-27; being built.** The first lessons were sentences with a picture now and then. The owner tried those of the melodica: "nobody can learn like this; *your fingers are 1 2 3 4 5* is something no child understands". They are right. A teacher in a room does not read out instructions: shows, takes the hand of the child, puts the finger where it goes, says *now you*, looks, and says *that is it*.

So a lesson is a chain of things **to do**. Each page has one idea, something to look at or listen to, and something to touch, blow or play. What is done is answered at once.

## What a page can be

A page is a step of the lesson. It always has `says`: read aloud, in words that a child understands, and as long as it needs to be (*A class, and not cards*, below). Besides it, **one** of these:

| | What the student sees and does |
|---|---|
| (nothing), `picture` | Only looks. For the first page and the last, and little else |
| `show` | The instrument with these parts pressed, and the hands on it: `{"press": ["g4"]}`. With `"off": true` the fingers rest and nothing is pressed |
| `finger` | A drawn hand. The teacher says a finger and the child touches it on the drawing; it waves. `{"hand": "right", "ask": [1, 3, 5, 2]}`: the thumb is always 1, whatever number the instrument writes on it (`numbers`) |
| `find` | Touch it on the drawing of the instrument, and it sounds. `{"notes": [67, 69, 71]}` one after another, with the next one lit up; with `"hidden": true` it is not lit until it goes wrong; with `"any": true` all of them in any order ("find every C"). `"names": ["D#"]` is how each one is said, if it is not the usual name of that key; with `"secret": true` it is not said, because it is what the page asks. `parts` instead of `notes` for what is not a note: the two black keys, the mouthpiece |
| `tune` | A little tune in three times: **listen** (the notes light up on the stave and the fingers move on the instrument), **touch it** on the drawing, **play it** on the real one, by microphone or saying so. `{"music": "G4 A4 B4:2", "bpm": 60}`. `words` are syllables or numbers of fingers, one for each note. `"ways": ["listen", "play"]` leaves some of the three out. `"unheard": true`: at first sight; it is only played, without the names of its notes nor its fingers, and can only be heard once it has been. `"copy": true`: by ear; it is heard and looked for on the instrument, and the score is only seen once it has come out |
| `blow` | A boat that sails while the sound holds: by microphone, or by holding a finger on the screen while one blows. `{"seconds": 4, "times": 3}`; with `note`, that one, and with `exact`, in its octave. `air`: only air, without the instrument, and then the microphone is not offered. **To see the note** instead of a boat: `"shape": "even"` (or `grow`, `fade`, `swell`) draws how loud it goes over what is asked for, and `"tuned": true`, with `note`, whether it is high or low; at the end it says how it went, and nothing is forbidden |
| `clap` | A rhythm with the finger, after hearing it: `{"music": "C5 C5:0.5 C5:0.5", "bpm": 72}`. `words`, one for each note, are written under it and light up as it is heard: `["ta", "ti", "ti"]`. `"hush": [4, 8]`: from there to there, in crotchets from the beginning, the metronome is silent, and one goes on alone. `"hold": true`: the length of each note counts too, only where it is what is taught |
| `ask` | A question with drawings, music or words for answers, as in the exams: `{"ask": "...", "say": ["right", "wrong"], "why": "..."}`. A wrong answer is explained and asked again |
| `help`, with any of these | What may go wrong there, as whoever it happens to would say it: `[{"if": "It squeaks", "do": "Blow less."}]`. A button for each, and the teacher answers |
| `order` | Cards out of order, to be put right: how the flute is put together, what is done first. A list of `{"says": "...", "picture": "..."}` as it should be |
| `check` | What to look at in oneself, with the instrument in the hands or in a mirror: `["My shoulders are down", "..."]`. Nothing is ticked: the app cannot see it. Only for the body and the instrument, once in a lesson at the most, and never in theory |
| `staff` | A line of music to look at and touch: each note sounds. `{"music": "...", "names": true}` |
| `place` | Put a note on the stave with the finger, or on the drawn keyboard: `{"notes": [67, 71]}`. With `names` instead (`["F#4", "Bb4"]`, and a `key` if there is one), all of them go on one stave, each with the sign that its name says in front of it; with `"secret": true` only their numbers are written there |
| `tell` | Music on the wall that stays there while the teacher explains it, one thing after another: `{"music": "...", "by": "...", "beats": [...]}`. Each beat says something and lights up the notes it speaks about, or plays them. For what does not fit in a sentence |
| `mend` | A line that sounds wrong until the student finds the notes that need a sharp or a flat: `{"music": "...", "gather": 1}` gathers them at the end into the signature |
| `score` | A whole page of music, tapped on a drum and touched on the drawn instrument, for as long as it takes: `{"title": "...", "music": "...", "ways": ["drum", "names", "keys"]}`. `names`: each note is said aloud, and touched among the seven names. With `"rung": "rhythm.4"` instead of music, the app writes the page, another each time, with what is new in that step of the training; `bars`, how long |
| `drill` | Questions written by the app itself: `{"subject": "reading", "grade": 1, "long": 5}` |
| `work` | A work of the catalogue, **as it is recorded**, with the lights of its bar going by, and the notes its tune begins with lighting up: `{"id": "morning-easy", "meter": [6, 8], "music": "..."}`. With `"tap": true` its beats are tapped on the drum. The music has to begin with the first note of the tune, for it is from there that it is followed |
| `versus` | Two things that are nearly the same, one under the other, each with its button and its lights: the same six notes in 3/4 and in 6/8 |
| `sort` | The same question about one thing after another: `{"ask": "Is this bar right?", "say": ["Yes", "There is a mistake"], "of": [{"music": "...", "meter": [6, 8], "is": 1, "why": "..."}]}`. The thing is a bar to be looked at, a line to be heard (`hear`) or a recorded work (`work`). The reason is said always, right or wrong, and a bar alone is measured under its notes. What went wrong comes back at the end. `groups` joins the beams in another way, which is also a mistake to be found |
| `write` | Bars that the student fills with figures: `{"meter": [6, 8], "bars": 4, "figures": [0.5, 1, 1.5, -0.5], "notes": ["G4", "A4", "B4"]}`. What does not fit is told why; with `notes`, it becomes a tune, that is heard and then played. `given`, figures that are there from the beginning: a bar to be finished. `like`, a line of music: it is a **dictation**, that is heard as often as one likes, written, and compared bar by bar; with `notes`, first its rhythm and then its melody |
| `spot` | Which bar? With `heard`, the page says one thing and another is played: the bar that is different is touched. With `bars` (the first is 1), the ones that are badly written. `{"music": "...", "heard": "...", "why": "..."}` |
| `lines` | A row of notes without its bar lines, that are put with a finger: `{"meter": [3, 4], "music": "..."}`. A line in the wrong place is measured in front of the student |
| `both` | The beat with one hand and the rhythm with the other: `{"music": "...", "bpm": 60}`. Two large buttons, or two keys |
| `practise` | Practice made on the spot by `core/maker.ts`, on a ribbon that does not end: rhythms on the drum, or notes that are said, touched or played while the ribbon waits. It asks for what the lesson has just taught, among what was known, and it is over when enough bars have come out: `{"figures": [[1.5, 0.5]], "goal": 8}`. A lesson that teaches a figure or a note has one before its `recap` |
| `recap` | Some questions at the end. Each may say with `back` which page explains it (its `id`), and whoever does not know it goes there and comes back |

### How music is typed

`"G4 A4:0.5( B4:0.5) | r F#4:3~[f,fermata]"`: notes and rests with their quarters (a crotchet, if it does not say), and the bars between them.

| | |
|---|---|
| `~` | tied to the next one |
| `0.5t` | one of a triplet |
| `(` and `)` | after a note: a slur begins, or ends |
| `[...]` | after all that, what is written round the note, with commas |

In the brackets: `staccato`, `accent`, `marcato`, `tenuto`, `fermata`, `breath`; `trill`, `mordent` (with the note above), `lower` (with the one below), `turn`; `acci=D5` and `appo=D5`, a small note before it, crossed out or not; `pp` to `ff`, `fp`, `sfz`; `<` and `>`, a hairpin begins, as far as the next dynamic or `=`; `w=a_tempo`, a word over it; `bpm`, the mark of the metronome, with the speed of the line; `court`, an accidental that is only a reminder; `up` and `down`, which way the stem goes, also if it is the wrong one; `key-1` and `3/4`, another signature or another time from that bar on.

Of the bar where the note is: `open` and `back`, a repeat; `1st` and `2nd`, its endings; `double`, `end`; `segno`, `coda`, `tocoda`, `fine`, `dc` (D.C. al Fine), `ds`. **What is written is what sounds**: slurs, short and strong notes, dynamics and ornaments are played, and a repeat goes back, with the light on the note that sounds. Repeats are for what is looked at and heard (`tell`, `staff`, `versus`, `sort`), and not for what is touched.

A first bar that is short, in a line with `meter`, is an upbeat.

`tell` with `"count": true` has the same lights, and the metronome. A page with `part` begins a new part of the lesson, and its name is over all the pages until the next one. Where one was in a lesson is kept while the app is open.

After the steps come, as before, the new `notes` one by one, the same ones without looking, and the `game`.

## What a lesson is for

`is`, in a lesson: a `class`, if it does not say it, where something is explained; `practice`, exercises for what is known already; `homework`, for another day; `review`, before a test. They come in the order of the unit, and each one is called by its name in the list and in the plan of the day. Homework is a lesson like the others, with little said and much done, and with things that are new each time (`drill`, `score` with `rung`): it can be done again.

`needs`, in a lesson of a teacher: the topics of theory that it takes for granted. What is not known yet is said before beginning, with a door to Maestro Tutti; and nothing is closed. **The teacher of an instrument does not explain theory**: what 6/8 is belongs to him, and how it is played on this instrument, to the teacher.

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

## A class, and not cards

The owner, learning 6/8 with Aurelia on 2026-12-28, stopped at a page that said *“With F sharp and C sharp, in D major. Two beats, and light”* over a tune, and wrote: “it looks like a riddle; what does she want me to do with that?” And then: “it is not that lesson, it is all of them: trying to do something in two sentences is not how music is taught”. The pages were things to do, and they were answered at once; but nobody had **explained** anything.

What is taught for the first time (a meter, a figure, a key, an ornament) is a class of fifteen or twenty minutes, and the first one written so is `two-big-beats`, on 6/8, which Aurelia gave and is now of Maestro Tutti. It is not a mould: each subject asks for its own order, and what does not help is left out. But these are the questions to be answered before calling one finished:

- **Has it been heard before it is explained?** In real music, and more than once, in works that do not look alike.
- **Is it explained slowly, pointing at each thing, with its why?** What the two numbers are, why an 8, why the beams join three. In `tell`, one thing in each beat, as many as it takes.
- **Is it explained again in another way**, for whoever did not get it: next to what it is confused with, with the body, with a picture?
- **Are there examples, and some that are not it?** One learns what a thing is by telling it from what it is not.
- **Is the student asked “is this right?”** Finding the mistake of somebody else, and being told why, teaches more than three explanations.
- **Does the student make something with it?** Bars, a rhythm, a tune of their own, that sounds and is played.
- **Is it played on the instrument**, first in something short and then in something that is music?
- **What happens to whoever has not understood it?** They are taken back to where it was explained, and not told “nearly”.

A bubble may have up to 300 characters, and in a class it needs them: a sentence that has been cut until nobody understands it is not simple. What is simple is a thing at a time, said with common words and with the reason.

## How to write a good one

1. **One idea in each page**, and after at most two pages of looking, one of doing.
2. **See it, do it slowly, do it alone.** The same thing three times, with less help each time: lit up, hidden, on the real instrument.
3. **Say what to do, not how things are.** "Put your thumb on the yellow key", and not "the thumb corresponds to G".
4. **What it feels like**, for what cannot be drawn: mist on a window, a hot soup, holding a bird.
5. **What goes wrong, and how one notices.** The two or three mistakes everybody makes, each with a page of its own where they come up: the hole that is not covered and squeaks, blowing too hard, the flat fingers.
6. **What is hard is not said in one sentence.** Why it matters, where it is seen in real music, what it is made of, and a long page to use it. If a concept fits in one line, it is not the concept, but its definition.
7. **It ends with music.** Two notes are already a tune. No lesson ends without something that can be shown at home.
8. **As long as it takes.** Five minutes for a note or something of the hands; fifteen or twenty for a subject that is explained for the first time, in parts with their names.
9. **Nothing is lost by going wrong**, nobody is told off, and nothing is compared.
10. Without a microphone, without an instrument in the hands, and without reading, one can get to the end.

## Not there yet

What was missed while two hundred and sixty lessons were being written:

- A `rit.` that is heard, and two or three notes at once.
- Beams and claps for five and seven quavers.
- Other fingerings of a note in `find` and `tune`: the B flat of the lever, the harmonics.
- The hand that moves in the middle of a tune, and the thumb that passes under.
- The name of a flat in `find`, drawings as the answers of `ask`.

## The academy itself

Reading and theory need no instrument, so their teacher is the head of the academy, Maestro Tutti, who is always there, whichever other teachers one has. It is the only class that lives in the app: `docs/design/theory.md`.
