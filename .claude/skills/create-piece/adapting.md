# Arranging a famous work for the flute

A work written for the piano, the orchestra, the violin or the voice, in which the flute takes the tune and the piano keeps **all the rest of what the composer wrote**, not only the left hand. They make the collection “Arrangements” of Aurelia’s library. The rights are those of any piece ([sources.md](sources.md)).

Everything runs in `tools/`, with `.venv/Scripts/python` and `PYTHONIOENCODING=utf-8`.

## In order

1. `python -m bt.adapt SOURCE --look`: bars, metres, keys, voices, words, and which keys put the tune in the range of the flute.
2. `python -m bt.adapt SOURCE ID --up N …` writes a draft: `scores/abc/ID.abc` (the flute) and `scores/abc/ID.band` (the piano). The options are at the top of `bt/adapt.py`; the notation, at the top of `bt/copied.py` and `bt/recital.py`. It says what it could not write.
3. `python -m bt.recital --draw ID FOLDER` draws flute and piano together. **Look at every page** and correct both files by hand: the draft is never good enough.
4. `scores/adapted/ID.json`, the card (below).
5. `python -m bt.adapted ID` records it and runs the checker. No ERROR, and no WARNING without its reason in `excused`.
6. `python -m bt.look ID FOLDER` draws what the student reads. Look at it whole.
7. Compare with the source: the same number of bars, the same repeats, and three difficult passages note by note.

## What makes a good arrangement

- **Is it a tune?** The flute must have something worth playing from beginning to end. If half of the work is not a tune, choose another work.
- **Whole**, with its middle section and its repeats. What the source writes with *D.C.*, *D.S.* or a coda is written out.
- **The key**: the one that puts the tune where the flute sings, with few accidentals (up to three or four). If the original one works, that one: people play along with recordings. In general, most of the notes between G4 and E6; nothing under C4; B♭6 only in passing; from B6 on, only if the work is of level 5.
- **Octaves** change between two phrases, never in the middle of one. A low tune under a thick piano is not heard: up an octave. When a phrase comes three times the same, one of them an octave higher is what an arranger does; it is not compulsory.
- **It is a wind instrument.** A breath at the end of every phrase: a rest that was there, a long note made shorter, or `!,!`; never more than some ten or twelve seconds without one. The slurs of a pianist cover eight bars: those of the flute go from breath to breath, and shorter where the tongue says something. Repeated notes, scales and staccatos need their articulation.
- **Not everything is for the flute.** The introductions, the answers between phrases and the bridges in chords stay with the piano, and the flute rests: that is chamber music. But more than eight bars of rest in a row are too many, unless the work is long.
- **What is not possible on one flute**: octaves and chords, the top note; a tremolo or a broken chord with the tune inside, the tune; two voices, the one that sings, and the other one stays with the piano. A run that goes out of range turns back at the octave where the harmony lets it.
- **The piano keeps its harmony complete.** When the tune goes away, look at each strong beat: if the chord is left without its third, or the bar without a beat, keep the note there (`--double` in the draft, or by hand an octave lower). Do not leave the piano doubling the whole tune: then the flute is one too many.
- **They do not step on each other.** If what is left to the piano goes higher than the flute for a while, one of the two changes octave. The bass is never moved up.
- **Ornaments** are signs in the flute (trill, turn, small notes) if the student knows how to play them, and written out in the piano, which only understands small notes `{..}` and the rolled chord `R`.
- **It has to breathe, and it has to be possible to follow it.** `bpm` is the speed at which it is really played, in crotchets. The `rit.` of the source is `!to:.85!` in the piano, and it lasts until the next mark: **always write `!at!` where the tempo comes back**, or it goes on slowing down. A cadence that is not marked may take `!to:.94!`; a new section with another speed, `!t:80!`. A little is enough: somebody has to play over it.
- **Pedal**: without marks it changes with the harmony, which is usually right. If the source has them, `!P!` in every bar; in music without pedal (baroque, staccato basses), `"pedal": false` in the card.
- **Dynamics** in both: those of the source, one level more for the flute in the low register. A piece without any is not finished. They tell its form: where it is born, where it grows, which is the summit, how it ends; one level from beginning to end is a fault, and so is a change in every bar.
- **The accompanying instrument is chosen, not taken by habit**: by its character, its range and how it goes with the flute. `harpsichord`, `lute` (its soft, dry stop) and `organ` for old music; harp for running notes; cello or bassoon for a bass that sings; clarinet or viola for a voice of like weight; piano where the piece is a pianist's. A subject is articulated alike in every voice, with slurs and dots also in the `.band`.
- **What copies lose most are ties and trills**, and more than pitches: a trill written out from its upper note was taken for the tune of a famous bourrée, and ties that were guessed joined the three repeated notes of a subject. Pitches, ties and ornaments are compared by program with an edition (kern, LilyPond, DCML), voice by voice, before anything is recorded.
- `T` in a `.band` is neither heard nor drawn: a trill of the accompaniment is written out. On the organ, a tenuto takes away the air before a repeated note: use dots.
- Titles or words that are not Spanish, French, Italian or English of the score, comments of the uploader and fingerings: out.

## The card

```json
{
  "title": "Prelude in E minor",
  "subtitle": "Op. 28 no. 4 · originally for piano",
  "composer": "Frédéric Chopin",
  "key": "e",
  "bpm": 60,
  "beat": 1,
  "palette": ["#26324f", "#8fa3c4", "#fbeed3"],
  "ambience": "stars",
  "trim": {"flute": 1},
  "about": "Two or three sentences: something true about the work, what the flute does in this arrangement, and what to look after when playing it.",
  "rights": "…",
  "es": {"title": "Preludio en mi menor", "subtitle": "Op. 28 n.º 4 · original para piano", "about": "…"},
  "excused": {"rule-of-the-checker": "why it is on purpose"}
}
```

- `key`: `G`, `Bb`; minor in small letters, `e`, `f#`. `beat`: what the metronome ticks, in crotchets (1.5 in 6/8, 9/8 and 12/8; 2 in 2/2; 0.5 when quavers are counted). `ambience`: fireflies, stars, snow, petals, bubbles, confetti, sparks or none. `palette`: a dark colour, a middle one and a light one, that suggest the piece. `trim`: decibels more or less for `flute`, `rh`, `lh`. `level` (1–5) only if the one worked out is clearly wrong.
- `title`: the name that people know. If nobody knows it by a name, the kind of work and its key **as it sounds here**; when the key is not the original one, the subtitle says it: “· originally for piano, in D♭ major”.
- In Spanish, a natural sentence, not a translation word for word. The notes are do, re, mi. Speak to the student of *tú*, and never suppose whether they are a man or a woman.
- `rights`, by where it comes from:
  - DCML corpora: `Work in the public domain. Arranged for flute and piano for this app from the edition of the Digital and Cognitive Musicology Lab (DCML), under CC BY-NC-SA 4.0, not to be sold; the arrangement has the same licence.`
  - ASAP dataset: the same with `from the score of the ASAP dataset (Foscarin and others, 2020), under CC BY-NC-SA 4.0`.
  - PDMX: `Work in the public domain. Arranged for flute and piano for this app from a transcription of the MuseScore community in the PDMX dataset, given to the public domain (CC0).` If `index.txt` says `publicdomain` instead of `cc-zero`: `marked as in the public domain`.
  - One that was written for an orchestra, for strings or for a guitar gets a band of its own after its piano (`scores/orchestra/ID.py` and `python -m bt.reband ID`: `docs/design/orchestrations.md`): then `for flute and a band` here, and the texts name who plays instead of the piano.
  - If the source is itself an arrangement (an orchestral work put on the piano), say so: the work, and that the reduction is of that community.
