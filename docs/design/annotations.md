# Writing on the score: research and design

26 December 2026. Research and design only: I changed nothing in the repository. Another process was reformatting it meanwhile, so I cite functions, not line numbers.

**Step 1 is built** (`core/marks.ts`, `core/strokes.ts`, `ui/jotter.ts`, `ui/Tray.vue`; scenarios `marks`, `pencils` and `upgrade`). What was decided differently:
- On phones the speaker stays in the top bar, and the pencil is in the «Partitura» panel. Children, who have no other buttons there, always see it.
- The words are written by a hand of the app's own (`HAND` in `strokes.ts`), not by a font. Letters it does not know (other alphabets) use the font of the app.
- What asks to be looked at after a correction has a dashed frame: with dashed strokes the words could not be read.
- Fingerings offered: *pulgar, 1+1, palanca* for the two lower B♭ (the high one has its own), *anular, corazón* for F♯. Still to be confirmed by a teacher.

## 0. The position

**Marks are musical objects hung on notes, not drawings laid on a page.** The first version has seven stamps, placed by touching near a note and corrected with two arrows. It has no freehand; freehand comes third, with its own rules for reflowing.

Why:
- This score is laid out again on every zoom, rotation and window size. Pixels mean nothing here, and the note is the only thing that lasts.
- The user plays with a finger on a tablet or phone. On a phone, 97 % of the neighbouring note heads in Bach's Partita are less than 40 px apart (measured, §2). Nobody writes a legible "1+1" there with a fingertip.
- The marks a flutist needs most (breath, fingering, "careful here") are small symbols that belong to one note.

It would also beat what others do. Newzik says a MusicXML score stops being "liquid" once annotated [1]. Enote ties drawings to the *bar* [2]. Hanging marks on the *note* means they survive zoom, rotation, transposition and a corrected score.

## 1. What musicians write, and what the apps do

### On paper
| Mark | Notes | Source |
|---|---|---|
| Breath; also "no breath" (N.B.) and "big breath" | Written, tried, erased, written again | [3] [4] [5] |
| Fingerings | Changed often. B♭ has three (thumb, 1+1, lever), chosen by the neighbouring notes | [3] [6] |
| Reminder accidentals | For unfamiliar key signatures | [3] |
| Circles | Useless if every third note has one [5]; one woodwind teacher finds them too vague to bother with [3] | [3] [5] |
| Glasses ("watch out") | Standard enough to have an element in MusicXML and a player's favourite mark | [7] [8] |
| Added dynamics, tempo, translations, pitch tendencies, a pep talk ("relax") | Words, not symbols | [3] |

Two lessons. Marks are **provisional**, so removing one must be as easy as writing it. And a teacher reads them: they show what the student understood [3].

I found no source for how flute teachers *write* the B♭ fingerings. The labels in §3 are a proposal for the user or their teacher to approve.
### In the apps
| App | Good | Bad |
|---|---|---|
| forScore | Stamps, shapes, up to 8 layers a page [9]; once a stylus is used, fingers stop drawing [10] | A reviewer reports the page jumping half an inch on annotating [11] |
| MobileSheets | Very complete | Palm taken for a pinch, so the pen needs two tries [12]; an accidental written before a note was found above or below it days later [13] |
| Newzik | Private and shared layers, symbols, text [14] | Annotating ends the adaptive layout [1] |
| Enote | Marks follow the layout; the anchoring bar is highlighted while writing [2] | Drawing is confined to that bar; no margins |
| nkoda | Layers shareable by link | Does not tell pen from finger; **no export: marks are locked in** [15] |
| Henle Library | Publisher's fingerings as layers | The rubber only works on the active layer; past bug that lost annotations [16] |
| Tomplay (closest rival) | Fingerings, signs, dynamics; new shapes drawn "from the first note to the last" [17] | Nothing found on reflow |
| MakeMusic | Teacher leaves text, highlights and 30 s recordings [18] | Only through assignments |
| Piascore | "Strong, quick and handy" [19] | Zoom and scroll leave small scribbles; hand marks [19] |

**Praised:** speed, stamps, layers, printing with marks. **Hated:** (1) marks made by accident while scrolling or by the palm; (2) marks that move; (3) marks lost or locked in; (4) layers that get in the way of the rubber. The design answers these four.

## 2. How it works here

### What the code allows (read and measured)
- `measure()` in `Stand.vue` already knows, for each instant (`Point`), its quarter `q`, system, x, y and box. Placing a mark is arithmetic on data we already have.
- **Verovio's ids cannot be used.** Loading the same file twice gives different ids (checked on four pieces). Times are identical, also when transposed to another instrument.
- Grace notes have their own instant, so `q` tells them apart from the main note (checked on three pieces).
- Note heads on a 370 px score: median gap 26 px (Bach), 25 px (Greensleeves), 46 px (Au clair de la lune). On 1160 px, Bach: 21 px.
- `verdict.ts` already draws wobbly pencil circles, brackets and arrows, always the same for the same note.
- The existing pencil (`.pen`) is **the ear's**: red, only while stopped, forgotten on playing. The player's marks are something else and must never be red.

### The anchor
`{ q, midi }`: the quarter where the note starts and its *sounding* pitch (instrument transposition removed). The pitch chooses the head in a chord and proves we are still on the same note. Offsets and thickness are in **staff spaces**, never pixels, so they scale with the zoom.

- Breath hangs on the note *after which* one breathes, drawn midway to the next head, or at the end of the line.
- Everything else is centred over its note. Several marks on a note stack upwards: fingering nearest, breath on top.
- Marks clear whatever Verovio engraved above that note (slur, trill, tempo words), measured only in systems that have marks.

### When the score is corrected
Content is regenerated, and `tidy()` in `content.ts` deletes the old files. So each set of marks keeps the list of notes it was written on (`basis`: `[q, midi]` pairs; 14 KB for the longest piece, about 2 KB for a typical one of 168 notes).

On opening, if the list is the same, nothing happens. If not, old and new notes are **aligned** (edit distance), and every mark moves to its note's new position.

I tried this on Bach's Partita (1338 notes) with a bar added in front, 20 pitches changed, 15 notes split and 3 removed. It took 26–49 ms:
- 1322 notes landed exactly.
- 13 landed on the other half of the same split note. Preferring the first half would fix these.
- 2 landed on the neighbouring note, and 1 on an identical note of the added bar.

A mark whose note vanished goes to the nearest surviving note. It is drawn dashed, as is a fingering or accidental whose note changed pitch. One message says «La partitura se ha corregido: revisa 2 marcas». **Nothing is ever deleted silently.**

### Freehand when the layout changes (third step)
A drawing is the strokes made in one go (under 1.2 s apart and close together). On finishing it is classified by itself:
- **Small** (two notes or fewer, or under 6 staff spaces): rigid. It hangs on its nearest note and moves whole.
- **Wide** (a slur, a hairpin, a line): each point keeps the *quarter* where it was drawn, so it stretches with the notes. If a line break falls inside, it is cut there, as engravers do with slurs.

Wide handwriting may be cut by a line break. The text stamp exists for that, and the app does not try to recognise handwriting. The Microsoft work on reflowing ink warns that anchoring parts of strokes is not enough under unconstrained reflow, and that badly reflowed ink can mislead [20]. I read excerpts only, not the paper.

### Drawing without costing frames
- One small `<svg class="jot">` **inside each `.sys`** that has marks. `.sys` already has its own layer, so marks scroll with it: no new layers and no work per frame.
- Written once after `measure()`; nothing in `tick()`. A change repaints one system.
- No CSS transitions, filters or `mask`.
- Marks are visible **while playing**: that is their purpose.
- Marks need air above the line. A class like `.named` adds the space between systems when the piece has marks *or* on entering the mode, keeping the bar under the eye in place (`keep` already does this). That avoids forScore's page jump.
### Rejected
| Alternative | Why not |
|---|---|
| Canvas or image over the page | Dies on the first zoom |
| Freezing the layout once annotated (Newzik) | Loses pinch, rotation and the phone |
| Anchoring to the bar (Enote) | Marks drift off the note when spacing changes |
| Verovio ids, or writing ids into the MusicXML | The first change on each load; the second needs every score regenerated and does not cover imported ones |
| Injecting marks into the MEI so that Verovio engraves them | Reloading takes 1.3 s for Bach plus 0.9 s of layout (on this computer) for each tap, and they would look printed instead of the player's own |
| Freehand first | Most of the cost (palm, scrolling, reflow), least use for a finger |
| Named layers | A cause of complaints; two are enough: mine and my teacher's |

## 3. Interaction

### Entering
A **pencil button** in the top bar, only while stopped. It opens a mode with its own tray in place of the play controls, as choosing a passage does now. **Outside the mode nothing changes**: tap, two taps, pinch and hold do what they do today, so no mark can be made by accident.

On a 390 px phone a fifth 50 px button would leave the title about 70 px. Below 560 px the speaker button moves into the volume sheet (it is also in Settings).

### The tray (every button 48 px; fits 390 px in two rows)
- Row 1, tools: **Aire · Digitación · Ojo** (circle) **· Alteración · Matiz · Gafas · Texto**
- Row 2: **◀ ▶ · Borrar · Deshacer · Rehacer · Listo**
- Above it, chips for the chosen tool: `’ (’) N.B.` / `♯ ♭ ♮` / `pp p mp mf f ff cresc. dim.` / four colours
- Fingering chips **depend on the note**. For B♭/A♯: *pulgar, 1+1, palanca*. For F♯: *anular, corazón*. For others: up to 12 characters. Only for profiles whose instrument is the flute; others get the free field.
### The gestures
| Gesture in the mode | Does |
|---|---|
| Tap near a note | Puts the mark on the nearest note, which lights up; it stays selected |
| **◀ ▶** | Moves it to the previous or next note |
| Tap a mark (22 px around) | Selects it: change, move or delete |
| One finger drags / two pinch | Scroll and zoom, as always |
| Two taps, hold | Nothing in step 1; hold will move a mark up or down in step 2 |
| Play, pedal, Escape, Android's back | Leaves the mode; play and pedal also start the music |

The arrows are the answer to the fat finger: touch roughly, then correct. No magnifier and no need to zoom in first.

- **Undo and redo:** the last 100 changes, until leaving the stand. Every change is saved at once; there is no "save".
- **Hide:** «Mis marcas» in the «Partitura» sheet, with «Borrar todas» and an undo in the message.
- **Colours:** graphite (default), blue, green, violet, one value for each kind of paper in `looks.ts`. Never red: it belongs to the ear, the cursor and the sounding note.
- **Look:** pencil strokes from the same generator as the ear's circles, not printed glyphs.
### Children
The same pencil button and three large tools: **Aire, ¡Ojo!** and **Estrella**, plus Borrar, Deshacer and Listo. Marks made in one mode are seen in the other.
### Stylus
In steps 1 and 2 a pen is a precise finger. In step 3, with the «Lápiz» tool:
- `pointerdown` with `pointerType === 'pen'` comes before `touchstart`, so that `touchstart` can be cancelled and the page does not scroll under the pen.
- Once a pen has touched, fingers only scroll and zoom (forScore's rule [10]) and a resting palm draws nothing.
- Without a pen, one finger draws and two scroll. `fingers()` must learn to pan with two, because `touch-action` has to be `none` meanwhile.

This must be tried on a real tablet: MobileSheets' pen problems differ from one Samsung model to another [12].

## 4. Storage, copies and the teacher

- A new `marks` store, one record per profile, piece, voice of a duet and layer, with a `profile` index.
- **Danger in `db.ts`:** `upgrade()` creates every store unconditionally. Raising the version to 2 without looking at `oldVersion` throws, `db()` falls back to memory, and the user appears to have lost everything. Each step needs its `if (old < n)`. An older app opening the new database fails the same way, so publishing cannot be rolled back lightly.
- **Backup:** an optional `marks` field with `version` still 1. Old copies still load, and old apps ignore the field instead of rejecting the file.
- **Restoring** merges mark by mark: the newest `when` wins. A deleted mark leaves `{ id, when, gone }`, so an old copy does not bring it back.
- **Deleting** a profile or an imported piece deletes its marks (`removeProfile`, `Piece.vue`).
- **Lasting:** the app never calls `navigator.storage.persist()`. Marks are the first thing that cannot be redone by playing, so ask on the first one. Safari caps script-written storage at seven days of use without a visit; installed apps count separately [21].
- **Imported pieces** get an id from the clock and are not in the backup, so their marks only return on the same device. Later: offer them to a new import whose notes match `basis`.

**A teacher, later, without a server:** a small file (piece, voice, `basis`, marks, name) sent with `navigator.share`, as the backup is. It opens as another record with its own `layer` and `from`: read-only, in its own colour, with one switch to hide it. The same alignment covers different versions of the score. Needed from day one: per-mark ids, `when`, `basis` and `layer`. All are in the model.

## 5. What to build
### Data model
```ts
/** Where a mark hangs: the quarter where the note starts and how it sounds (0: a rest) */
export interface Hook { q: number; midi: number }
export type MarkKind = 'breath' | 'finger' | 'ring' | 'sign' | 'dynamic' | 'look' | 'text' | 'star'
  | 'slur' | 'hairpin'   // step 2: they use `to`
  | 'ink'                // step 3
export type Lead = 'graphite' | 'blue' | 'green' | 'violet'
export interface Mark {
  id: string; kind: MarkKind; at: Hook; to?: Hook
  /** the breath, sign, dynamic, fingering or words */ text?: string
  color: Lead
  /** staff spaces up, on top of the automatic height (step 2) */ dy?: number
  /** x, y, x, y… x in staff spaces from the head, or in quarters from `at` if there is `to`; y in staff spaces */ ink?: number[][]
  /** last change */ when: number
  /** the score changed under it */ check?: boolean
}
export interface Gone { id: string; when: number; gone: true }
export interface MarkSheet {
  /** profile/piece/part/layer */ key: string; profile: string; piece: string; part: 1 | 2
  /** 'own', or the one a teacher sent */ layer: string; from?: string
  /** the notes it was written on: quarter and sounding pitch */ basis: [number, number][]
  marks: (Mark | Gone)[]; last: number
}
```
### Steps
Effort unit: one change with its test, reviewable on its own.

| Step | Contents | Units |
|---|---|---|
| **1. Stamps** (recommended first version) | Database and migration (1), backup and merge (1), anchoring and alignment (1), placing and drawing (2), mode, tray and undo (2), children, English, papers, hiding (1), end-to-end tests (1) | **9** |
| 2. From note to note | Slur, hairpin, hold to move, copy to an identical passage | 3–4 |
| 3. Freehand | Pen and palm, two-finger scroll, strokes, reflow, rubber | 5–6, plus trials on a real tablet |
| 4. Teacher | File, second layer, switch | 2–3 |

The repeats deserve the copy in step 2. They are written out one after another, so a breath in bar 5 is missing in its repetition: something paper does not suffer.

If step 1 must shrink, drop glasses, text and dynamics (7–8 units left). Do not drop undo, backup or alignment.
### Files
| File | Change |
|---|---|
| `core/marks.ts` (new) | Pure logic: hook, nearest note, alignment, merge, undo |
| `core/strokes.ts` (new) | Pencil generator taken out of `verdict.ts`, plus the new shapes |
| `ui/Tray.vue` (new) | The tray; `Stand.vue` is already too big |
| `core/types.ts`, `core/db.ts`, `core/state.ts` | Types; version 2, backup, merge; load, save, delete with the profile |
| `screens/Stand.vue` | Button, mode, first line of `tap`, `touch.hold`, `guard`, `key`; draw at the end of `measure()` |
| `screens/Piece.vue`, `fx/looks.ts`, `ui/Icon.vue`, `core/en.ts` | Delete with an imported piece; colours; icons; English |
| `core/touch.ts` | Step 3 only |
| `score/worker.ts`, `client.ts`, `fx/*` effects | No change |
### Tests
- **`marks.test.ts`:** nearest note, graces and chords; the same hook under another transposition; alignment (bar in front, split, removed and changed notes; no mark lost); merge with deletions; undo; an old backup still loads.
- **`app_e2e.py marks`:** put, move, undo, delete; reload and still there; zoom and rotate, each mark within one staff space of its note; hidden and shown; the pedal leaves the mode and plays; another profile does not see them.
- **`app_e2e.py upgrade`:** create a version 1 database with progress, open the app, everything is still there. **The most important test.**
- **Existing ones to extend:** `touch` (40 px audit of the tray; outside the mode, a tap, a drag and a pinch leave no marks), `kids`, `english` and `panels`, `looks` (contrast of the four colours), `private` (works, not saved), `smooth` with 100 marks against none.
### Risks
| Risk | Answer |
|---|---|
| The migration hides the user's progress | `oldVersion`, the `upgrade` test, and advice to make a backup before publishing |
| Marks over engraved slurs and words | Automatic height in step 1, by hand in step 2; look at ten real pieces with `bt.look` as a guide |
| `Stand.vue` keeps growing | Logic in `marks.ts`, tray apart |
| The fingering labels are wrong | Ask the user and their teacher first |
| Alignment hangs a mark on a neighbour | Rare in the trial (3 of 1338 notes on a different note); `check` flags a changed pitch, not an identical neighbour |
| Frames | Argued from how `.sys` works, **not measured**: `smooth` decides |
| Too many marks | Colours and hide; no limit |
### To ask the user
1. How do they and their teacher write the three B♭ fingerings?
2. Do they own a stylus for the tablet? If so, step 3 goes before step 2.
3. May the speaker button leave the top bar on phones?

## Sources
Marked *(excerpt)* where the site refused a direct visit and I only read what the search engine showed.

1. Newzik, smart zooming in MusicXML *(excerpt)*: https://support.newzik.com/en/support/solutions/articles/77000153444-smart-zooming-in-musicxml
2. Enote, annotations and layout *(excerpt)*: https://help.enote.com/hc/en-us/articles/4403778022034 and https://help.enote.com/hc/en-us/articles/4406388462098
3. Bret Pimentel, using a pencil like a pro: https://bretpimentel.com/using-a-pencil-like-a-pro/
4. Horn Matters *(excerpt)*: https://www.hornmatters.com/?p=459
5. The Instrumentalist, mark music effectively *(excerpt)*: https://theinstrumentalist.com/april-2012/mark-music-effectively/ . The search summary did not say which of its results gave the circle and N.B. advice.
6. Three B♭ fingerings *(excerpt)*: https://www.virtualsheetmusic.com/experts/fluteshow/b-flats-fingering
7. MusicXML, eyeglasses *(excerpt)*: https://www.w3.org/2021/06/musicxml40/musicxml-reference/elements/eyeglasses/
8. Colorado Public Radio, pencil it in *(excerpt)*: https://cpr.org/2014/03/24/pencil-it-in-one-thing-a-good-musician-always-remembers-at-rehearsal
9. forScore, layers and stamps: https://forscore.co/kb/working-with-annotation-layers/ , https://forscore.freshdesk.com/support/solutions/articles/151000205076-using-stamps-and-shapes-for-common-markings
10. forScore, preventing finger input: https://forscore.freshdesk.com/support/solutions/articles/151000205077-preventing-finger-input-while-drawing
11. forScore, App Store reviews *(excerpt)*: https://apps.apple.com/us/app/forscore/id363738376
12. MobileSheets forum, pen and palm: https://zubersoft.com/mobilesheets/forum/thread-11101.html
13. MobileSheets forum, marks that move: https://www.zubersoft.com/mobilesheets/forum/showthread.php?tid=7829
14. Newzik, annotations on the web: https://support.newzik.com/en/support/solutions/articles/77000506316
15. Scoring Notes, nkoda review: https://www.scoringnotes.com/reviews/nkoda-review/ (an early version of the app)
16. Henle Library, App Store reviews and version notes: https://apps.apple.com/us/app/id1021283948
17. Tomplay, App Store: https://apps.apple.com/us/app/tomplay-sheet-music/id1054809074
18. MakeMusic, annotations: https://www.makemusic.com/?p=46782
19. Piascore reviews *(excerpt; the search did not say which page holds each quote)*: https://justuseapp.com/en/app/406141702/piascore-smart-music-score/reviews , https://apps.apple.com/au/app/piascore-smart-music-score/id406141702
20. Reflowing ink *(excerpt)*: https://patents.google.com/patent/US8250463 ; Bargeron and Moscovich, CHI 2003, doi 10.1145/642611.642678
21. Safari's seven-day cap *(excerpt)*: https://webkit.org/?p=14403 , https://www.theregister.com/2020/03/26/apple_relax_were_not_totally/
