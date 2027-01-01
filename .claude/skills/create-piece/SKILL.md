---
name: create-piece
description: Adds a new work to the Tutti Academy catalogue, from the idea to the finished and reviewed piece (choice, rights, score, accompaniment, texts, checks). Use it when new pieces, a particular work, studies or duets are asked for, or to complete one that was shortened.
argument-hint: "[work, composer or kind of piece]"
---

# Create a piece

What each module does is in `docs/catalogue.md`. Here is the order, and what was learnt the hard way. Everything runs in `tools/` with `.venv/Scripts/python` and `PYTHONIOENCODING=utf-8`.

## 1. Does it deserve a place?

- A teacher would set it, or it is a pleasure to play. Transverse flute; intermediate level (3–4) first.
- **Whole**: the complete work or movement, with all its verses and repeats. Never “the famous bit”. When a piece that is already there is done again, ask it too: *Is it whole?* in `docs/design/orchestrations.md`.
- Two minutes is the usual length, but a piece is not ruled out for being short if that is how it was written.
- It is not there already: look for the title and the composer in `app/public/content/index.json`.
- When in doubt, no. The catalogue is not there to be filled.

## 2. May we?

Read [sources.md](sources.md) before downloading anything. Without a clear source and a compatible licence there is no piece. The source and its licence go in `rights`.

## 3. Choose the way

| What there is | Way | Command |
|---|---|---|
| Folk tune | `bt/folk.py` (Nottingham) or `scores/world.txt` + `bt/world.py` | `bt.build <id>` |
| Song with its original piano | `bt/lied.py` (OpenScore) | `bt.lied <folder> <id>` and `bt.build <id>` |
| Song for the first years or for school | `scores/school.abc` + `bt/school.py` | `bt.build <id>` |
| Study, work for flute alone, duet | `scores/abc/*.abc` + `bt/duos.py` | `bt.copied`, `bt.duos <id>` |
| Flute with its original piano, harp or strings, in an old print | `scores/abc/*.abc` and `*.band` + `bt/recital.py` | `bt.recital --draw NAME FOLDER` to compare it with the print, `bt.recital <id>` |
| Famous work for the piano, the orchestra or the voice, arranged for flute and piano | [adapting.md](adapting.md): `bt/adapt.py` makes a draft from MusicXML or PDMX, and `bt/adapted.py` plays it | `bt.adapt SOURCE ID`, `bt.adapted ID` |
| Sonata with a bass | `scores/abc/*.abc` and `*.chords` + `bt/sonatas.py` | `bt.continuo`, `bt.sonatas <id>` |
| LilyPond | `bt/ly.py` to ABC, then one of the two above | |
| Our own arrangement | `bt/pieces.py`: `add(...)`, and its accompaniment written by hand in `scores/orchestra/<id>.py` | `bt.orchestra try <id>`, `bt.build <id>` |

Copy a similar entry of the same file and change it. Do not invent notes nor “remember” a tune: they are copied from the source. The harmony of our own arrangements is ours; check it against the tune, note by note, on the strong beats.

**An accompaniment worked out from the chords (`style`) sounds like an exercise**: it is only a draft, or for the tunes of the smallest children. For everything else it is written by hand: read `docs/design/orchestrations.md` whole before the first one, and take the next piece from its register. In the same work it is decided whether the piece can be played round and round (*Round and round*, there): `ROUND`, `WHY` and `CODA` in its file, or a line with the reason in `tools/texts/no-rounds.txt`.

**No recording is made again and again.** Before any change in how things sound (`bt/band.py`, `players.py`, the sounds), and before recording more than five pieces, follow *Before recording many* in `docs/design/orchestrations.md`: a few very different pieces first, gone over whole, and the rest only when those are clean.

**The pulse of what we arrange is still until the last bars** (`rubato=0`; only `ritard` closes it): a piece is studied with a metronome. `bt.check` gives an error (`pulse`) if it moves before. If a piece has to speed up, that is in its score, and it goes in `EXCUSED` with the reason.

A copy made by hand is always compared with what a machine read (Audiveris, in `.tools/audiveris`), because each of them slips in different places.

## 4. What has to be written

- In the recipe, in English: title; subtitle with the original title, the opus or the catalogue number; a comment of one or two sentences with something true about the work and, if possible, what to look after when playing it. No filler adjectives.
- In Spanish: a line in `tools/texts/es.txt` (`id|title|subtitle|about`). If the work has several movements (`work-1`, “Work · 1”…), what the whole work is about goes in `tools/texts/works.txt` (`id|about`) and, in Spanish, in `es.txt` (`id|||about`).
- New composer: their style in `app/src/core/eras.ts` and, if there is a portrait in the public domain, in `app/src/core/portraits.ts`.
- Colours and ambience that suggest the piece, different from those of its neighbours.
- Pulse (`beat`): 1.5 in 6/8, 9/8 and 12/8; 2 in 2/2 and 3/2.

## 5. Build and review

1. Build with its ids. **Never `bt.build` without ids**, and never touch the code of `arrange.py` or `render.py` in passing: that expires the whole catalogue. A piece takes from half a minute to several; if it is long, run it in the background with no time limit.
2. The checker runs by itself at the end. No ERROR, and no WARNING without an explanation.
3. A review by somebody who did not make it: the `score-reviewer` agent. If it cannot be launched, follow the `review-score` skill and say so.
4. In `app/`: `npm run test`, `npm run build` and, with `dist/` served, `python tests/app_e2e.py catalogue`.

## 6. Hand it over

Say what was added, where it comes from, the level, the length, the size and what remains doubtful. Give a short sample to whoever asked for it: a person's ear decides. Do not publish, push or delete other pieces unless asked to.
