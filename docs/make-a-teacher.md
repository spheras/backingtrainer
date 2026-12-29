# Make a teacher

In Tutti Academy one learns with a teacher. Aurelia teaches the transverse flute, and she is not inside the app: she lives in [a library](https://github.com/tutti-academy/tutti-flute), with her drawings, her course, her advice and everything she says. Yours can live in one of yours, and teach any instrument, in any way you like.

A teacher is **a folder in a library of pieces**. If you do not have a library yet, make one first: [Make a library of pieces](make-a-library.md) says how. It may have no pieces at all, and then your teacher uses the tunes that come with the app, which are for any instrument: that is what [Bruno](https://github.com/tutti-academy/tutti-recorder) and [Lía](https://github.com/tutti-academy/tutti-melodica) do. A teacher needs at least a name, a face and a course; all the rest can come later, and meanwhile the app does it in its own way.

1. [The folder](#1-the-folder)
2. [Who they are](#2-who-they-are)
3. [The course](#3-the-course)
4. [What they say](#4-what-they-say)
5. [How they look](#5-how-they-look)
6. [The instrument](#6-the-instrument)
7. [Fingers and lessons](#7-fingers-and-lessons)
8. [How they behave](#8-how-they-behave)
9. [In another language](#9-in-another-language)
10. [Build it and try it](#10-build-it-and-try-it)
11. [What cannot be done](#11-what-cannot-be-done)
12. [What is missing](#12-what-is-missing)

## 1. The folder

Beside `library.txt` and `pieces`, make a folder called `teacher`:

```
teacher/
   teacher.json      everything that is said below
   es.json           the same sentences in Spanish, or in any other language (optional)
   face.webp         a drawing of the face
   board.webp        the instrument, as large as it can be, to show the fingers on it (optional)
   model.glb         the same in three dimensions, to be turned with a finger (optional)
   ….webp            more drawings (optional)
   voice.mp3         a few notes of the instrument (optional)
   line.mp3          the same notes, prepared to phrase with them (optional)
```

One library has one teacher at the most. Whoever adds your library to the app finds your teacher at the desk of Maestro Tutti, who enrols people, beside all the others. One can be enrolled with as many teachers as one likes: each keeps the course, the level and the homework of their own class.

This is a whole teacher:

```json
{
  "name": "Ana",
  "says": "Tunes that everybody knows, from the first day.",
  "instrument": { "id": "recorder", "name": "Recorder", "title": "Recorder", "low": 72, "high": 86, "transpose": -12 },
  "course": [
    {
      "id": "three-notes",
      "level": 1,
      "title": "B, A and G",
      "aim": "You will play a whole tune with only three notes.",
      "sound": ["x.long.G.major.5.tongued"],
      "technique": ["x.scale.G.major.5.tongued"],
      "studies": [],
      "works": ["au-clair-lune", "my-own-tune"]
    }
  ]
}
```

## 2. Who they are

| Field | |
|---|---|
| `name` | How they are called |
| `says` | One line, for their card, when somebody is choosing |
| `voice` | For whoever turns on the voice of the device: `{"who": "woman", "pitch": 1, "rate": 1}`. `who` is `woman` or `man`; the app looks for a voice like that |

## 3. The course

`course` is a list of **units**, from the easiest to the hardest. Each has one theme: a new note, a key, the staccato. The class of each day is made with what is in the unit at hand.

| Field | |
|---|---|
| `id` | Small letters and hyphens. **For ever**: what people have done hangs from it |
| `level` | 1 to 5, the same scale as the pieces, and the same course of theory: see below. It cannot go down along the course |
| `title` | What is learnt, in a few words, and in the words of the trade: “The dotted note”, not “The one that limps”. Whoever reads the syllabus has to know what each lesson is about without opening it. The stories and the games go inside |
| `aim` | What one will be able to do at the end, said to whoever is studying |
| `listen` | What to listen to while practising (optional) |
| `sound` | One or two exercises of sound |
| `technique` | Two or three: scales, arpeggios, articulation |
| `studies` | Pieces that are for studying. It may be empty |
| `works` | To choose from: three to five is a good number, and one of them finishes the unit. A unit with none is finished by its lessons: until three notes have been taught, no tune is offered and the class is made of lessons |
| `duet` | Something to play with somebody (optional) |
| `lessons` | Lessons about the instrument that come before the rest: see [Fingers and lessons](#7-fingers-and-lessons) (optional) |
| `needs` | What one has to know of theory before it: see [Theory](#theory-is-not-yours-to-teach) (optional, and you should say it) |
| `practice` | With what each part of your classes is worked on, in the place of `sound` and `technique`: see [How you share out a class](#how-you-share-out-a-class) (optional) |
| `weeks` | How many it usually takes (optional). It is said in the syllabus, and nobody is hurried by it |
| `week` | A week of its own, if it is not that of `plan` (optional) |
| `tempo` | The speed of its exercises the first time, in beats a minute: 60 in a first year, 72 in a third (optional) |
| `trial` | The exam of playing, in the last unit of a year: see [The exam of a year](#the-exam-of-a-year) (optional) |

### Theory is not yours to teach

Reading, rhythm and theory are the same for every instrument, and Maestro Tutti teaches them, in the app. Whoever enrols with you has a part of each class with him, and the rest with you. **Teach what belongs to your instrument, and say what you count on**: the unit about the dotted notes says `"needs": ["dot-and-tie"]`. When somebody gets to that unit without knowing it, the app shows them the list. What they passed in the app is ticked already; what they learnt somewhere else, they tick themselves, and are believed; and for the rest there is a door to its lessons. Nobody is locked out.

His courses are five, as your levels are, and both go side by side: **a unit cannot need a topic of a course above its own level**, and the checker says so. If a unit needs ornaments, which are of the fourth course, it is a unit of level 4, or it does not need them yet.

| Course | Topics |
|---|---|
| 1 | `pulse`, `high-and-low`, `long-and-short`, `the-stave`, `bars-and-meters`, `up-to-d`, `down-to-c`, `review-1-1`, `dot-and-tie`, `bars-of-four`, `whole-stave`, `clefs`, `single-quaver`, `first-signs`, `review-1-2`, `home`, `c-major`, `leaps`, `dotted-crotchet`, `speed-and-force`, `upbeat`, `the-road`, `first-tunes` |
| 2 | `again-2`, `semiquavers`, `major-scales`, `key-signature`, `sharps-and-flats`, `small-intervals`, `semiquaver-cells`, `review-2-1`, `compound-time`, `ledger-lines`, `ways-to-begin`, `syncopation`, `minor-keys`, `signatures`, `review-2-2`, `triplets`, `dotted-quavers`, `degrees`, `answers`, `more-signs`, `reading-in-a-key` |
| 3 | `again-3`, `semiquaver-rests`, `three-signs`, `interval-quality`, `quaver-beat`, `review-3-1`, `more-compound`, `minor-scales`, `triads`, `duplets`, `review-3-2`, `cut-time`, `phrases`, `octave-higher`, `minor-tunes`, `own-tune`, `whole-page-3` |
| 4 | `again-4`, `circle-of-fifths`, `small-values`, `all-intervals`, `review-4-1`, `inversions`, `cadences`, `ornaments`, `changing-meter`, `review-4-2`, `transposing`, `modulation`, `articulation`, `sixteen-bars`, `whole-page-4` |
| 5 | `again-5`, `irregular-meters`, `double-accidentals`, `modes`, `review-5-1`, `other-scales`, `seventh-chords`, `far-and-back`, `two-rhythms`, `imitation`, `review-5-2`, `forms`, `sonata`, `styles`, `own-piece`, `the-whole-score` |

The works need nothing written: the app measures the hardest rhythm and the hardest notes of each one, and offers first those that can be read. And no work is offered with a note higher or lower than the ones that your [lessons](#7-fingers-and-lessons) have taught.

**Pieces** are called by their id. First they are looked for in your library, and then among those that come with the app, which are tunes for any instrument. A piece of somebody else's library is called `library:piece`, and is not in the unit if that library is not there.

**Exercises** are made by the app, in every key, and are called by what they are: `x.scale.D.major.1.legato` is the scale of D major, one octave, slurred. The five parts, after the `x`:

| Part | |
|---|---|
| What | Sound: `long`, `swell`, `semitones`, `octaves`. Scales: `scale`. Arpeggios: `arpeggio`, `broken`. Patterns: `thirds`, `fourths`, `sixths`, `threes`, `fours`, `fives`. Tongue: `turns` |
| Key | `C`, `G`, `Bb`, `Fs`… (`b` is flat and `s`, sharp) |
| Mode | `major`, `minor`, `harmonic`, `melodic`, `chromatic`… For arpeggios also the chords, as `dom7` |
| How far | `5` for five notes; `1`, `2` or `3` octaves |
| Articulation | `tongued`, `legato`, `slur2`, `slur3`, `staccato`, `three1`, `one3`, `two2`, `off`, `double`; `all`, for `turns` |

Not everything goes with everything, and what does not exist is left out. [The course of Aurelia](https://github.com/tutti-academy/tutti-flute/blob/main/teacher/teacher.json) has more than a hundred and fifty that do.

### How you share out a class

Without saying anything, a class has an exercise of sound, one of technique, a study and a work. If you teach in some other way, say it in `plan`: which **strands** you work on all the year (the breath, the fingers, the tongue, reading…), what each one is for, and which of them each class of the week has.

```json
"plan": {
  "strands": [
    { "id": "sound", "title": "Sound", "why": "Long notes: each one as good as the best.", "share": 1.2 },
    { "id": "fingers", "title": "Fingers", "why": "The change that does not come out, slowly.", "room": 15 },
    { "id": "reading", "title": "Reading", "why": "Something you have never seen, once and without stopping.", "room": 20 }
  ],
  "week": [["sound", "fingers"], ["sound", "reading"]]
}
```

And in each unit, with what:

```json
"practice": {
  "sound": ["x.hold.new.long", "x.long.G.major.5.tongued"],
  "fingers": ["x.change.B4-C5.legato", "x.rhythms.hard.all"],
  "reading": ["x.tune.known.2"]
}
```

One of each comes in a class, another one each day. Besides scales and pieces, you may ask for exercises **made with the notes you say** (`x.change.B4-C5.legato`), or with those of the day: `new` are the ones just learnt, `known` all of them, and `hard` those of the bar that the student is stuck in. The seven tools, and all that they can do, are in [design/teaching.md](design/teaching.md#the-tools-of-the-workshop).

### The exam of a year

What shows how one plays is playing. In the last unit of each year put a `trial`: its parts, what may come in each one, and what it is worth.

```json
"trial": [
  { "title": "Scales", "says": "Even, and without looking at the page.", "of": ["x.scale.G.major.5.tongued", "x.scale.F.major.5.tongued", "x.arpeggio.G.major.5.legato"], "draw": 2, "marks": 25 },
  { "title": "A study", "says": "Its slurs, and a breath where it says.", "of": ["study-1", "study-2"], "marks": 25 },
  { "title": "A work", "says": "Whole, with the accompaniment.", "of": ["greensleeves", "minuet"], "marks": 35 },
  { "title": "At sight", "says": "Once, and without stopping.", "of": ["x.tune.known.4"], "marks": 15, "once": true }
]
```

The app draws the lots, listens, gives the marks and writes the certificate. The `marks` add up to a hundred, and with sixty it is passed. `draw` is how many come out of `of` (one, if you do not say). Of each thing the best of the first three times counts, and only the first where it is `once`. It is not done in one sitting: a part today and another on Friday. What is asked has to have been worked on before in that year, and nothing `hard` can be asked, because that is different for everybody.

`notes` has your advice for each piece, which is said before playing it. It is worth more than anything else here, because only somebody who has taught it knows it:

```json
"notes": { "au-clair-lune": "Breathe where a singer would: after every fourth bar." }
```

`path` is a way through the exercises for whoever practises them on their own: `steps`, each with `id`, `title` and `purpose`, and `stages`, how many there are of each of the five levels.

## 4. What they say

`words` has their sentences, by the occasion. Give several to an occasion and a different one is said each day. In `{0}`, `{1}` the app writes what goes there. What you do not write is said in the words of the app, which are short and plain.

```json
"words": {
  "first": ["Good morning! Is the recorder dry? Then let us begin."],
  "good": ["Now that is a tune.", "Lovely."]
}
```

| Occasion | When |
|---|---|
| `introduce` | Offering to teach somebody who already uses the app. {0}: the student, {1}: the teacher |
| `level` | The first day, asking how far the student has got. {0}: the student, {1}: the teacher |
| `ear` | Asking whether the microphone may be used |
| `begin` | The end of the first day, before the first class. {0}: minutes of each class |
| `first` | On opening the class, before anything has been played |
| `empty` | There is no music to make a class with |
| `over` | The class of today is finished |
| `rest` | After it: there is nothing left to do (and `until` is said next) |
| `tasks` | After it: until tomorrow, with homework |
| `one` | Only one thing is left of the class |
| `left` | Several things are left. {0}: how many |
| `now` | What comes now. {0}: the title |
| `handed` | The homework of the other day is done |
| `owed` | The homework of the other day is not done |
| `then` | After that one: the class comes next |
| `lesson` | There is a lesson about the instrument to begin with. {0}: its title |
| `unit` | A unit begins; its aim is said after it. {0}: the title |
| `last` | What was played last. {0}: the title |
| `back` | Greeting somebody who has not played for two weeks |
| `calm` | After that one: how to begin |
| `week` | The first class of a week. {0}: the work it is for |
| `weekOn` | Another class of the same week. {0}: the work |
| `weekWhole` | The last class of the week: the student plays the work for you. {0}: the work |
| `weekPart` | Which part of the work is read today. {0}: “the first half”, or “bars 1–16” |
| `lead` | The end of the greeting: you say what comes after each thing |
| `moved` | The class of another day, which could not be, is today |
| `dayOff` | There is no class today. {0}: the day of the next one, like this: Thursday |
| `until` | After that: see you on the day of the next class. {0}: the day, like this: Thursday |
| `weekOver` | There are no more classes this week |
| `meanwhile` | After one of those two: the homework can be done |
| `end` | The course is over, and the works are chosen from the whole library |
| `sound` | Before the first exercise of sound of the class |
| `technique` | Before the first exercise of technique |
| `recall` | Before a passage that resisted, some other day and in another work |
| `study` | Before the study |
| `work` | Before the work |
| `friend` | Before the piece that is already known |
| `bar` | One bar went wrong last time. {0}: the bar |
| `bars` | Some bars went wrong last time. {0} and {1}: the first and the last |
| `signs` | What to look at in the score: the key signature. {0}: its sharps or flats |
| `top` | What to look at: the highest note. {0}: the note, {1}: the bar |
| `low` | What to look at: the lowest note. {0}: the note, {1}: the bar |
| `breath` | What to look at: a long stretch without rests. {0}: seconds, {1}: the bar where it begins |
| `fast` | What to look at: the fastest passage. {0}: the bar |
| `good` | It came out clean, and the class goes on |
| `on` | After that one: to the next thing |
| `enough` | It has not come out, and it is time to go on |
| `given` | After that one: it will be homework |
| `only` | Repeat a single bar. {0}: the bar, {1}: the speed in hundredths |
| `some` | Repeat some bars. {0} and {1}: the first and the last, {2}: the speed |
| `faster` | Clean: once more, faster. {0}: the speed |
| `same` | Nearly: once more at the same speed |
| `slower` | Lost: once more, slower. {0}: the speed |
| `neat` | An exercise came out clean |
| `again` | An exercise did not come out |
| `learnt` | The work is learnt |
| `clean` | Clean, but not yet at full speed |
| `quick` | Clean and at full speed |
| `slips` | Nearly, with the slips shown on the page |
| `nearly` | Nearly, and nobody was listening |
| `lost` | The student got lost |
| `whole` | A passage has been repeated: now, all of it |
| `stopped` | The student stopped in the middle, and nothing went wrong |
| `heard` | The student is listening to what they played |
| `placeAgain` | Going back to a place that resisted. {0}: which one, like this: “Title”, bars 3–5 |
| `placeCheck` | Going back to a place that was settled, to see whether it stays. {0}: which one |
| `placeStuck` | Before a work with a place that resists. {0}: its bars, {1}: how many days |
| `placeOut` | A place that resisted has come out today. {0}: its bars |
| `placeOver` | A place that resisted has come out for two days in a row. {0}: which one |
| `placeStill` | A place that resisted still does. {0}: its bars |
| `topicOver` | Something that was hard is not any more. {0}: what, like this: the high notes |
| `topicBetter` | Something hard is getting better. {0}: what |
| `topicStuck` | What costs the student most these days. {0}: what |
| `kidHello` | The first class of a child. {0}: their name, {1}: yours |
| `kidLesson` | A child is going to be shown something. {0}: the title of the lesson |
| `kidNotes` | A child is going to learn some notes. {0}: which ones |
| `kidSong` | A song for a child. {0}: its title |
| `kidFriend` | A song that the child has played before. {0}: its title |
| `kidQuiz` | The child is going to be asked for the notes they know, as a game |
| `kidGame` | The child is going to play a game |
| `kidReady` | The child is before the score, and has not begun |
| `kidStopped` | The child has stopped in the middle of a song |
| `kidBravo` | A song, or a game, came out perfect |
| `kidGreat` | A song came out well |
| `kidWell` | A song was played to the end |
| `kidOver` | The class of a child is over, and they get a sticker |

## 5. How they look

Drawings are WebP pictures with a transparent background, of 250 kB and 1,600 pixels at the most. Only `face.webp` is compulsory: the head and the shoulders, upright, 626 × 876 (or any size of that shape), with the mouth closed.

**Over the face** go the ones that move, each in its own file:

| Drawing | What it is |
|---|---|
| `a`, `e`, `o` | The mouth, speaking: wide open, half open and round |
| `lids` | The eyes closed, to blink |
| `happy`, `eyes` | The mouth and the eyes of a smile |
| `listen`, `think`, `serious`, `surprise`, `proud`, `down`, `wait` | A whole expression, for each mood |

**Gestures** are whole figures from the waist up, 760 × 860, and may have a second moment, whose name ends in `2`, that comes and goes with the first:

| Drawing | When |
|---|---|
| `hold` | Standing with the instrument in the hands, at the door of the class and on the first day. The second moment, with the eyes closed |
| `play` | Playing, on the day off |
| `clap` | Applauding, at the end of the class |
| `mind` | A finger up, for an advice |
| `count` | Counting a bar before beginning |
| `cross` | Arms crossed, if nobody does anything for a while |

`instrument` is a picture of the instrument alone, for the page where one chooses.

In `places`, say where each drawing goes over the one below: left, top and width, in hundredths of its width and its height. `"a": [28, 42.8, 44]` puts the mouth in its place. A drawing that is as large as the face needs none. For the mouth to move in a gesture as well, say where the face falls in it: `"hold.head": [24.2, -0.6, 51.5]`. Not in `play`, if the instrument is at the mouth: the lips would be drawn over it.

The easiest way is to draw each one whole, all alike, and cut out what changes with soft edges. An open mouth lowers the chin: cut out the whole jaw, from the nose to the neck, and not only the lips. Two programs of ours do it with sheets that have several figures, for those who know some Python: [drawn.py](https://github.com/tutti-academy/tutti-academy.github.io/blob/master/tools/bt/drawn.py), for the least one needs, out of two sheets, and [teacher.py](https://github.com/tutti-academy/tutti-academy.github.io/blob/master/tools/bt/teacher.py), with moods. Do not use the face of somebody who has not said yes.

## 6. The instrument

| Field | |
|---|---|
| `id` | `recorder`: two teachers of the same instrument say the same |
| `name` | In English, as the pieces say it: `Recorder` |
| `title` | As it is read when choosing: `Recorder` |
| `low`, `high` | What a student reaches without trouble, as it **sounds**, in MIDI numbers (60 is middle C). A piece that goes beyond is played an octave above or below, if it fits there, and if not it is not offered. That is why a soprano recorder reads the tunes of the app as they are, although it sounds higher |
| `transpose` | Semitones from what sounds to what is written: `2` for a clarinet in B flat, `9` for an alto saxophone, `-12` for a soprano recorder, which is written an octave lower |
| `fingerings` | For notes with more than one: `[{"notes": [70, 82], "names": ["1 + 1", "with the lever"]}]`. They are offered by the pencil when one writes on the score |
| `tones` | The notes in `voice.mp3` |
| `line` | The notes in `line.mp3` |

With `voice.mp3` the guide plays with the sound of your instrument: a few notes held for two seconds, some four or five semitones apart, one after another with a silence in between (a minute at the most, 1 MB). It begins with a click at 0.1 seconds, because each browser adds a silence of its own. `tones` says where each one is, counting from 0.1 seconds before the click: `{"midi": 72, "at": 0.2, "loop": [0.8, 1.9], "atk": 0.04}`; between the two points of `loop` it goes round for as long as the note lasts, and `atk` is how long it takes to speak. Without it, the guide is a plain sound.

With `line.mp3` as well, the guide phrases: it slurs, tongues, shortens and ends each phrase as the score asks, and its vibrato can be turned off. It is for instruments of breath, which play one note at a time. The file is in stereo and begins with the same click. On the left are the harmonics of each note from the second on, without the fundamental, which the app adds (as if it were of amplitude 1, at half its size); on the right, only the noise of the air (four times larger). Each note has to be exactly in tune and even, last a whole number of cycles, repeat for ever without a seam, and have a little of itself before and after. `line` says where they are: `{"tones": [{"midi": 74, "at": 6.4, "cycle": 75, "cycles": 1466}], "vibrato": [0, 0.9, …]}`, from the lowest to the highest, with `cycle` in samples at 44 100 a second; with `first` as well if the fundamental is not to be of amplitude 1, as in a reed, where it is weak; `vibrato` is the pitch of a real one, a hundred values a second, that begins and ends at the same point. `tools/bt/line.py`, in the project of the app, is how the ones of the flute were made, and `tools/bt/breath.py` those of the recorder and the melodica, out of recordings. An empty `vibrato` is for an instrument that has none.

## 7. Fingers and lessons

To learn an instrument is not only to read music: one has to know how to hold it, how to take care of it, and where the fingers go in each note. All of this is optional, and with it the app shows each note on the staff and on a drawing of the instrument, plays it, listens through the microphone whether it comes out, and keeps a map of the notes that one already knows. It can be looked up from the score too.

**The drawing.** `instrument.board` is made of simple shapes: the app draws them and colours the ones that are pressed, each hand with its own colour.

```json
"board": {
  "size": [160, 620],
  "parts": [
    { "id": "tube", "at": [50, 0, 60, 620], "look": "body", "round": 0.3 },
    { "id": "t", "at": [8, 150, 30, 30], "look": "hole", "round": 1, "hand": "left", "finger": "thumb" },
    { "id": "1", "at": [65, 170, 30, 30], "look": "hole", "round": 1, "hand": "left", "finger": "index" }
  ]
}
```

| Field | |
|---|---|
| `size` | Width and height of the drawing, in any unit: up to 2,000 |
| `id` | A short name, for `positions` |
| `at` | Left, top, width and height |
| `look` | `body`, for what is not pressed; `hole`, `key`, or `white` and `black`, for a keyboard |
| `round` | Corners: from 0, square, to 1, a circle |
| `hand`, `finger` | Which one presses it: `left` or `right`; `thumb`, `index`, `middle`, `ring` or `little`. The app says it in words under the drawing. On a keyboard, where any finger may go anywhere, leave them out |
| `says` | What it is called, if it has a name: `G sharp key` |

They are drawn in order, one over another: the body goes first.

If there is a `board.webp` it takes the place of the body, and the holes and the keys are laid over it, so its shape must be the one of `size` and each `at` must fall where the key is in the picture. Students can press them, so make them no smaller than they are.

With a `model.glb` (binary glTF, 1 MB and 80 000 triangles at the most) the instrument can also be turned, and seen from behind and as whoever plays sees it. Everything has to be inside of the file. The instrument lies along x with the mouth at the left, 1000 long, with y up on the board and z towards whoever looks at it. Each part of the board that is pressed is a node on top with the same name, and the rest can be called as you like. In the `extras` of a node, `turn` says how many degrees it turns about its own x when it is pressed, so put its origin on the hinge; and `with`, which other parts take it along: `{"turn": -8, "with": ["r1", "r2"]}`. `cover`, that the part closes a hole, and is only seen when it is pressed. In the `extras` of the scene, `view` says how it is shown: `span`, from where to where along it, when it is more than what the fingers reach; `under`, the degrees that it turns to be seen from behind (100; with 0, it is not offered); `thick`, its height on the board, when it is more than a tube; and `mine`, where the eye of whoever plays is, and what it looks at: `[[90, -640, 560], [90, -60, 0]]`. `hands` are those that hold it, which the app has already, and says only where they are and how each joint bends for each part: `tools/blender/grip.py` works it out from where each fingertip goes (`grip`, in the same list as the parts). Without it there are no hands. `asset.copyright` says whose the model is and with which licence. Many models that others have made can be used if you say so (CC0, CC BY): write it in `credits`, a sentence of `teacher.json` that the app shows among its own credits. `tools/blender/solid.py`, in the repository of the app, makes one from a Blender file and a list of what each thing is: `tools/blender/flute.json` is that of the flute.

**The positions.** `instrument.positions` says which parts are pressed in each note. Notes are the ones that **sound**, in MIDI numbers. When a note has several positions the usual one goes first, and the others have a `name`:

```json
"positions": [
  { "notes": [83], "press": ["t", "1"], "says": "Only two fingers: the easiest one." },
  { "notes": [88], "press": ["1", "2", "3", "4", "5"], "half": ["t"], "name": "Usual" }
]
```

`half` has the ones that are covered only in part. `says` is one piece of advice about that note, and not a description of the fingers: they are already seen.

**Kinds.** If there are two instruments that look alike and have different positions, as German and Baroque recorders, say so in `instrument.kinds`, with the most usual one first: `[{"name": "German", "tell": "How to know that it is this one."}, …]`. A position with `kind` is only for that one, and the others are for all. Each student chooses theirs.

**The lessons** go in `lessons`, beside `course`, and each unit says which ones are its own:

```json
"lessons": [
  {
    "id": "b-a-g",
    "title": "B, A and G",
    "steps": [{ "says": "Cover the holes with the soft part of the finger, not with the tip.", "picture": "lesson-fingers" }],
    "notes": [83, 81, 79]
  }
]
```

First come the `steps`, one page for each, up to 24. Every page has `says`, one or two short sentences that are read aloud, and besides it **one** thing to see or to do:

| | |
|---|---|
| `picture` | A drawing: `lesson-fingers.webp`, in the same folder |
| `show` | The instrument with the hands on it: `{"press": ["t", "1"]}`; `{"off": true}`, resting |
| `finger` | Which finger is that one, on a drawn hand: `{"hand": "right", "ask": [1, 3, 5, 2]}`. The thumb is always 1 here |
| `find` | To be touched on the drawing, and it sounds: `{"notes": [83, 81]}` one after another, or `parts` for what is not a note. With `"any": true`, all of them in any order; with `"hidden": true`, the next one is not lit until it goes wrong |
| `tune` | A tune to be heard, touched on the drawing and played: `{"music": "B5 A5 G5:2", "bpm": 60}`. `words`: a syllable or a number for each note. `ways`: which of `listen`, `touch` and `play`. `exact`: on being played, each note counts only in its octave, for lessons about jumping to another one |
| `blow` | Air that holds, in seconds: `{"seconds": 4, "times": 3}`, and with `note`, that note, in any octave; with `exact`, only in its own. `air`: without the instrument, so the microphone is not offered |
| `clap` | A rhythm to be tapped: `{"music": "C5 C5:0.5 C5:0.5 C5:2", "bpm": 72, "words": ["ta", "ti", "ti", "ta-a"]}`. The `words`, if there are, light up while it is heard. One strike for each note, when it begins, and nothing else counts; with `"hold": true` the finger also stays down for as long as each note lasts: only in the lesson that teaches just that, and which says so |
| `ask` | A question, written as those of the exams below |
| `order` | Cards to be put in their order, written in the right one: `[{"says": "Put the head on", "picture": "lesson-head"}, …]` |
| `check` | What to look at in a mirror: `["My shoulders are down", …]`. Nobody answers it, so only for the body, and seldom |
| `staff` | Music to look at, that sounds when it is touched: `{"music": "B5 A5 G5", "names": true}` |
| `place` | Notes to be put on the stave with a finger: `{"notes": [83, 81]}`; on a drawn keyboard, with `"on": "keys"` |
| `tell` | Music that stays on the page while you explain it, one thing after another, for what does not fit in a sentence: see [design/lessons.md](design/lessons.md) |
| `work` | A work of the catalogue of the app, as it is recorded, with its score and the lights of its bar; or its beats, to be tapped |
| `versus` | Two things that are nearly the same, one under the other, to be compared |
| `sort` | The same question about several things, each with its reason: *is this bar right?*, *which time is this work in?* |
| `write` | Bars to be filled with figures, and then a tune out of them |
| `practise` | Practice that the app makes up on the spot, for as long as somebody needs it: `{"notes": ["G4", "A4", "B4"], "fresh": ["B4"], "on": "play"}` asks for bars with those notes (home first, as they are written), with the new ones coming often. `on` says how it is answered: `play` on the instrument, `keys`, `names`, or `drum`, for rhythm, where what is asked for is a `step` of the training of rhythm or some `figures`. `music` brings bars of your own. `whose` (`new`, `known`, `hard`) lets the app choose for whoever is there: their last notes, all that they know, or those of the place that resists. The page is over when `goal` bars have come out (8, if it is not said); one that does not come out comes back in a while |
| `recap` | Some questions at the end, each with the way back to the page that explains it |
| `mend` | A line without its sharps or flats, which sounds wrong until they are found: `{"music": "G5 A5 B5 C6 | D6 E6 F#6 G6:1"}` |
| `score` | A whole page of music, to tap on a drum and touch on the drawing: `{"title": "Study", "music": "…"}` |
| `drill` | Questions that the app writes: `{"subject": "reading", "grade": 1, "long": 5}` |

**What may go wrong** goes in `help`, in the page where it happens, and as the student would say it. It is a button under the exercise, for whoever needs it, and you answer: `"help": [{"if": "It squeaks", "do": "Blow less: nearly every squeak goes away with that."}]`. Up to four.

`ask` is for what one has to look at, listen to or work out. If the right answer is known without having come to the lesson, it is not a question: it is advice, and goes in `says` or in `help`.

Music is written as it is **read**, and `notes` are the ones that **sound**, as everywhere else.

**The hands.** The best is a picture of two real ones that hold your instrument, among those of the lessons, and to say where the tip of each finger is in it. Those that press are lit on it:

```json
"grip": {
  "picture": "lesson-hands",
  "size": [1200, 575],
  "view": [190, 30, 740, 340],
  "behind": ["left"],
  "tips": {
    "left": { "thumb": [705, 199], "index": [745, 66], "middle": [670, 90], "ring": [629, 119], "little": [624, 184] },
    "right": { "index": [465, 139], "middle": [402, 161], "ring": [341, 180], "little": [271, 185] }
  }
}
```

`size` is that of the picture; `view`, the part of it that is seen (left, top, width and height), if it is not all; `behind`, the hands whose thumb is on the other side of the instrument. All the tips have to be inside of what is seen.

Without `grip`, and on a keyboard, the app draws them over the instrument. If each finger has its own hole or key, the app knows it by the `hand` and the `finger` of each part. On a keyboard say where they rest, from the thumb to the little finger, in the lesson or in one page: `"hands": {"right": ["g4", "a4", "b4", "c5", "d5"]}`. If the fingers of your instrument are not numbered from 1 to 5, `instrument.numbers` says how: `{"left": ["0", "1", "2", "3", ""], "right": ["", "4", "5", "6", "7"]}`.

**Pictures of hands** for the lessons: do not draw them, and do not deform a drawing: photograph them with [pose.py](https://github.com/tutti-academy/tutti-academy.github.io/blob/master/tools/blender/pose.py), which uses the 3D hand of the app and [Blender](https://www.blender.org) 4.5. If your `model.glb` has hands, it puts them on the instrument for a note or for some parts, seen from the front, from behind or as whoever plays, or it shows only one of them, and it can light the fingers that press. Without an instrument, it makes a hand alone: open, round, or on five keys. They come out transparent, and take some tens of KB:

```
blender -b -Y --factory-startup -P tools/blender/pose.py -- lesson-first-note.webp --teacher ../tutti-flute/teacher --note B5 --mark
blender -b -Y --factory-startup -P tools/blender/pose.py -- lesson-round-hand.webp --hand right --shape round --view side
```

All that can be asked for is at the top of the file. Look at each picture before using it: the right finger has to be on the right key.

How to write a lesson that teaches something, page by page, is in [design/lessons.md](design/lessons.md): one idea in each page, and something to do in most of them.

Then come each of the `notes`, with its position. Then the app asks for them without showing the fingers, mixed with some of before. A lesson may have only steps, or only notes. Its `id` is **for ever**, as that of a unit.

A lesson may also end in a game to play by ear. In `{"is": "echo", "notes": [79, 81, 83]}` they play a few notes and the student gives them back; in `"answer"` the student invents the end of the tune. The first of `notes` is home, where a tune rests; without `notes`, the app takes the ones that are known. It goes in `game`, and a lesson may have nothing else.

Nobody is locked out: a lesson can be skipped, and whoever starts the course further on is taken to know the ones of before. So teach each note in the unit where it is played for the first time.

### Exams

The academy already examines on reading, rhythm, theory and the positions of your instrument. In `exams`, beside `lessons`, go the ones that only you can write: what to do when a note does not come out, which finger is the one that fails, how the instrument is taken care of.

```json
"exams": [
  {
    "id": "my-recorder",
    "title": "My recorder",
    "says": "Its parts, how it is held and how it is looked after",
    "level": 1,
    "questions": [
      { "ask": "What is the head joint for?", "say": ["To make the sound", "To choose the note", "To hold it"], "why": "The air is cut there; the holes only change its length." },
      { "ask": "What does this tune do?", "say": ["It goes down by steps", "It goes up by steps", "It leaps"], "music": "D5 C5 B4 A4 | G4:4", "key": 1, "hear": true }
    ]
  }
]
```

| Field | |
|---|---|
| `id` | **For ever**: the results hang from it |
| `level` | 1 to 5. When the student is half way through that level, you propose it to them. Without it, it is only in the list |
| `long` | How many are asked each time: ten, if it does not say. Write two or three times as many, so that no two exams are alike. Eight out of ten pass it |
| `ask`, `say` | The question and two to five answers, **the right one first**: the app mixes them |
| `why` | One sentence for whoever got it wrong. It is where one learns: put it always |
| `picture` | One of your drawings, as in the lessons |
| `music` | One line of single notes, with their quarters: `G4 A4:0.5 B4:0.5 \| r:1 F#4:3`. Without a number, one quarter; `r` is a rest; `\|`, a bar line. `key` is the sharps, or the flats if negative, and `meter`, `[3, 4]` |
| `hear`, `bpm` | With `"hear": true` it is not seen, but heard, at `bpm` quarters a minute |

Ask what helps to play better, and has one answer: not who invented the instrument, nor in which year. In an exam the question comes alone, without the lesson, so say in it what it is about, in plain words, and read it to somebody who has not seen your course. All of it is translated with the rest, in `es.json`.

## 8. How they behave

`rules` changes how a class goes. All of it is optional, and these are the values of the app:

| Rule | | |
|---|---|---|
| `share` | How the time is shared out | `{"sound": 1, "technique": 1.4, "recall": 0.7, "study": 2.2, "work": 3.6, "friend": 1.4}` |
| `room` | From how many minutes on each thing has a place | `{"sound": 0, "technique": 15, "recall": 15, "study": 25, "work": 0, "friend": 15}` |
| `clean` | At what speed a clean work is learnt | `0.9` |
| `cleanStudy` | The same for a study | `0.8` |
| `enough` | Share of its minutes after which a thing is done | `0.6` |
| `times` | How often the same thing is played in a class at the most | `3` |
| `slowest` | Nothing is asked for slower than this | `0.5` |
| `tasks` | After it: there is homework (and `until` is said next) |
| `handed` | Seconds on it that make it done | `60` |

`recall` is a passage of another work that resisted some other day, when there is one waiting: the app remembers them by itself. `friend` is a piece that one already knows, to finish. A teacher of children may want `tasks` at 0 and `share` with a big `friend`.

## 9. In another language

Write `teacher.json` in the language of your library. For another one, add a file with its code, `es.json`, that has each sentence and how it is said:

```json
{ "B, A and G": "Si, la y sol", "You will play a whole tune with only three notes.": "Tocarás una melodía entera con solo tres notas." }
```

All of them have to be there, and `library.py` says which are missing. The app speaks English and Spanish.

A short sentence is sometimes not said alike everywhere: “The first one” may be a note in a lesson (*la primera*) and a finger in another (*el primero*). Say it as usual, and, for the lesson where it is said in another way, once more with the id of that lesson in front: `"long-and-short|The first one": "El primero"`.

## 10. Build it and try it

```
python library.py build
python library.py try
```

`build` looks at the teacher as it does at the pieces: it says what is wrong, and how to put it right. `try` lends the library to the app on your own computer. Add it in *Settings*, *Libraries*, and enrol at the desk of Maestro Tutti, in *Class*.

When it is published, people get the changes by themselves, within a day.

## 11. What cannot be done

A teacher brings data, and never a program: the app listens through a microphone and keeps the progress of whoever uses it, children among them, and no foreign code goes near that. If yours needs something that the app does not know how to do, [tell us](https://github.com/tutti-academy/tutti-academy.github.io/issues): the app will learn it, and then it is there for all of them.

## 12. What is missing

Nobody knows everything about an instrument. Keep a file called `TODO.md` in your repository with what you know is missing or could be better, and whoever knows more than you will know where to begin. [That of Aurelia](https://github.com/tutti-academy/tutti-flute/blob/main/TODO.md) is an example.
