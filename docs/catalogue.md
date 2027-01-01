# The catalogue and its factory

Every piece is made by `tools/`: from a melody, an old edition or a free transcription to a score, an accompaniment and a card. The order of work and the quality asked for are in `.claude/skills/create-piece/SKILL.md`, which is as good for people as for agents; what may be used, in `sources.md` beside it.

## Set up

Python 3.10 or later, a virtual environment in `tools/.venv`, and the sounds in `tools/samples/` (Piano in 162 and Cams Flute, prepared by `python -m bt.sounds`, VSCO 2 CE, the harpsichord, its lute stop and the organ of the Versilian Community Sample Library (`bt.sounds old`), and the sfizz player), which are not in git. Those of the orchestra (`bt/band.py`) are brought by `python -m bt.fetch`. Pieces without a recording (studies, works for flute alone, duets) need no sounds.

## What makes up a piece

A folder in `app/public/content/<id>/`:

| File | |
|---|---|
| `piece.json` | the card: titles, level, key, the map between seconds and quarters, the notes that sound, rights |
| `score.musicxml` | what is read (`score2.musicxml`, the second voice of a duet) |
| `backing.mp3` | the accompaniment; missing in pieces for one (`alone`) and in duets (`duo`), where the app plays the other voice |
| `sample.mp3` | 22 seconds to know what it is about. For the library of another instrument, `python -m bt.taste` makes it again with the sound of its teacher |

`index.json` is the list, `es.json` the texts in Spanish and `library.json` the card of the whole, which `build.index()` and `publish.py` write: it is the format of any [library](make-a-library.md), and `python -m bt.library check ../app/public/content` reviews ours like the rest. A piece with a recording takes 1–3 MB and GitHub Pages admits 1 GB in all; studies and duets take almost nothing.

## Two places

The official libraries are the one in the app and one for each teacher:

- **The one in the app** (`app/public/content`, published with it) has **what any instrument can play**: tunes and songs of the world, carols, dances, the tunes for children, nearly all with an accompaniment.
- **That of each teacher** has what only their instrument plays, and the teacher ([teachers.md](design/teachers.md)). For the flute, [tutti-flute](https://github.com/tutti-academy/tutti-flute): Aurelia, the repertoire, sonatas, solos, studies and duets, and whole books of them. The app adds it by itself the first time that there is a connection (`core/homes.ts` and `settle` in `core/libraries.ts`) and shows its pieces among ours. It is made like the library of anybody else, so it is also the example that the guide points to.

Everything is made here, in the same folder: `THEIRS` in `bt/build.py` says which collections are not of the app, so they are not in its lists nor published with it. `python -m bt.shelf <clone of tutti-flute>` takes there all of those that are new or have changed, with today's `library.py` and guides; `node scripts/measure.mjs <clone>`, in `app/`, writes what each one asks for; then `python library.py build` there, and push: GitHub publishes it. (Whole books are built with `BT_CONTENT` pointing to another folder, which `bt.build`, `bt.duos` and `bt.check` obey, and taken with `--from <folder> <id …>`.)

A piece never moves again: progress hangs from its place. On 2026-12-27, when the teacher left the app, a hundred and twenty-two did, and `core/moved.ts` takes the progress after them.

## The ways in

| Module | For | To add one |
|---|---|---|
| `bt/pieces.py` | our own arrangements | an `add(...)` with melody, chords, sections and style (fields in `Piece`, `music.py`; styles in `arrange.py`) |
| `bt/orchestra.py` | the accompaniment of one of our arrangements, written by hand for an orchestra ([how, and which ones](design/orchestrations.md)) | `scores/orchestra/ID.py`; `python -m bt.orchestra try ID`, and then `bt.build ID` |
| `bt/folk.py` | tunes of the Nottingham Music Database (`scores/nottingham.abc`) | a line in `LIST`; key, sections and band are worked out. A `K:` in the middle of a tune changes its key, and `mend` corrects a slip of the database |
| `bt/school.py` | tunes for the first years, for school above all (`scores/school.abc`, each with where it was copied from) | the tune with its chords in `school.abc` and a line in `LIST`. They are played in the key in which they are written, because a beginner knows only a few notes |
| `bt/world.py` | songs of many countries, from Wikipedia | melody and chords in `scores/world.txt`, and a line in `LIST` |
| `bt/lied.py` | songs of OpenScore (CC0) with their original piano | `python -m bt.lied <folder of MusicXML> <id>` keeps what is needed in `scores/songs`; a line in `LIST` |
| `bt/duos.py` | studies, works for flute alone and duets, copied by hand from old editions | `scores/abc/*.abc` (notation in `copied.py`) and a line in `LIST` (those of Devienne and the canonic sonatas are in `bt/duets.py`; the Telemann fantasias and most of the Andersen studies, in `bt/solos.py`; the books of studies of Gariboldi and Köhler, in `bt/etudes.py`, where a new book is a table of rows, its line in `PRINTS` and a call to `book`) |
| `bt/firsts.py` | the first duets, rounds and studies, and the pieces in which the teacher plays the rest: the lists that `bt/duos.py` and `bt/recital.py` take from here | as in those two. The sample of what only one teacher has is played with their sound: `BT_TEACHER=<library>/teacher` |
| `bt/sonatas.py` | baroque sonatas: flute and bass from the source, our own keyboard | chords in `scores/abc/*.chords`, suggested by `python -m bt.continuo` and corrected by hand, or read from the composer’s figures (Philidor) (`-`: the keyboard is silent, where the bass rests; `sus4`: a fourth that the figures ask for, over the bass; `F5`: a bare fifth, where the flute has a fourth that would grate). A figure 4/2 is a seventh chord over its seventh (`Bm7b5`), not a `sus4`. `bt.check` compares the chord that sounds with this file. What is played and said of the sonatas from Shann’s editions is in `bt/shann.py` |
| `bt/recital.py` | works for flute with the piano, the harp or the strings that the composer wrote, both copied by hand | `scores/abc/NAME.abc` with the flute, `NAME.band` with every stave of the others (notation at the top of the module) and an entry in `LIST`; `python -m bt.recital --draw NAME FOLDER` draws the whole score, to be compared with the print |
| `bt/adapted.py` | famous works for the piano, the orchestra or the voice, arranged for flute with all the rest of the original on the piano (how to do it well: `.claude/skills/create-piece/adapting.md`) | `python -m bt.adapt SOURCE NAME` drafts `NAME.abc` and `NAME.band` from MusicXML or a file of PDMX, to be corrected by hand; the card, with its Spanish, in a file of its own, `scores/adapted/NAME.json`; `python -m bt.adapted NAME` |
| `bt/ly.py` | simple LilyPond (Mutopia and others) into `scores/abc` | `part=N` takes one movement, `part=N-M` several in one; German names and *do re mi* are read too, and a plan of bars kept apart from the notes, or several staves in one `\relative` |
| `bt/denemo.py` | the Denemo sources of Richard Shann ([what is in them](design/search/shann.md)) into `scores/abc`, with the first chords from the figures | `python -m bt.denemo FILE` lists the movements; `FILE scores/abc/NAME 'Title' MOVEMENT` writes one. They hold slips: compare with an old print |
| `bt/french.py` | French suites for two flutes, from the LilyPond of nenuvar (Boismortier) and of Kuhnen (La Barre); and the notes of Philidor’s sonata, from Kuhnen’s too | a line in the book (dances, refrain of the rondeau, pulse, speed, comment); `python -m bt.french <folder> [id ...]` writes `scores/abc`, and `bt.duos` makes them |
| `bt/legacy.py` | the first pieces, from the sources of 2017 (not published) | `python -m bt.legacy <folder> [id ...]` |

The first four are recorded with `python -m bt.build <id>`, the others with their own module. All of them fail if what sounds is not what is written or if a held note cannot be heard, and run the checker at the end.

How an accompaniment is played (`recital.py`): the marks that are written rule, and over them each stave does what a musician does by itself (`shape`): it opens as it climbs, ends its phrases softer, is heard when it comes in, comes forward while the flute holds a note and makes room when it moves. Bows and winds shape every long note and follow a crescendo while it sounds (`breathe`); a harpsichord and an organ cannot, and speak by letting go: what is not slurred has air after it.

In hand copies, the spaces of the text split the beams, and small notes `{..}` are crushed before the beat; with a length, `{f2}`, they lean on it and take half of the note (look at the print: with a slash or without); and just before a bar line they finish the trill of the last note. `played` is what sounds (ornaments, staccatos, breaths) and `solo` what is written. French books put a cross for the trill (it starts from the note above: `above=True` in the line of the piece) and a wavy line for the short shake. The note above is that of the key and of the bar; where the music has gone somewhere else, `!_!`, `!=!` or `!^!` before the T (or before `!prall!`) says it, and it is drawn and played. A rondeau and a dance with its double are written out as they are played, with their marks (Refrain, Couplet, Rondeau II), and without repeats the second time. `python -m bt.copied file.abc [reading.mxl]` checks the bars and compares them with what a machine read (Audiveris).

The rest of the notation is at the top of `copied.py`. What the books of studies added to it:

| In the copy | What it is |
|---|---|
| `!,!` after a note | the comma of the print: a breath, which comes out of the note before it |
| `!marcato!` `!wedge!` | the upright accent and the staccato wedge |
| `!^!` `!=!` `!_!` before `!prall!`, `T` or `!turn!` | the accidental over the sign (under it in a turn, where it is for the lower note) |
| `!turn!` | a turn between this note and the next one, played at the end of the note |
| `{(fg}` `{&fg}` | small notes with a slur of their own, or with none because the slur that ends covers them |
| `z&` `)&(` | the beam goes on over a rest, or where a slur ends and the next one begins |
| `[M:13/8 free]` | a bar of cadenza: it lasts that long and no metre is drawn; `[M:6/8 free]` goes back without drawing it either |

The words of the print also move the clock (`Clock` in `duos.py`): *rit.*, *rall.* and *allargando* slow down, *stringendo*, *accelerando* and *incalzando* press on, until *a tempo*, *Tempo I*, *l’istesso tempo* or a new speed in the row (`tempo={bar: crotchets a minute}`, where an upbeat is bar 1).

## Checker and tidier

- `python -m bt.check [id ...]` reviews what the app opens.
- `python -m bt.tidy [id ...]` splits rests and notes so that every beat can be seen, and adds the accidentals that are missing, without changing what sounds nor recording again.
- `python -m bt.look <id> <folder>` draws the score as PNG.
- `tests/notation_test.py` causes each fault on purpose.

## When a piece has to be made again

Each card keeps a `recipe`: a fingerprint of its musical fields and of the code it depends on (`bt/recipe.py`). Texts, colours, comments and layout do not count; a change in `arrange.py` or `render.py` expires every piece of `bt.build`. **Never run `bt.build` without ids** unless you want to record them all.

## Traps

- In MIDI, letting go of a note silences all those of the same pitch, also the one that has just begun: `restrike` (`render.py`) lets each go before it is repeated.
- sfizz skips notes without a word when the disk is late: `play` repeats the take until two come out identical.
- sfizz writes 16 bits, and a soft note brought up afterwards hisses. `bt/band.py` raises each instrument before and lowers it after (`play`); `bt/render.py`, that makes the simple accompaniments, still does not, and some of them have a little of that hiss: it goes as each one gets a band of its own. Whoever touches `render.py` for another reason mends it then, because that expires them all.
- `farewell` lets the last note ring until it is silent.

## Texts

English in the recipes; Spanish in `texts/es.txt`, one line `id|title|subtitle|about` for each piece (the arrangements have it in their own card). What a work of several movements is about: `texts/works.txt` in English (`id|about`) and `es.txt` in Spanish (`id|||about`). `bt.build` says if one is missing.
