# What we learnt the hard way

Each line here cost a mistake, some of them twice. Read it before any large piece of work: before writing lessons, adding music, touching the sound, or publishing. How things work is in [architecture.md](architecture.md); here is what to do and what not to do again. When something goes wrong that could happen again, it gets a line here, or better, a rule in a checker.

## What the academy is

- **One app, and each teacher in a repository of their own, as data and never as code.** Nothing in the app may know the name, the course or the instrument of one of them. What all of them need is a mechanism of the app, with a name of its own in their data.
- **Theory is one course for everybody** (Maestro Tutti) and the teacher of an instrument does not explain it: “what a 6/8 is” is theory; two waves of air in a bar of 6/8 is the flute. Year 1 of one goes with year 1 of the other, and each unit says what theory it `needs`.
- **Everything new is optional**, with its switch, and nothing is owed: no debts, no lost streaks.
- **A game gets harder by what is learnt, and not by going faster.** What comes is repeated, changed a little and joined, and comes back later; bars invented by chance teach nothing, and there is no time to read them if it hurries.
- Everything is in English (code, documents, data, commits), and translated into Spanish. The sentences about sources and licences stay in English.
- Ids of pieces, units and lessons are kept for ever.

## Lessons and questions

- **Two sentences and a card do not teach.** A concept is heard, explained, explained again in another way, compared with what it is not, done, judged (“is this right?”), created, and met again days later. The model is `two-big-beats`. It is not a mould either.
- **Say what one sees, what to do and what for.** Poetic short texts are read as riddles. Titles say what is learnt.
- **A question has to be understood alone**, by somebody who has not seen the lesson, and be of use to whoever plays or reads. Nothing about dates, other instruments or clefs that nobody here reads; no “what tune begins like this?”; no metaphors (a scale does not “need” a note); no wrong answer that is also true. Rules in [design/exams.md](design/exams.md) and `app/tests/asked.test.ts`.
- **Whoever wrote something does not see its faults.** Every part of a course is gone over by somebody else, page by page, in Spanish, before it goes in. All the reviews of December 2026 found false statements: a bar that was not that bar, a finger of the wrong hand, a chord with a note that it does not have.
- What reviewers found again and again in the lessons of instruments:
  - tunes with nowhere to breathe: a rest or a comma at least every 7 or 8 seconds, at the end of a phrase;
  - a third hand: nobody can hold an instrument and touch the screen at once;
  - long high notes one after another without rest; “press hard”; anything held to the limit; pain called normal;
  - the answer written on the page that asks for it, or always in the same place (plagal always high, perfect always low);
  - drills that begin faster than the lesson teaches;
  - a page “at first sight” that shows the fingers;
  - exercises made on the day (`x.hold.known…`, `x.tune.known…`) that are eight long notes at the end of the range, or that mix a note with its sharp: read what they give in that unit, or choose the notes. The checker refuses an exercise that does not exist.
- What the microphone cannot know (a beautiful sound, tight lips, tonguing) is asked, or listened to by the student; it never gets a mark.
- What two schools do in two ways is said so. Nothing here has been tried yet by a teacher with pupils: each `TODO.md` of a teacher says what they should look at.

- **Where something is explained or counted, the sound ends where it is written.** The long tail that closes a work makes the last crotchet look like a minim, and a silence at the end has its beat and its light too. The works and the tunes that are only listened to keep their tail (`exact` and `rest`, in `Heard`).

## Music and rights

- Whole works, never shortened (and when one is done again, first look whether it had been: *Is it whole?* in `docs/design/orchestrations.md`); single notes, no chords; what matters most is the people in the middle and those who begin.
- **The speed of a work is looked up, not guessed.** The importer of the songs did not keep the word of the composer, and nine were far from it: a “Bewegt” at less than half its speed. Read the word, and compare the length with that of recordings.
- An adaptation says so on its page, and what the original is for (`first` in `core/further.ts`): elsewhere it sounds with other instruments.
- Never copy what a modern editor added. Composer, arranger and lyricist dead by the end of 1945 (one more year each January); editions with a non-commercial licence are fine, and `rights` says “not to be sold”. Clear published scores and not manuscripts to be deciphered. Sites that refuse machines are left alone (MuseScore, MuseHub, Sibley, Zenodo).
- Four pieces under copyright are `private`: they never leave home, and never go to the repository of a teacher.
- **An accompaniment is written, not worked out.** A figure that repeats while instruments pile up sounds childish, whatever the sounds. And delicacy: one bow that comes in suddenly spoils a page. How to do it, and which ones come next, in [design/orchestrations.md](design/orchestrations.md).
- **Recorded instruments have their own faults, and they come back.** Bows cut at each note, plucked strings that come late, short notes that vanish, entrances like a knock: each one has its cause and its cure in *What sounded false, and what it was* ([design/orchestrations.md](design/orchestrations.md)). Read that table before writing for them; what is heard badly and is not there goes in it, and in the warnings of `bt.orchestra try` if a program can notice it.
- **A small noise is looked for down to its cause, and then in everything that is already published.** A pop that somebody heard in one waltz came from an option of the sound files, and it was in fourteen of the orchestras that were already out: rarely, so nobody had noticed. Whoever hears it is asked to compare two short cuts, with it and without it, before anything is done again; the cure goes in the engine and not in the piece; and **what a program can hear stops the recording**, for nobody can listen to the whole catalogue.
- **What is brought up later is written loud first.** A soft piano hissed in the mix, and the first suspect was its recording: it was clean. The fault was in between, where a program wrote the quiet notes in 16 bits, with almost no steps left for them. A noise is measured at each link of the chain (the sample, what the sampler writes, the mix, the compressed file) before one of them is blamed; no step in between may leave a quiet sound in few bits; and if one instrument has it, all that go the same way are measured.
- **A detector only hears what it was told to look for.** The pops at the beginning of a note were cured, and a program watched for them; the ones of an instrument that stops dead were in every orchestra, and nobody saw them, because nothing looked at how a recording *ends*. When a fault is found, its relatives are looked for too: the beginning, the middle and the end of a note, of a line and of a file. And every instrument is gone over alone and whole, not only in the places where one expects it: in the mix, the others hide it.
- **Nothing is recorded in bulk until a few pieces are clean from end to end.** The same orchestras were recorded four times, each one for the last fault that somebody had heard. When that was done at last, two more faults came out that nobody had pointed out: an entrance after a breath that cut what still rang, made by the engine itself, and soft timpani whose samples crackle. The steps are in *Before recording many* ([design/orchestrations.md](design/orchestrations.md)).
- **What the engine does to help is suspected first.** Making an entrance gentle, starting a note earlier, skipping the beginning of a sample: three of the noises came from our own helps, and not from the recordings. Any change of level is a slope and never a step, and each help has its test with a sound that is still ringing.
- **When a cure changes nothing, the cause is another one.** Strings that were heard in slices were written again twice, with other dynamics and with ties, and the count of bad joints did not move by one. Measuring each joint (when a note is let go, when the next one begins) said it in a minute: it was in the engine, and in every piece. Measure before the second attempt.
- **Only free sounds in the project**, never those of a bank that somebody has bought.
- **The sound of the transverse flute is settled**: it is not changed without agreeing it first. “Flauta” may be the recorder: always say which one. A sample sounds with the instrument that it is for.
- What changes silently looks like a fault: say it when a page is moved by an octave, and for which instrument a work is.
- A tune of a database may have its signature or a note wrong (Korobeiniki, Deck the Halls): the last note rules, and `mend`, `up`, `sign` in `tools/bt/folk.py` put it right without moving the rest.
- Never `python -m bt.build` without ids.
- **A recording to judge a piece by is made with the flute of the app** (`python -m bt.taste`, `app/tests/guide.mjs`) and not with `voice.live`, which only repeats the samples: held notes sag a little, and it sounds out of tune.
- **What an artificial intelligence composes says so** in its `rights`, under a name of its own that nobody takes for a person, and never under the trademark of a company.
- **The pulse of a recorded accompaniment does not move, except in the last bars.** Our bands gave way at the end of each phrase, as people do: a metronome, a game of rhythm or somebody who studies slowly cannot use that, and where the tune ran on it seemed to stumble.

## Screens

- Light that flashes with a note is never wanted. The default cursor frames the note and paints it red.
- A control that can silence or hide something needs a floor, a warning, or a visible way back. When “nothing sounds”, look first at the general volume of the app.
- A slider ignores a finger that goes up or down the page.
- For anything that is looked at or played with, let a person try it before the long tests. For the rest, test first.
- **A picture that somebody has drawn is not cut, bent or deformed by a program.** Ask for the one that is needed, with a guide of the exact shape. Hands on an instrument are photographed from the models in three dimensions (`tools/blender/pose.py`).
- **A hand on a keyboard looks right only in this order** (`core/keyhand.ts`): the hand is straight, as vertical as it can be, and it moves instead of turning; then it opens, all the fingers a little further from each other, like a fan; and only when it gives no more does a finger stretch. The thumb is not a fifth finger: it comes from the wrist, in an arch, and opposes the others. When it passes under them no hand is drawn, for from above it is a tangle: lone fingers (`assets/hand/fingers.webp`), straight and thin, one on each key and none over another. **Better no hand than one with twisted fingers**; `tests/keyhand.test.ts` goes over every position of the lessons.
- Show a sheet with the real cases, numbered: whoever looks at it says which ones are wrong in a minute. An image of one good case hides the bad ones.
- Nothing heavy waits at the door. What is not needed to begin (the pages of a course, a voice, a model) comes when it is opened, and is kept so that it works without a connection.
- Measure on slow devices: a slow tablet and a phone are what people have. Never animate many notes of the score one by one.
- A microphone may be open and give nothing (another app has it, or the phone does not like how it was asked for), and nobody notices but the one who plays. It is asked for in other ways, what comes in is seen on the screen, and if there is nothing it is said.
- Stopping the music does not close the sound: a tablet with its screen off had no battery hours later. Every `AudioContext` goes through `audio/rest.ts`, which stops it when the page is not seen.
- What is kept open “just in case” is heard: a tone for wireless speakers went on in the speaker of a phone, with a score that nobody was playing, and clicked. Sound and microphone are open only while something sounds or listens, and a guess about the device (what the browser says that it takes) is not a fact.
- A dialog at the end of something has a cross, and two or three buttons: again just the same, and back to where one was. Everything else goes behind *More options*. The one at the end of a piece had grown to eight, one at a time and each with its reason, and there was no way back to the score.
- Bluetooth is late by some 200 ms, and a speaker falls asleep: the metronome keeps it awake. The delay that somebody sets by ear is respected.
- A thing that is struck looks like one, and not like a button: the drum was a rounded rectangle until one was drawn. And **one thing is asked for at a time**: that the finger stayed on the drum for as long as the note lasted seemed right, and was frustrating once it was used.
- **The stand has four buttons: to the beginning, the speed, play and Options.** Every new thing had brought its own button, until nobody found any. What is new goes in the panel (`ways` and `groups` in `Stand.vue`, drawn by `ui/Options.vue`), with its drawing *and* its name, and its explanation in `HELP`. What is on is said by a chip on the score, that a touch puts off: a panel that hides something that is on would be worse than the buttons.

## Building, testing, publishing

- A portable Node, if there is one, goes in the `PATH` of each shell. Python is `tools/.venv/Scripts/python`, never the bare one, with `PYTHONIOENCODING=utf-8`; for Playwright, `.tools/pw/Scripts/python`.
- `ruff` runs from `tools/` for the factory, and from `app/` for `app/tests/*.py`, or the line length is another one and the whole file changes. Prettier never touches `docs/*.md` nor `teacher.json`.
- After changing the shapes in `tools/bt/library.py`: `python bt/library.py schemas ../app/src/core/schemas`, prettier on them, and **publish the app before the teachers**, because the guard of the old app refuses what it does not know. The same file is copied to each teacher.
- The guard understands only some words of JSON Schema (no `const`). The files of a teacher may have 4 MB, a course 600 lessons.
- A build that is cut short has no `dist/sw.js`, and half of the end-to-end tests fail. Do not build while tests run on that `dist`.
- The page has a strict CSP: in tests `wait_for_selector` or `a.wait`, not `wait_for_function` with a string.
- `cursor`, `remind` and `smooth` may fail only because the computer is busy: run them again alone before looking for a fault. A mean of six simulated students moves with luck; of twelve, hardly.
- Look at the class that a real newcomer gets on the first day, with the new course: the checker and the tests were content, and somebody who only had the head of the flute in the hands was offered a carol, “right at your level”.
- Things of the app are pushed first (`bash tools/go-live.sh`: `gh-pages`, `master`, and it waits until it is seen), and then `main` of each teacher, whose site is built by a GitHub Action.

## Several sessions at once

- Several sessions may work on one computer, also on other projects. **Temporary files with a name of your own, in your own folder**, never in the common temporary folder: a script with a common name (`ed.py`) turned out to be the one of another project, and it was run on it.
- Never `git checkout FILE`, `git stash` or a revert over work that is not committed. Look at what is there before overwriting it.
- Commands of more than a minute go in the background, in parts.

## Working with helpers

- What to write goes in a brief that anybody can follow, with a finished example, the plan of all of it, a checker to run, and a report that says what is not finished. The ones of the courses are in [design/writing-courses.md](design/writing-courses.md).
- Each one writes in a folder of their own; one program joins the parts, and can be run again. The plan is not run again once writing has begun.
- One writes and another reviews, with the doubts of the first. Some twelve at once is what a computer and the limits of use can bear; if the limit stops them, the files are there and they go on from them.
- A helper that searches for music goes deep: many languages, several rounds.

## A public project

- **Everything that is pushed can be read by anybody, for ever.** No names, tastes, words, plans or computers of whoever works on it: neither in the documents nor in the skills, the comments, the tests or the messages of commits. “X does not want this” is written as the reason, that holds for anybody. A rule of the app is about a kind of thing, and never about a person.
- Authors are credited where credits go (`composer`, `rights`), and nowhere else.
