---
name: review-score
description: Reviews one or several Tutti Academy pieces (or the whole catalogue) as an engraver and a flute teacher would. Use it after creating, copying or changing a piece, after touching any generator in `tools/bt`, and when somebody says that something reads oddly.
argument-hint: "[id ...] (without ids, the whole catalogue)"
---

# Review scores

What is reviewed is what the app opens (`app/public/content/<id>/`), not the recipe. Everything runs in `tools/` with `.venv/Scripts/python` and `PYTHONIOENCODING=utf-8`.

## 1. The checker

`python -m bt.check [id ...] [--quick] [--all]` (`--quick` does not open the audio; `--all` also shows the remarks).

- **ERROR**: it is wrong. It is fixed or it is not published.
- **WARNING**: it is fixed, or written down in `EXCUSED` (`bt/check.py`) with the reason.
- **REMARK**: weigh it. A piece from an old edition may have them all and be perfect.

| Rule | What to do |
|---|---|
| `rest-hides-beat`, `note-hides-beat`, `unbeamed`, `accidental`, `said-twice`, `tuplet-hidden` | `python -m bt.tidy <id>`; nothing has to be recorded again. If it comes back in new pieces, the generator is not calling `tidy` |
| `bar-length`, `length`, `tie`, `beam`, `tuplet` | The source is badly copied: compare that bar with the original |
| `sound`, `size` | Score and card are not the same version: build the piece again |
| `key`, `meter`, `beat` | Put the key, the metre or the pulse right in the recipe |
| `audio`, `ending-cut` | Record again with `bt.build <id>` |
| `card`, `spanish`, `files` | A text (`tools/texts/es.txt`) or a file is missing, or the ambience is not one of `library.MOODS` |
| `range`, `too-fast` | Change the key, the octave or the speed. In an original work not a note is touched: it is left out, or people are told |
| `bare` | No slurs nor dynamics. The checker does not know whether the source has them: look. If it does, bring them; if not, say so |
| `breath` | More than 14 seconds with nowhere to breathe: look for the end of the phrase and suggest where |
| `short`, `ending` | Check with the source that the work is whole |

## 2. Look at it

`python -m bt.look <id> <temporary folder> [first bar] [last bar] [--second]`, and open the PNG files with Read. The drawing is for reviewing: the name “Flute” and the number of every bar come from it, not from the app. The upbeat is bar 0. The checker does not see what gets in the way. Look at least at the beginning, a difficult passage, a change of metre or key, and the end:

- Can one see where each beat starts without counting with a finger?
- Are there notes, dynamics or texts on top of each other? Any word that should not be there?
- Is the spelling that of the key (F♯ and not G♭ in D major)?
- Are the slurs and the staccatos where a flautist needs them?
- In studies, duets and sonatas, does every repeat say “Rep. a–b” with the numbers that are printed? (`continuo.laid` writes it; other pieces do not have it yet, and that is not a fault of the piece.)

## 3. Compare it with the source

Count bars, repeats, verses and movements. If something is missing, the piece is not whole: nothing is shortened in this catalogue. Compare too, note by note, a difficult bar, the ornaments, the slurs and the changes of key: that is where a source that a machine read well goes wrong.

Where the sources are: `.tools/scans` (scanned editions), `.tools/mutopia` and `.tools/lluritu` (LilyPond), `scores/abc`, `scores/nottingham.abc`, `scores/world.txt`. The OpenScore songs are downloaded by their number (the one in `rights`) as MusicXML: `scores/songs/*.json` is an extract that has already lost ornaments, slurs and changes of key, and is no good for comparing. If the source is not at hand, say so.

For a copy made by hand, `python -m bt.copied file.abc [reading.mxl]`.

For an arrangement (`scores/adapted/<id>.json`; what is asked of it, in the `create-piece` skill, `adapting.md`), draw flute and piano together with `python -m bt.recital --draw <id> <folder>` and look at every page: that the tune is all there and is the one people know, that the piano has kept the rest of the original with its harmony complete, that neither goes over the other, that there is time to breathe, that octaves change between phrases, and that the tempo comes back (`!at!`) after each `!to:…!`.

## 4. A teacher’s ear

- Is the level on the card the one a teacher would give? (`bt/level.py` works it out; `level=` overrides it.)
- Is the speed the one it is really played at?
- Is it idiomatic on the flute? Would you set it to a pupil, or play it for pleasure?
- Does the comment say something useful and true?
- If it is played round and round (`round` in `piece.json`; the reason, in `python -m bt.orchestra rounds`): is that place the end of a phrase, does the beginning follow from it, is there time to breathe, and is it true whose the ending is?

- An accompaniment of ours that was recorded: `python -m bt.orchestra try <id>` without anything under `LOOK AT THIS`, or each line of it explained. It listens to each instrument alone and from beginning to end (leaps, notes cut dead, hiss, holes), and that is what a person cannot do for the whole catalogue.

## 5. Report

One line for each piece: **fit**, **fit with remarks** or **not fit**. Below, only what has to change: bar, what happens and how to fix it. Always say what was looked at and what was not: nobody has heard the piece until a person does.

## When there is a fault that the checker did not see

This is for whoever leads the work, not for the reviewing agent, which only reports.

Add the rule to `bt/check.py` and a case to `tools/tests/notation_test.py` that causes it on purpose; fix it in `bt/tidy.py` or in the generator, and run `bt.check` on the whole catalogue. A fault that was seen once cannot come back.
