# How the app works

`app/` is a Progressive Web App: TypeScript, Vue, no server. Everything a person does stays in their browser (IndexedDB), and pieces are static files.

| Folder | What lives there |
|---|---|
| `core/` | data and rules without a screen: catalogue, filters, levels, languages, database, time |
| `audio/` | playing, stretching, the live flute, the microphone and its verdict |
| `score/` | the worker that draws the score with Verovio |
| `fx/` | cursors, papers, colours and effects |
| `screens/`, `ui/` | the screens and their pieces |

## Time

- **There is only one clock, that of the audio.** The cursor, the metronome, the loops and the effects are read from it through `TimeMap` (`core/time.ts`), which turns seconds into quarters and back. Nothing keeps a timer of its own.
- `audio/engine.ts` plays the band and the flute through two time stretchers that receive the same orders for the same instants (`sync_e2e.py join` measures it).
- `signalsmith-stretch` needs `numberOfInputs: 1` (with 0 nothing sounds), accepts only one pending order for the future, and wants the audio in a single block (in several it goes silent). That is why each stretcher has its own queue of orders.
- Five minutes of music take 160 MB once decoded, and changing the speed needs as much again: it is only prepared when needed, and everything is let go on leaving the stand.
- The app does not call a piece finished until its last note has died away (`tail`).

## The guide flute

It is not recorded: `audio/voice.ts` plays it on the spot from nine real notes (`assets/flute.mp3`, made by `python -m bt.voice`) and the strength of each note, which `bt/voice.py` measures in the performance of the factory (the fourth number of each note of `solo`). Both files are the same instrument: what changes in one changes in the other. It is off by default and is not prepared until somebody asks for it; meanwhile the music waits, showing the percentage, and goes on from the same bar.

## The score

- It is drawn in a worker, one SVG for each system, each in its own layer. Joining them brings the stutter back.
- `score/harmless.ts` lets into the page only drawings: a score may come from anywhere, and an SVG can carry code.
- Repeats are written out, because the score only moves forwards, and where each one begins it says “Rep. 1–19”.
- The frame of the cursor is as tall as its whole line: if it followed each note, it would tremble. No `mask` on it: the first time it moves, it would stop the screen for a quarter of a second.
- The paper scrolls with the notes; the canvas of the effects stays still between both (`.glass`).

## The microphone

`tap.worklet.js` records the microphone and what is sounding with the same samples, so the delay is measured by itself and any speed is fine. It is judged after stopping, in a worker (`audio/judge.ts`); when in doubt, nothing is marked. What must never get worse is a right note marked as a mistake.

## Catalogue

Filters with counts are in `core/filter.ts` (a new facet is one entry in `FACETS`) and orders in `core/catalog.ts`. The filter at hand (`ui/Bar.vue`) is that of the order in use (`BAR`), and what was chosen stays when the order changes. The style of each composer is in `core/eras.ts`; a test says if somebody is missing. The movements of a work (`work-1`, “Work · 1”) are shown as a single card (`core/works.ts`, `Work.vue`) and played one after another (`route.suite`). Instruments (transposition and comfortable range) are in `core/instruments.ts`: a score is offered to every instrument it fits.

Pictures: portraits in `core/portraits.ts`, one file each in `assets/people` (public domain, cut out by `tools/bt/bust.py`; or drawn as engravings on a transparent ground, `tools/bt/drawn.py`, and then listed in `DRAWN` for the credits); the cover tints them with the colours of the piece. A picture made for one piece goes before the portrait: `python -m bt.scene picture.png <id> [left top side]` leaves it in `assets/scenes`.

`index.json` has two marks for each piece: `rev`, for the recording and the score, and `words`, for its page. A word put right does not download the music again.

## Exercises

They are written on the device from a rule, and nothing is stored: `core/drills.ts` turns a recipe (kind, key, mode, range and articulation) into MusicXML and the same card as any piece (`made: true`), so the stand does not know the difference. `content.ts` hands them over as if they had been downloaded, and they are not in `pieces`: neither the catalogue nor its counts nor the suggestions see them.

- **The recipe is the id** (`x.thirds.A.major.2.slur2`), and the progress of people hangs from it: what an id plays never changes. If a rule has to say something else, it gets a new name. A test keeps the sum of the notes of every kind.
- The chosen path is `core/path.ts` (Spanish in `core/es-path.ts`), in the order of the levels, which are worked out from the notes as `tools/bt/level.py` does; `STAGES` says how many there are of each, and a test says if one is out of place. What the exercises are called is in `core/exercises.ts`.
- `tests/drills.ts` reads back all of them, more than fourteen thousand, as a player would: bars, accidentals, range, slurs, breaths and the last note. `tests/drills-page.ts` has Verovio draw every kind, key and range and listens to its complaints. A new fault is a line there.
- The drone (`audio/drone.ts`) goes into the engine in the place of the band, so it follows the loops and the speed and the ear can take it away from the microphone. It has a little air on purpose: a sound that never changes does not say when it was played, and without that delay the ear took the drone for the player.

## Languages

Spanish if the browser asks for it, English for everybody else; it can be chosen in the settings. The code and the data are in English: the text goes inside `t('…')` (`core/i18n.ts`), and its translation is a line in `core/es.ts`. Lists and data stay in English inside and are translated when they are painted. Titles and comments of the pieces in Spanish are in `tools/texts/es.txt`. `tests/i18n.test.ts` and the scenarios `english` and `panels` watch over it. What people had stored from when the data was in Spanish is read by `core/once.ts`.

## Children

A light theme (`.kids` in `style.css`), covers with a character for each song (`core/friends.ts`, `ui/KidCover.vue`) and coloured notes. One goes from one mode to the other in the settings, without barriers (`childish`, in `state.ts`).

## Add an effect

One file in `fx/` that fulfils `Effect` (`types.ts`) and a line in `index.ts`. `Director` sets up the canvas, shares out the quality and removes the effect if it fails or is slow. The stand only tells what is happening. Papers, colours of the notes and cursors are in `fx/looks.ts` (papers are drawn by `tools/bt/paper.py`; the scenario `looks` demands that every colour can be read on all of them).
