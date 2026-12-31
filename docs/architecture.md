# How the app works

`app/` is a Progressive Web App: TypeScript, Vue, no server. Everything a person does stays in their browser (IndexedDB), and pieces are static files.

The floor is Chrome 95, Firefox 114 and Safari 15.4, because the engraver (Verovio) throws exceptions inside WebAssembly. Any tablet with Android 5 can update Chrome that far. An old tablet is slow too: covers are drawn when they are about to be seen (`ui/near.ts`), and the list of works puts its first rows at once and the rest right after. `core/older.ts` brings what those browsers lack, and `index.html` tells the ones below what to do: before, they got a blank page. The end to end tests run in an old Chromium with `BT_CHROME=path` and a Playwright of its time (1.17 for Chrome 95): the snapshots are in `commondatastorage.googleapis.com/chromium-browser-snapshots`.

| Folder | What lives there |
|---|---|
| `core/` | data and rules without a screen: catalogue, filters, levels, languages, database, time |
| `audio/` | playing, stretching, the live flute, the microphone and its verdict |
| `score/` | the worker that draws the score with Verovio |
| `fx/` | cursors, papers, colours and effects of the score |
| `screens/`, `ui/` | the screens and their pieces |

## Time

- **There is only one clock, that of the audio.** The cursor, the metronome, the loops and the effects are read from it through `TimeMap` (`core/time.ts`), which turns seconds into quarters and back. Nothing keeps a timer of its own. The ticks are ordered four seconds before they sound: with half a second, a slow tablet that was busy drawing lost some and sounded others late (scenario `ticking`).
- `audio/engine.ts` plays the band and the flute through two time stretchers that receive the same orders for the same instants (`sync_e2e.py join` measures it).
- The music follows the A chosen in the tuner (`Engine.tuning`): at normal speed the recording runs a hair faster and the clock counts it (`Pass.pace`); at any other, the stretcher moves the pitch. The ear measures from 440 Hz, and `verdict.ts` puts it against the chosen A.
- Verovio puts crushed notes that come after a rest, or after the same note, on the beat, and the great note late. `worker.ts` brings it back, or the cursor would jump and the note would not be where the music has it. `vals-adios` was recorded with five notes late by a hair for the same reason: to be put right when it is recorded again.
- `signalsmith-stretch` needs `numberOfInputs: 1` (with 0 nothing sounds), accepts only one pending order for the future, and wants the audio in a single block (in several it goes silent). That is why each stretcher has its own queue of orders.
- Five minutes of music take 160 MB once decoded, and changing the speed needs as much again: it is only prepared when needed, and everything is let go on leaving the stand.
- **Rounds.** A piece with `round` in its `piece.json` is played again without stopping: the last bars are not sounded, and the pass that follows says `join: { at, until }`. For its first bars the band reads the link, recorded after the piece in the same file (`at` is the second of the file that is the second 0 of the piece), and at `until` it crosses over to the usual place. Every change of place is a cross of 60 ms, begun 0.2 s before the beat, because a bow begins before its note. Whether there is another round is decided when the next pass is ordered, so “Another round” and “Finish” work until a moment before the coda. The scenario `rounds` looks for holes where it turns.
- The app does not call a piece finished until its last note has died away (`tail`).

## What a finger plays

A key of the drawing sounds some 5 ms after the finger, plus what the sound card takes (`ui/tones.ts`). It was half a second once, for three reasons that must not come back: the player of the pieces asks for `latencyHint: 'playback'`, a large cushion that is right for a work and wrong for a finger, so what is touched has an `AudioContext` of its own, `interactive`, awake while the page is open; the note was read from the database, made and put in the hall before it was heard, and now the notes of the teacher are played as they are; and it began with its breath. Scenario `school` measures it. A rhythm that is tapped has no sound under the finger: even 50 ms put one off the beat, and with a wireless loudspeaker they are 200.

## The guide flute

It is not recorded: `audio/voice.ts` plays it on the spot from the real notes that the teacher at hand brings (six for the flute: `voice.mp3`, made by `python -m bt.voice`; without any, a plain sound) and the strength of each note, which `bt/voice.py` measures in the performance of the factory (the fourth number of each note of `solo`). Both files are the same instrument: what changes in one changes in the other. If the teacher also brings `line.mp3` (`python -m bt.line`, and `python -m bt.breath` for both files of the recorder and the melodica, out of recordings of real ones), it phrases: `core/phrasing.ts` reads in the score how each note is played, and `audio/line.ts` plays the whole line with a single breath, away from the page. **Two oscillators take turns, a note each**: with one whose pitch went from note to note it sounded like a synthesizer, because a finger does not slide, it opens a hole. Chords, scores with repeats to be unfolded and whoever turns it off get the player of before. It is off by default and is not prepared until somebody asks for it; meanwhile the music waits, showing the percentage, and goes on from the same bar. Its hall is worked out in a thread of its own (`audio/hall.ts`), with very long blocks: the convolver of the browser took five seconds for a long duet, and four times more on a tablet.

## The score

- It is drawn in a worker, one SVG for each system, each in its own layer. Joining them brings the stutter back.
- `score/harmless.ts` lets into the page only drawings: a score may come from anywhere, and an SVG can carry code.
- Repeats are written out, because the score only moves forwards, and where each one begins it says “Rep. 1–19”.
- The frame of the cursor is as tall as its whole line: if it followed each note, it would tremble. No `mask` on it: the first time it moves, it would stop the screen for a quarter of a second.
- The paper scrolls with the notes; the canvas of the effects stays still between both (`.glass`).

## What the player writes on the score

- A mark hangs from a note, never from a place on the page: `{ q, midi }`, the quarter where the note starts and how it *sounds*. The ids of Verovio change on every load. So marks survive the zoom, a turn of the screen and another instrument.
- `core/marks.ts` has the rules (nearest note, undo, merging two copies, and `align`, which finds each note again when a score is corrected), `core/strokes.ts` the pencil and the handwriting, `ui/jotter.ts` the drawing and the finger, and `ui/Tray.vue` the tray. `Stand.vue` only says where the notes are.
- Each line of music carries its marks in one `<svg class="jot">` inside its `.sys`: they scroll with it, and nothing is done in each frame. What the engraver put over a note is only measured in the lines that have marks.
- What is deleted leaves `{ id, when, gone }`, so that an old copy does not bring it back. A mark that may no longer be true after a correction gets a dashed frame until somebody touches it. Nothing is deleted silently.
- The names of the fingerings are in `FINGERINGS` (`core/marks.ts`) and `es.ts`.

## The score on paper

- `ui/PrintSheet.vue` lays the piece out again for a sheet, out of sight and always 720 px wide, with the marks of the player drawn by another `jotter`. The stand hands over its own `parsed`: reading the score again would change the ids of the notes that are on the page.
- `score/flat.ts` takes the drawing out of the page as lines and curves (`Op`), `score/paper.ts` shares the lines of music out among pages, and `score/pdf.ts` writes the file. No library: Verovio only uses paths, and a PDF of paths is a short text.
- Words are painted as ink at 600 dots an inch, because a font inside a PDF would weigh more than the score. What is seen in the panel, what is printed and what is saved are the same `Op`.
- All of it in black and white, for any printer: `flat.ts` keeps greys, not colours.

## The database

`core/db.ts`, version 2. A new store is one more `if (old < n)` in `upgrade`: creating one that exists throws, the app goes on in memory, and everything would seem lost (scenario `upgrade`). For the same reason an app older than the database cannot read it.

## The microphone

`tap.worklet.js` records the microphone and what is sounding with the same samples, so the delay is measured by itself and any speed is fine. It is judged after stopping, in a worker (`audio/judge.ts`); when in doubt, nothing is marked. What must never get worse is a right note marked as a mistake.

- A player is a little early or late against the speaker, and that is guessed from the notes. With few notes, or notes that all last the same, several delays explain the playing almost as well: a mistake has to be one at all of them.
- The window lasts 170 ms, longer than a fast note: what sounds in it may be the note beside, one of its harmonics or the room. A note that is sharp, or with vibrato, is not a semitone higher.
- A Bluetooth speaker takes most of a second, much more than the browser says, and its delay wanders a little: the echo of the app in the microphone is looked for up to 1.2 s, and one that is faint is believed if it is at the same delay all along (`somewhere`). What is measured is what the speaker and the microphone take together, and an Android phone says 40 ms of a microphone that takes much more: all of it was put down to the speaker, and it was set too late. Now somebody sets the speaker by ear once (`SpeakerSheet.vue`), what is left is of the microphone, and only from then on the app offers another delay (`core/latency.ts`).
- An open microphone may give nothing at all, not even the noise of a room. `Ear` weighs each block (`level`): after 1.5 s of nothing since it was opened it asks again, first for whichever one the device gives and then without conditions (`WAYS`), without the follower noticing. If none works, `silent`, and the stand says so. Only while the player is followed, when the app makes no sound: some phones take a microphone asked for without conditions for a call, stop the music and turn it down, and the keys of the volume no longer move it. One that has given something is only believed lost if the browser says so (`muted`, `ended`), because some take away the noise of a quiet room. “Headset earpiece” is the phone itself, not a headset.
- With the page out of sight every `AudioContext` is suspended (`audio/rest.ts`), and only those that were running go on afterwards. The scenarios are `silence` and `dark`.
- A Bluetooth speaker falls asleep in silence and does not wake up for a sound of 70 ms: it eats it, and around the knocks of a count it crackles. While a piece plays, and for 3 s after it stops, something always goes to a wireless speaker, if somebody has said that it is the one in use and it takes 0.1 s or more: a tone too low to be heard (`audio/breath.ts`). Never by what the browser says that the sound takes: a phone alone says 0.1 s too, and on its own speaker the tone clicks. Nor while the score is only open; after 12 s without a touch the stand shuts the sound and the microphone (`doze`, `Engine.rest`). The lessons and the rhythms have it too (`ui/player.ts`), and wait for the speaker to wake up before their first tick: on such a speaker some ticks would be missing and others late.
- The metronome of the lessons slowed down and hurried on a device without any wireless speaker, though it was made exact to the sample. It was not reproduced here, and it stopped when the time-stretcher was unplugged while idle; the likely cause: with a worklet in it (the time-stretcher, the microphone), an `AudioContext` makes its sound in a thread that anything holds up; `playbackStats` counts the bits of silence that get in. So what is short and has to be on the beat has a context of its own, without any (`audio/calm.ts`).
- A browser does not say which speaker is sounding, and the one that was chosen the last time may be switched off: then everything waits for a sound that has gone by. Whoever has a late one is asked on opening the app, after a while away, and when something is plugged in or out (`core/through.ts`, `ui/Through.vue`). A long delay that was set on the device itself goes to a speaker of its own, once. It also had the faintest air, for every device, and it was heard as a hiss on a phone.
- The time-stretcher works all the time that it is connected, even with nothing to do, and holds a copy of the recording. It is plugged in with its first order, and music at normal speed never waits for it.
- The overall volume of the app is never less than 20 %, and a page where one is about to play says so if it is low: at nothing, with the device loud, it looked like a fault. A finger that goes down the page over a slider jumps it in every browser: `ui/Slider.vue` believes nothing until it knows what the finger does.
- The sound card may skip, or its clock stumble back a little: what was recorded before is kept, with silence in the hole. `Take.health` counts the stumbles, and goes in a saved take. What was not recorded is not judged (`Ear.since`), and a microphone that gives nothing is not a perfect performance.
- `delay` in the report is also given with headphones, but then it is seen in the playing and has the habit of the player in it.
- `ear_bench.mjs` judges every recording whole and as if the player had stopped after 5, 8, 13 and 20 seconds. Limits tuned with some pieces have to be checked with others (`python -m bt.earcases DIR piece ...`): that is where the last faults were. `JUDGE=file.ts` measures another version.
- **While it sounds** (`audio/catch.ts`, for the rain of notes played with the instrument). It only answers whether each note that is waited for has sounded, and does it at once: 1024 samples at 12 kHz every 15 ms, less what the band explains, whose way into the microphone is learnt in each quarter of an octave from the moments with the least of it. Each sound is of one note only, and a repeated note has to begin again. If the last sounds are the notes of the piece with another delay, something takes that long (`shift`), the loudspeaker or the microphone: from then on they are waited for later, and what was played counts.
  - `node tests/catch_bench.mjs DIR` measures it with the recordings of `bt.earcases`: with headphones, 96 % of the right notes and none in a silent room; with the band as loud as the player, 77 %, and one of every ten notes when nobody plays. A real flute with a Bluetooth speaker gave 92 %. Measure with real recordings too: in the first one the delay was what mattered, and no simulated one had it.
- **Saving a take.** With `settings.lab`, the last take can leave as a WAV (`core/recording.ts`): the microphone on the left, what the app was playing on the right, moved by what the speaker takes so that both are heard together (`aligned`), and a chunk with what was written, the verdict and the device. `python -m bt.recording FILE.wav -o DIR` reads it and leaves it ready for `ear_bench.mjs`. The simulated recordings do not know everything that a real room, loudspeaker and microphone do: these do.
- **Listening back.** The worker also keeps the microphone at 24 kHz. On stopping, the last pass goes to the stand (`saveTake`), which lets it go when another take begins or the piece is left: nothing is written anywhere. `Engine.replay` plays it alone and gives `where()` the same pass, so the cursor and the page follow with the code of always; the moment comes from `Report.delay`. With a loudspeaker the band is in the take too. While `review` is on, whatever plays plays the take.

## The score follows the player

“Follow me”, beside the guide (`led` in `Stand.vue`): the app makes no sound at all, not even a count-in, and the mark and the page go with whoever plays. It is a choice of each piece (`PieceState.follow`), for the solo voice, and it is not offered to children. Without a microphone it says so and goes back to normal playing.

- **The ear.** In this mode `tap.worklet.js` sends blocks of 1024 samples and `ear.worker.ts` gives them to `audio/follow.ts` as they come; it answers with a `Place`: which note, since when, at what pace, and whether nothing sounds. The recording is kept as always, for listening back.
- **`Hearing`** looks every 15 ms at the last 30 ms: how well each semitone explains them, whether a sound has just begun, how far from 440 the player is tuned, and whether it is somebody talking.
- **`Follower`** is a hidden Markov model over the written notes: sounding, silent after it, or playing something that is not written. Going on costs nothing, jumping costs a lot, and less to the start of a bar. The mark moves among the notes around as soon as one is likelier, and farther only when that place is almost sure, never more than four bars back or two ahead (some more while whoever plays goes on and it is not known where): a mistake may look like any other place of the piece. Only after a stop is any earlier bar possible, for whoever begins a section again; verses that are repeated made it jump while playing. Whoever goes farther says so with a finger. While it is looking for them, the bars where it looks have a faint shade (`Place.zone`). When in doubt it stays. In a silence nothing changes, however long it is.
- **The mark.** `core/trail.ts` turns the places into the moment of the score: within a note it advances at the pace of the player, slower and slower, and never reaches the next one. `where()` in the stand gives that instead of `engine.where()`, and everything that draws goes on as always. Listening back uses the same steps (`Kept.steps`).
- A bar that is touched, the arrows and the pedal say where the player is (`send`); they do not stop anything. It ends by itself only after the last note, and a silence never ends it.
- Its limits: between two verses that are the same nobody can know which one it is, and it stays with the nearest; a row of the same note, badly tongued, is counted by its time; after a jump it needs three or four notes.

`python -m bt.followcases DIR [piece ...|aside]`, in `tools/`, makes simulated practice (wrong notes, stops, going back, skipping, another flute with noise, talk) with the truth beside it, and `node tests/follow_bench.mjs DIR`, in `app/`, measures. The numbers of the model (`F`) are tuned with the pieces of `PIECES`; those of `ASIDE` are only for the final figures.

## Catalogue

Filters with counts are in `core/filter.ts` (a new facet is one entry in `FACETS`) and orders in `core/catalog.ts`. The filter at hand (`ui/Bar.vue`) is that of the order in use (`BAR`), and what was chosen stays when the order changes. The style of each composer is in `core/eras.ts`; a test says if somebody is missing. The movements of a work (`work-1`, “Work · 1”) are shown as a single card (`core/works.ts`, `Work.vue`) and played one after another (`route.suite`). The instrument comes with the teacher (`core/teachers.ts`): its range, transposition, fingerings and the notes of the guide. Without one it is the flute, which is what there was. A piece that does not fit is raised or lowered by octaves until it does (`lift`): `pieceInfo` gives the notes already in the octave that will sound, and the score and the marks on it stay as they were. One that fits nowhere is opened in the octave that leaves the least out (`nearest`). Of a duet only the voice that is played has to fit (`voices` in the card, `span`), and the other one goes with it: looking at both, a duet for beginners was raised an octave for a low voice that nobody had to play.

It is always said for which instrument one is reading (`ui/ForWhom.vue`). Each instrument has its own works: the library shows those of the teacher at hand and the common ones that can be played (`possible`), and also what was already played or was brought by hand. Those of other instruments (`foreign`) are chosen in a sheet with all that somebody teaches, also those without works (`ui/Others.vue`, `settings.beyond`) and carry the picture of theirs, with a mark: as it is, an octave away, or impossible (`ui/Theirs.vue`). Searching finds everything, also what cannot be played, and says so. Only the octave is moved, never the key: the accompaniment is still good.

Pictures: portraits in `core/portraits.ts`, one file each in `assets/people` (public domain, cut out by `tools/bt/bust.py`; or drawn as engravings on a transparent ground, eight in a sheet, and then listed in `DRAWN` for the credits, and in `IMAGINED` if no true portrait is known); the cover tints them with the colours of the piece. A picture made for one piece goes before the portrait: `python -m bt.scene picture.png <id> [left top side]` leaves it in `assets/scenes`. The icons of the app come from `docs/icon.png`: `python -m bt.icon`.

`index.json` has two marks for each piece: `rev`, for the recording and the score, and `words`, for its page. A word put right does not download the music again.

## Libraries of other people

`core/libraries.ts` keeps the list of those added by address; our own is not in it: it is always on, and it is published in the same format. A piece from outside is called `<library>:<piece>` everywhere (state, sessions, recordings), so it cannot pass for one of ours, and the identity of a library is its `id`, not its address. How they are made is in [make-a-library.md](make-a-library.md).

**Everything from outside is hostile until proved otherwise**, and it has one way in:

- `core/door.ts` is the only thing that asks other sites for anything: no credentials, no referrer, no redirects, and it counts the bytes as they come. A new `fetch` to a library anywhere else is a mistake.
- `core/guard.ts` only lets through what the schemas in `core/schemas` name, with its type and its limits, and without invisible characters. The schemas are written by `tools/bt/library.py`, which the maker of the library also uses, so both sides are told the same: change them there, run `python -m bt.library schemas ../app/src/core/schemas` and Prettier. The cases that both must judge alike are in `tests/format.json`.
- The score goes through `score/harmless.ts` like any other, and has twenty seconds to be drawn: a score of 600 KB can keep the engraver busy for a minute and more, so its worker is dismissed and another one started.
- Texts are shown as text (never `v-html`), links go through `link()`, and mp3 files are counted frame by frame before they are decoded, because a small file can fill the memory.
- `index.html` carries a Content-Security-Policy, only in the build (`vite.config.ts`). It forbids `eval`, and with it Playwright’s `wait_for_function`: use `a.wait` in the tests.

What each library brings is kept in its own drawer of the cache, `bt-library-<id>`, under a name that does not depend on the address. A library that is off, or down, keeps everything: `tidy()` only throws away what has a newer version or what the library says is withdrawn. Whether there is something new is asked in the background: of our teachers, on opening the app and on coming back to it (after ten minutes); of other people, once a day. The lists are read again only if `revision` has changed and never with a piece open; if they are wrong, the last good ones stay. One that is off is not asked anything. Removing a library deletes its drawer, never the progress.

## Exercises

They are written on the device from a rule, and nothing is stored: `core/drills.ts` turns a recipe (kind, key, mode, range and articulation) into MusicXML and the same card as any piece (`made: true`), so the stand does not know the difference. `content.ts` hands them over as if they had been downloaded, and they are not in `pieces`: neither the catalogue nor its counts nor the suggestions see them.

- **The recipe is the id** (`x.thirds.A.major.2.slur2`), and the progress of people hangs from it: what an id plays never changes. If a rule has to say something else, it gets a new name. A test keeps the sum of the notes of every kind.
- The chosen path comes with the teacher (`path` in teacher.json), in the order of the levels, which are worked out from the notes as `tools/bt/level.py` does; `stages` says how many there are of each. Without a teacher there is only the bench. What the exercises are called is in `core/exercises.ts`.
- `tests/drills.ts` reads back all of them, more than fourteen thousand, as a player would: bars, accidentals, range, slurs, breaths and the last note. `tests/drills-page.ts` has Verovio draw every kind, key and range and listens to its complaints. A new fault is a line there.
- The drone (`audio/drone.ts`) goes into the engine in the place of the band, so it follows the loops and the speed and the ear can take it away from the microphone. It has a little air on purpose: a sound that never changes does not say when it was played, and without that delay the ear took the drone for the player.

## Reading with a finger

Any score can be read on the stand without playing it (`docs/design/training.md`): `hand` in the route is `rhythm`, a drum in time with the music, or `reading`, a small keyboard, and then the score waits. `core/reader.ts` judges, pure; `ui/reading.ts` holds the state, and the stand gives it the page and the sound. What the keyboard shows of each touch (`ui/OctaveKeys.vue`: green, a cross, how many in a row) it is told with `right` and `wrong`, and it decides nothing; a note that was put right is green on the page until the end, when the ones that resisted are told.

- The key of the stand in `App.vue` has the `hand` in it: with only the id of the piece, going from reading a work to playing it kept the old one.
- The moment of a tap is the `timeStamp` of its event, as in the games (`engine.when`).
- `core/training.ts` puts the student around the ladders and chooses what to read; `core/studies.ts` writes the studies, whose recipe is their id.

## The instrument in three dimensions

`solid/` draws the `model.glb` of the teacher with three.js, which comes only when somebody asks for it. It is drawn when something moves and never else.

- **The model** is made by `tools/blender/solid.py` from the work of somebody else and a list of what each thing is (`flute.json`, `recorder.json`, `melodica.json`): one node for each part of the board, with the same name, so that everything that the drawing does the model does too. A file from the internet is opened with `-Y` and `--factory-startup`: it may bring programs.
- **The hands** are one, `solid/hand.glb`, made by `tools/blender/hand.py`; the left one is its reflection. `tools/blender/grip.py` looks for the angles of the joints that take each fingertip to its key without going through the tube, and `solid.py` keeps them inside of the model (`hands`). A new instrument needs only its `grip`.
- The arm ends in a cuff. It faded away at first, and from behind one saw into a hollow hand.

## The background

Ten of them, to choose in the settings (`core/themes.ts`; children have their own). Each is a class of the page that changes the variables of `style.css`; what is lit (coral, amber, teal) is the same in the six plain ones. The other four remember the ways in which music has been heard (*Gramophone*, *Record player*, *Cassette*, *Arcade*): they bring their own lights, the letters of their titles, which are only fetched when they are worn, and a drawing made of gradients (`--deco`). `tests/themes.test.ts` measures that everything can be read in all of them. A colour of a word is `--gold`, `--flame` or `--leaf`, never the lit one, which on the cream cannot be read; what lies on a picture is `--snow`, whatever the background. A new screen is looked at in *Midnight* and in *Cream*: whatever works in both works in all.

## The class

`docs/design/class.md` has the why. The course comes with the teacher; the rules, pure and tested, in `core/lesson.ts` and `core/brief.ts`; `core/teacher.ts` puts the state of the app around them. The week is in `core/week.ts`, also pure, and `core/agenda.ts` puts everything there is to do today in one list, which the page shows, the button goes through, and the stand asks for what comes next (`after`). `screens/Class.vue` is the first page for whoever has a teacher, and `screens/Welcome.vue` the first day.

**Teachers are data, and live in the libraries** (`docs/make-a-teacher.md`, `docs/design/teachers.md`). `core/teachers.ts` brings them (`meet`), keeps the JSON in the database and the drawings and the voice in the drawer of the library, and gives them to the rest with their sentences already in the language in use. `library.json` says who there is and with what `revision`; `renew` in `core/state.ts` brings what is new, on opening the app. What a teacher does not say is in `core/words.ts`, and what they do not rule, in `RULES`. A drawing that is not there is not seen. Nothing outside the library of Aurelia knows her name.

- The id of a teacher is that of the library. `profile.teacher` says whose class one is in; what the others know of the student waits in `TutorPrefs.others`, and `follow` changes one for the other. `enrolled`, `hall` and `desk` (`core/teacher.ts`) are for whoever has several: with more than one, one chooses a door (`ui/Hall.vue`) on opening the app. Only the head of the academy enrols and takes off the list (`ui/Desk.vue`), and nothing changes until the end.
- Sessions say with whom they were (`teacher`), except those with Aurelia, who was there before the others. The level is worked out only from those of the teacher at hand; minutes, streak and statistics belong to the person.
- On 2026-12-27 a hundred and twenty-two pieces went with her from the app to her library, and with them the progress: `core/moved.ts`, in the upgrade of the database and in every copy that is restored.
- The class of the head of the academy, reading and theory, which is there with a teacher or without one: `core/theory.ts`, `screens/Theory.vue` and the course in `core/academy/` (`docs/design/theory.md`). What the units of a teacher need of it (`needs`) is asked with the same list, `ui/Needs.vue`, and `core/reads.ts` says what is missing to read a work.
- The instrument itself, its notes and the lessons about it (`docs/design/notes.md`): `core/notes.ts` says what is known, `screens/Learn.vue` has the pages and the map (`route.learn`; empty, the map), `ui/NoteCard.vue` one note, also from the tray of the pencil, and `ui/Fingers.vue` draws the board. `audio/hark.ts` is the ear of these pages and of the tuner: a pitch at each moment, and nothing else.
- The tuner (`screens/Tuner.vue`) draws the sound as a ribbon over a string (`ui/tuner/stage.ts`) and leaves each held note on a staff with an arrow of how far it was (`ui/tuner/Leaning.vue`). The pitch of a real sound is lost at moments and jumps an octave: less than 0.1 s lost does not cut the ribbon, another note has to last 0.05 s, and one that is an octave or a twelfth away 0.2 s; in time and not in readings, because a slow device has fewer. Scenario `tuner`.
- `audio/mic.ts` asks for the microphone, for the ear and for the tuner alike: a phone may open it and give silence, so there are several ways of asking (`ASKED`), and the one that hears is remembered. The last two are as in a call: the phone takes away what its speaker plays, and pieces of the player with it. With music it is all done before the first note (`Ear.ready`): afterwards it is not asked for again, because the sound stops for a moment, and as in a call it is turned down. If nothing came in while it sounded, the next time another way goes first (`spoil`). `examine` tries them and says why nothing is heard (`ui/MicCheck.vue`, in the tuner): refused to the page, refused to the browser by the device (the installed app has no permission of its own), a question without an answer, another app, or a device that gives only silence. It tries all of them, and says how much is lost in each one by three roads: the context of the pieces, a quick one and the recorder of the browser. Any take can be saved as a file while it is listened back (`saveKept`), with what happened with the microphone in its `tuti` chunk. Scenario `mic_check`.
- Playing by ear (`docs/design/by-ear.md`): `core/echo.ts` invents the tunes and follows what is heard, `ui/ByEar.vue` is the game, in a lesson or in its own page (`route.game`), and `ui/hearing.ts` plays the notes and listens.
- The instrument can be touched: `core/fingers.ts` says what sounds with the keys that are pressed, `ui/Board.vue` draws the picture of the teacher with its keys over it, and `ui/Explorer.vue` goes from the note to the fingers and back.
- Exams (`docs/design/exams.md`): the subjects of the academy are in `core/exam/`, one file each, pure, and those of the teacher come as data and go in by `brought.ts`. `core/honours.ts` puts the student around them: what is kept (`profile.exams`), what the teacher proposes, and the medals (`core/medals.ts`, `profile.prizes`). `screens/Exam.vue` asks them (`route.exam`) and `core/certificate.ts` draws the certificate on a canvas.
- The mark of a work (`core/audition.ts`) comes out of the session: whole, heard and without the guide. It is worked out each time and kept nowhere.
- A file that comes cut may be kept, and then a piece is broken for ever, or its band stops halfway. `whole` (`core/guard.ts`) looks at the end of a score and at what a recording lasts, on downloading and on taking it from the cache: what is not whole is thrown away and brought again.
- What is drawn follows `SmoothClock` (`core/time.ts`), never `currentTime`: with a wireless speaker that one advances in steps of almost a tenth of a second, and what the browser says of the speaker comes and goes. Both go through the same mean, of half a second, and only what stays far for a while is a jump.
- Games (`docs/design/games.md`): `core/hero.ts` has the notes, the lanes and the points, `ui/rain/` draws the road, in its theatre (`hall.ts`, with three.js) or flat, and the score over it (`line.ts`, `Roll.vue`), and `screens/Hero.vue` (`route.hero`) plays with the same engine as the stand. The moment of a tap is the `timeStamp` of its event, taken to the clock of the audio: never the one of the frame. `profile.games` has the best of each. The engraver rounds the size of the page in its `viewBox`, and the browser centres the drawing in what is left: some pixels that nobody sees in a page and everybody sees when a ring has to go around a note. `exact` puts the right one.
- The score in the wind (`docs/design/games.md`): `core/wind.ts` tears the page, says which piece sounds and which are on the floor, without knowing of any screen; `screens/Wind.vue` (`route.wind`) joins it to the engine. `score/torn.ts` and `ui/wind/page.ts` engrave the page with a line break where each row of pieces ends, so what is cut (`paper.ts`) is always the engraving of Verovio. `room.ts` has where everything is and how it moves, and `gl.ts` draws it with the graphics card: each sheet is a net of points that the wind bends, and its shadow is the same net on the floor. Without a card, `flat.ts` draws the same on a canvas. A device that cannot keep up draws fewer pixels. In the worker there is one score at a time: the page is laid out again only when the screen is turned.
- Tunes that any instrument can play stay in the app, and each teacher names them in their course with advice of their own.
- The end-to-end tests have no teacher unless they ask for one: `a.flute()` lends the library that is on this computer.

- A stand opened from the class has `lesson` in its route: then `Results.vue` obeys `verdict()`, and going back leads to the class. Children have a class of their own (see Children).
- `core/speech.ts` knows nothing about the settings, so that the tests can use it without a page: whoever calls it says whether it is aloud. `mouth` is what `ui/Face.vue` draws, with voice or without.
- The pictures of the face are all in the page from the beginning, unseen. A mouth that has to be decoded when it is needed comes late.

## The tutor and the statistics

The sessions are the only truth. `core/tutor.ts` is pure: `replay()` goes over them and gives the level of the player, the life of each work (tried, working, learnt, resting) and when it changed; `offer()` turns that into three proposals with a reason each. `core/coach.ts` puts the state of the app around it and the words. Nothing of this is stored, so a session can be edited, deleted or brought from a copy and everything follows. All the numbers are in `C`; `tests/tutor.sim.test.ts` puts four imaginary students through three months and is the net for whoever changes one. The why of each: `docs/design/tutor.md`.

- What a score asks for (`core/skills.ts`) is measured by the build, not by the factory: `scripts/traits.ts` is a Vite plugin that writes `content/traits.json` in `dist/` and answers the same in development. Without content it is empty, and a piece without traits goes by its card. It is made from whatever is in `public/content`, private works too: `tools/publish.py` takes those out.
- A piece that sounded to the end may have sounded for nobody. “Just listen” (`route.listen`, `only` in `Stand.vue`) plays the guide and the band at their speed, without a count, a microphone or a session. In the other way of playing, what nobody confirms is written down with `unsure`: it is in `diary`, which is what the history shows, and not in `sessions`, which is what everything else counts. It is confirmed by hearing somebody with the microphone, by saying how it went, in the page of the piece, which asks (`ui/Unsure.vue`), or in the history; “I was only listening” deletes it. Children are not asked, nor whoever leads the score.
- The microphone is not trusted. `Session.takes` keeps what it found of each time through (`core/heard.ts`), but only the share of right notes moves the level, capped at 95 %. Which side of the playing lags behind (`SIDES` in `coach.ts`) is worked out and tested, and switched off until the ear is checked against a real flute. The rating of the player, if changed by hand, rules over the microphone.
- What the teacher remembers (`core/memory.ts`, `docs/design/memory.md`) is worked out from the sessions too: places that resisted on two days or more, and the sides of playing. `Hearing.at` tells the hearings that can be trusted from the older ones.
- The three stars of a child do not prove a level: they come by finishing. They only say that it was not too hard.
- `core/history.ts`: the name of a session (`uid`, or `profile/at/piece` in the old ones) never changes, also if it is moved to another day. Deleted names stay in `kv` (`gone/<profile>`) and travel in the copies, or an old copy would bring the sessions back. `rebuild()` makes the sums of a piece again and keeps the choices of the player, and whatever the state knew that no session tells.
- The version of the database did not change, on purpose: with a newer one, an old tab falls silently back to memory and looks empty. Everything new is an optional field or a key of `kv`.
- `known` in `kv` keeps a line of each work played, for when it leaves the catalogue.
- Charts (`ui/charts/`) are HTML and small SVG: one hue each, no tooltips but a fixed line below that explains what is chosen, a finger along them chooses, and up and down still scrolls.

## Languages

Spanish if the browser asks for it, English for everybody else; it can be chosen in the settings. The code and the data are in English: the text goes inside `t('…')` (`core/i18n.ts`), and its translation is a line in `core/es.ts`. Lists and data stay in English inside and are translated when they are painted. Titles and comments of the pieces in Spanish are in `tools/texts/es.txt`. `tests/i18n.test.ts` and the scenarios `english` and `panels` watch over it. What people had stored from when the data was in Spanish is read by `core/once.ts`.

## The beginning

- The splash screen is whole in `index.html`, with the name already drawn as an outline, so that it does not wait for the app nor for its fonts. `vite.config.ts` moves the stylesheet after it: in the head it would hold back the first drawing. `core/splash.ts` takes it away when there is a screen behind, and not before 2.2 s the first time, when its picture is whole: four pieces (`docs/icon-parts.webp`, `docs/icon-instruments.webp`) that `python -m bt.icon` puts in their places. A touch takes it away at once.
- On a phone or a tablet, before anything else, `screens/AsApp.vue` advises to install, once (`advise()` in `core/pwa.ts`). It goes before the first conversation because on an iPhone what is done in Safari does not go into the installed app. After a no it is only in the settings. The browser may not offer to install yet (Chrome waits for some use of the page): then the steps are explained.
- `screens/Welcome.vue` says first what the app is, in one page with a score that moves (`ui/Demo.vue`; `python -m bt.welcome` engraves it), then who there is to learn with, and only then does the teacher come out. The libraries are being brought meanwhile (`seek`); if they cannot be reached it says so, and one may go on without anybody.

## New versions

A tablet keeps an installed app open for weeks, so a new version has to find its way in by itself, and without ever taking the score away from somebody who plays. `core/pwa.ts`:

- It looks for one on opening, on coming back to the app (every half an hour at the most) and with the button of the settings, which also says which version this is.
- **One that arrives while the app is being used only asks.** One that was waiting on opening comes in by itself, if nobody has touched anything beyond the splash screen. Left to the browser it would wait until every window of the app were closed, which on a tablet can be never.
- **It is never asked for while the page is loading** (`settled`): Chrome leaves the change half done, and says nothing. If it is stuck in any case, the service worker is dismissed and the page brought again (`force`); what is kept of the person is in the database and is not touched.
- If it was another window that let it in, this one is told, and does not load again by itself.

The scenario `renews` has all of it, with two versions served one after the other.

## Children

A light theme (`.kids` in `style.css`), covers with a character for each song (`core/friends.ts`, `ui/KidCover.vue`) and coloured notes. One goes from one mode to the other in the settings, without barriers (`childish`, in `state.ts`).

With a teacher there is also a class for them (`screens/KidClass.vue`, `core/child.ts`, `core/nursery.ts`; what is agreed, in `docs/design/children.md`): one thing at a time, read aloud, without marks, and a sticker at the end. Without a teacher, `ui/Friends.vue` proposes.

## Add an effect

One file in `fx/` that fulfils `Effect` (`types.ts`) and a line in `index.ts`. `Director` sets up the canvas, shares out the quality and removes the effect if it fails or is slow. The stand only tells what is happening. Papers, colours of the notes and cursors are in `fx/looks.ts` (papers are drawn by `tools/bt/paper.py`; the scenario `looks` demands that every colour can be read on all of them).
