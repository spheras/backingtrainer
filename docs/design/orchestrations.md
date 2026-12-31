# Accompaniments written by hand

Most accompaniments of our own arrangements are worked out from the chords (`bt/arrange.py`): a style repeats one figure from the first bar to the last, and the form is only that more instruments pile up. It is correct, and it sounds like an exercise: a funny instrument, then everybody, and the end. **They are being replaced, one by one, by accompaniments that somebody has written note by note**, with the same score and the same time, so nothing else of the piece moves: neither the notes, nor the progress, nor what the ear expects.

## How it works

- `tools/scores/orchestra/ID.py` has `write(s, p)`: what each instrument plays, in the notation of `bt/band.py` (slurs, dynamics, breaths, short notes with their own recordings). If the file is there, `bt.build ID` uses it instead of `bt/arrange.py`.
- The sounds: `python -m bt.fetch` brings them to `tools/samples/orchestra`. All are CC0, except the piano.
- `python -m bt.orchestra` says what is written and what is not; `python -m bt.orchestra try ID` records it in `tools/build/orchestra` with and without the guide, and goes over it.
- Clock and form are those of the piece in `bt/pieces.py`. Its `style` and the `level` of its sections only count for the time, no longer for who plays.

## How to write one

1. **Print the tune bar by bar with its seconds and its chords**, and see where it holds, where it runs, and how low it goes. A flute in its first octave is weak: there, two instruments at most.
2. **Say in one sentence what happens** (“remembered by a cello, sung over a lute, danced, and answered by a horn”). Each section is another place, and not the same one with more people.
3. **Give the band a tune of its own**, of four or five notes, that opens the piece, answers while the flute holds, goes against it once, and closes. It is what makes it sound written.
4. **The harmony is written again**: a bass that goes down by step, another chord the second time. On the strong beats, against the tune, note by note.
5. **Nobody doubles the tune.** It belongs to whoever plays. The band sings under it, against it, or in its silences.
6. **No figure lasts more than eight bars**, and nobody plays all the time. After the highest point, a hush says more than another cymbal.
7. **Delicacy.** Nobody comes in suddenly: an entrance is written *pp* and grows, under what already sounds; a leap goes inside a slur, and not with a new attack. What sounds false is most of the times an entrance. The engine helps (`gentle` in `bt/band.py`: it levels the notes of a line, whose recordings differ up to ten decibels, and lets bows and winds arrive little by little), but it does not replace writing it.
8. **Each one, what it can say.** A recorded bow or a breath needs a moment to speak: under a quarter of a second a note, a run sounds smeared. Runs are for harp, guitar, piano, plucked strings and mallets, while the bows hold.
9. The colours of one piece are not those of the one before. Drums only if it is danced.

## Round and round

A short piece ends when one begins to enjoy it. With `ROUND = (36, 4)` in its file it can be played several times without stopping: where bar 36 (the first is 0) should begin, that is the coda, it goes back to bar 0, and from bar 4 on it is as it was the first time. Whoever plays chooses how many rounds, and changes their mind while playing.

- The way back is recorded, not cut: `bt.orchestra` plays two rounds in a row and keeps their joint (the last two seconds of one and the beginning of the other, with what still rings) in the same file, after the piece. `piece.json` says where: `round: { to, until, at }`.
- `to` is where the coda begins, and the bars from 0 to `until` must work after the last chord before it as well as after silence: the same key, and a bass that leads there. Enough bars for the longest tail to die away.
- The introduction is a rest for the player: that is where they breathe between rounds.
- Listen to the joint with `try`, and look at the loudness on both sides of it.

## Before anybody hears it

`try` prints it: nothing under `LOOK AT THIS`; **no entrance that startles**; every rub with the flute looked at (a leading note or a seventh is right; a held semitone is not); and the table of bars: the band a little under the flute, never more than four decibels over it, and only in the great moment. The sections must differ, and the loudest must be where the piece wants it.

Then somebody listens to it, before it is published. A machine does not hear.

## Order

First what is most known and most worth playing on a flute, in order of importance; the tunes for the smallest children stay as they are, because there the marimba is right. Works with the accompaniment of their composer are not touched.

| | Pieces |
|---|---|
| Written | `greensleeves`, `londonderry` |
| Next, in this order | `canon-pachelbel`, `amazing-grace`, `la-manana`, `rey-montana`, `largo-nuevo-mundo`, `jesus-alegria`, `noche-de-paz`, `scarborough-fair`, `oda-alegria`, `nana-brahms`, `para-elisa`, `minueto-sol`, `when-the-saints`, `swan-lake-theme`, `habanera`, `blue-danube` |
| After them | the rest of *Great melodies* and *Songs of the world*; *Ireland and Scotland* and *Dances* (small bands, and not an orchestra); *Christmas*, before December; *Early music* (period instruments) |
| At the end, if at all | *Party*, *Warm-ups*, *First steps* |

Move a piece to *Written* in the same commit that adds its file.
