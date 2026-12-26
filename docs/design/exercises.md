# BackingTrainer: exercises

Agreed with the owner on 2026-12-26: exercises of every kind, written by us, by the hundred. This replaces point 3 of section 7 in `features.md` ("warm-ups made on the device").

## 1. The idea

An exercise is **written by the app on the device, from a rule**, not stored. Scales in 30 keys, in ten patterns and eight articulations are thousands of pages that weigh nothing, and no page is a copy of somebody's method. Each one is an ordinary score for the rest of the app: cursor, speed, loops, metronome, guide flute, the ear and the marks work as with any piece.

What nobody wants is a list of three thousand cards. So there are two doors:

- **A path**: about 150 exercises chosen by us, with a name, a purpose in one sentence and an order, from the first five notes to three octaves. This is what most people use.
- **A bench**: choose kind, key, range, articulation and rhythm, and play. For the student whose teacher said "thirds in A major, slurred in twos".

## 2. The families

| Family | What it trains | Contents |
|---|---|---|
| **Sound** | Tone, breath, tuning | Long notes, swelling and dying away, descending by semitones, octaves slurred, a note held over a changing chord |
| **Scales** | Fingers, keys | Major, natural, harmonic and melodic minor, chromatic, pentatonic, blues, whole tone; five notes, one, two and nearly three octaves |
| **Arpeggios** | Leaps, harmony | Major, minor, augmented, dominant and diminished sevenths; straight, broken, in inversions |
| **Patterns** | Evenness | Thirds, fourths, sixths, groups of three, four and five notes climbing the scale |
| **Fingers** | The awkward changes of the flute | C-D, F-F♯, B♭-B, E-F♯ of the third octave... slow, then in shorter values |
| **Articulation** | Tongue and slurs | One figure in every articulation: tongued, slurred in twos, 3+1, 1+3, 2+2, off the beat, staccato, double tongue |
| **Rhythm** | Reading and pulse | One difficulty at a time (dotted, triplets, syncopation, 6/8, ties) on few notes, over an accompaniment |
| **Reading at sight** | Reading | A new short melody each time, for the level: it is seen once |
| **From your piece** | What resists | The bars that go wrong, taken apart: slower, in other rhythms, from the last note backwards, adding a note each time |

The last one is the most valuable and nobody offers it: the tutor knows which bar fails and the app writes the exercise that cures it.

## 3. What makes an exercise good (and not a printout)

- It is **correct engraving**: right key signature, right spelling (F𝄪 in G♯ minor, not G), beams by the beat, slurs that fit the bar, no needless ledger acrobatics, a breath where a person needs it and an ending on a long tonic.
- It fits **the player**: range and note values by level. Nobody meets a C7 by surprise.
- It has **one purpose**, said in one sentence, with one thing to listen for.
- It has **somewhere to go**: played cleanly at a speed, it offers the next speed; at the target, the next key or articulation. Keys go round the circle of fifths, with the least practised first.
- It **sounds like music**: with a tonic-and-fifth drone or soft chords made on the device. It is the flute against a harmony that teaches tuning, not the metronome alone. Both can be switched off.
- It is **short**: one minute to three.

## 4. How it is made

`core/drills.ts`, pure and without the page: `drill({ kind, key, mode, span, articulation, rhythm, bpm }) -> { xml, info }`, with `info` shaped like the one of an imported piece. `pieceInfo()` and `pieceFiles()` get one branch each.

- **Ids are the recipe**: `x.thirds.A.major.2.slur2`. Nothing to store, links and progress last for ever, and a changed rule must not change what an old id means (add a version if it must).
- `core/path.ts` holds the chosen path: ids with their title, purpose and level.
- Reading at sight adds a seed to the id. It writes the harmony first, then a melody with its phrases, never random notes. It is built last, and only stays if it can be played with pleasure.
- **The sound**: the drone uses the sampled voice that already exists or an oscillator of its own; chords, later, a few notes of the piano. All through `engine`, on its clock, so that nothing drifts.
- **Tests**: every kind in every key and range goes through the unit tests (bars that add up, range, spelling, one accidental for each degree, slurs inside the bar) and through Verovio without a warning. They are cheap, so test all of them, not a sample.

## 5. Where it is

A third tab in the library, "For you | All | Exercises", with the families as large pictures, the path under each and the bench as a button. In the children's mode, only Sound, five-note Scales and Rhythm, with their looks. In the statistics the minutes count like any others, and a small wheel of the 24 keys shows which ones are asleep. The tutor may begin a session with one.

## 6. Steps

1. The generator, scales, arpeggios, patterns, articulation and long notes; the tab, the bench and the first part of the path; drone. **Built**: see “Exercises” in `docs/architecture.md`. The path has 100 steps.
2. Fingers and rhythm; chords made on the device; the wheel of keys; next speed and next key.
3. From your piece, together with the tutor.
4. Reading at sight.
