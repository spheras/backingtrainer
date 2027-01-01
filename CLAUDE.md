# Tutti Academy

An app to learn an instrument with a teacher, reading the score while the accompaniment plays. One chooses the teacher, who brings the instrument: Aurelia, for the transverse flute, who comes first in everything, and Bruno (recorder) and Lía (melodica), for school. Each one lives in a library: `tutti-flute`, `tutti-recorder` and `tutti-melodica` (clones in `.tools/`, whose built `site` the tests use; `python library.py build` makes it). It is a public project: everything that is written for it (code, comments, documents, commits, data) is in English, with the texts of the app translated into Spanish. **Nothing that is committed names or describes a person who works on it**: neither their tastes, nor their words, nor their computer, in code, comments, documents, data or messages of commits. Write the reason and the rule, that hold for anybody. What is of one person goes in `CLAUDE.local.md`, which is not in git.

`app/` is the app and `tools/` the factory of pieces.

Read before touching:
- `docs/lessons-learnt.md`: **first of all, and whole.** What went wrong once, so that it does not again: teaching, music, rights, screens, tests and publishing.
- `docs/architecture.md`: the clock, the audio, the score, the microphone, and the traps already paid for.
- `docs/catalogue.md`: how pieces are made, the modules in `tools/bt`, texts and rights.
- `docs/make-a-library.md`: the published format, for other people who make pieces. `tools/bt/library.py` is all they have: one file, only the standard library.
- `docs/make-a-teacher.md`: what a teacher is, for whoever makes one.
- `docs/design/`: what was agreed about each feature, and its state (`README.md` is the index). For lessons and courses: `lessons.md` (how a class is written), `writing-courses.md` (how a course is made and gone over), `curriculum.md` (what is learnt each year, theory beside each instrument), `teaching.md` (the mechanisms that every teacher uses), and `docs/syllabus/` (what real courses teach).

## Run and test

- `open-app.cmd` builds and serves over https on this computer and the wifi. If Node is not installed, a portable one may live in `.tools/node`: put it in the `PATH`.
- In `app/`: `npm run dev | build | check | lint | format | test`.
- End to end (Python with Playwright, `.tools/pw/Scripts/python`, and Chrome; `dist/` served on port 4173): `python tests/app_e2e.py [scenario]` (`PART=1/3` splits `everything`) and `python tests/sync_e2e.py [join]`. `smooth` measures frames: only worth anything on an idle computer.
- The ear is measured with simulated recordings: in `tools/`, `python -m bt.earcases DIR [piece ...]`; in `app/`, `node tests/ear_bench.mjs DIR`. What must never get worse is “right marked as mistake”. The score that follows the player has its own: `python -m bt.followcases DIR` and `node tests/follow_bench.mjs DIR`. The game that is played with the instrument, `node tests/catch_bench.mjs DIR`, with the recordings of `bt.earcases`.
- In `tools/`, always `.venv/Scripts/python` with `PYTHONIOENCODING=utf-8`; `ruff format` and `ruff check` before committing.
- `python -m bt.check [id ...]` reviews what the app opens, and `python -m bt.academy` the course of Maestro Tutti (`app/src/core/academy`); `python tests/notation_test.py` tests the checker and the tidier, and `python tests/library_test.py` the libraries of other people. `python -m bt.course read|fits` prints a course as somebody reads it, and says which pieces fit some notes. A new fault becomes a rule and a case there.

## Rules

- Never `bt.build` without ids: it records every stale piece again. Changing the code of `arrange.py` or `render.py` expires them all; comments, layout and texts do not (`bt/recipe.py`).
- **Nothing is recorded in bulk until a few very different pieces, that use every instrument between them, are clean from the first second to the last**: *Before recording many* in `docs/design/orchestrations.md`. A noise that somebody hears becomes a check that stops `bt.build`, a test, and a row in the table of that document, in the same commit.
- An instrument appears only with its teacher. The app is the base, and each teacher lives in a repository of their own, as data and never as code: `docs/design/teachers.md`. Nothing in the app may know the name, the course or the instrument of one of them.
- Theory is one course for everybody, in the app; the teacher of an instrument uses it and does not explain it. The app has the mechanisms of teaching, and the teachers what is taught with them.
- Two sentences do not teach: a class explains, explains again in another way, compares, asks to do, to judge and to make. Whoever writes a lesson, a question or a piece does not see its faults: somebody else always goes over it.
- Pieces are whole works, worth playing, for the flute. Rights: `.claude/skills/create-piece/sources.md`.
- Everything is used with a finger: every control is at least 40 px, no hidden gestures without a button that does the same, no flashes. Effects are optional.
- Any text goes through `t('…')` and has its line in `core/es.ts`.
- Everything must keep working without a database, without a cache and without a service worker (scenario `private`), and with a mouse, a pedal or a finger.
- Ids of pieces are kept for ever, also the ones in Spanish: the progress of people hangs from them.
- `tools/samples/` (sounds and sfizz) and `app/public/content/` (the pieces) are not in git.

## Agents

`piece-maker` (skill `create-piece`) makes a new work from start to finish. `score-reviewer` (skill `review-score`) looks at it without having made it.

## Publish

With everything committed and `npm run build` done, `bash tools/go-live.sh` publishes the app and waits until it can be seen; then, `main` of each teacher. By hand: `npm run build` and `python tools/publish.py` leave the app in the local `gh-pages` branch, without pushing (`git push --force-with-lease origin gh-pages`). It is always one commit, without the previous ones: the pieces are 600 MB, and each version of them would stay for ever. Pieces with `private` (still under copyright) are left out; at home they are there. Publish the app before the teachers: the guard of the old one refuses what it does not know.
