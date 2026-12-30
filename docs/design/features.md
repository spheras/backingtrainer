# Tutti Academy: which features would help a flute student most

Research of 2026-12-26. Nothing in the repository was changed. Code is cited by file and function, not by line, because the sources were being edited meanwhile.
Reader in mind: intermediate flautist, alone at home, phone or tablet on the stand, both hands busy.

## 1. The short answer

1. **Two repairs come before any feature.** The microphone verdict sometimes calls a right note missing, and an iPad that has not installed the app can lose all its progress after seven days (section 3).
2. **Then build, by value: passages that resist, recording oneself with the band, warm-ups made on the device, fingerings from a tapped note, today's plan.**
3. **Three of the proposed candidates already exist.** Backup and restore, pedal and keyboard, and a drone are in the app. They need finishing, not building.
4. **Do not chase the competitors** on an accompaniment that follows, live red and green notes, streaks or social features. Their own users complain most about wrong verdicts and paywalls, and this app has no paywall. A score that follows the player, with nothing sounding, is another matter and is built (section 10).

## 2. What already exists (read in the code)

| Candidate | State today | What is missing |
|---|---|---|
| Backup and restore | `backup()`, `restore()` in `core/db.ts`, buttons in Settings | Imported pieces are not in the file. Settings are saved in it but never restored. No `storage.persist()` |
| Pedal and keyboard | `key()` in `Stand.vue`: PageDown or ArrowDown plays and pauses, PageUp or ArrowUp restarts, arrows move a bar, `l` loops | Nobody is told. The score scrolls by itself, so page turning is not needed |
| Hard passage | `hardest()` in `core/practice.ts`: **one** passage per piece | `heat` mixes three things: laps played, bars where one paused, mistakes heard. Practising a passage makes it look harder, and nothing ever lowers it |
| Slow loops that speed up | `ramp` and `rateOf()`: +5 % every n laps up to 100 % | It speeds up whether or not the laps were clean |
| Drone and tuner | `Tuner.vue`: 12 reference notes, ribbon over a string, steadiness over about 1.5 s, each held note on a staff with how far it was | Drone is only in the tuner, never under music. The notes are forgotten on leaving |
| Intonation | `judge.ts` measures cents on held notes and keeps one median for the whole take | The per-note values are thrown away |
| Recording | `tap.worklet.js` takes microphone and app output on the same samples. The worker keeps 12 minutes at 12 kHz | Only used for the verdict. It cannot be heard |
| Fingerings, warm-ups, plan, links, printing | Nothing | Everything |

## 3. Before anything else

**A. Trust in the ear.** The project's own notes say the `ear` scenario fails about half the time, because an early pause can turn a right note into "missing". It has never been tested with a real flute. Lists of passages, intonation reports and plans would all inherit that error. This is the exact complaint that sinks tonestro: "I was playing the correct notes and it registered either too high or too low" and "I'm playing the right notes and it's telling me I'm wrong" ([App Store reviews, US feed](https://itunes.apple.com/us/rss/customerreviews/page=2/id=1447013504/sortby=mosthelpful/json)). MakeMusic teachers report the same on its help forum, which I could read only through a search summary ([post](https://help.makemusic.com/hc/en-us/community/posts/360033764313/comments/360008483114)). *Do first: refuse a verdict when there is too little material, and record 10 minutes of real flute as a permanent test case.*

**B. Not losing progress.** WebKit deletes IndexedDB and other script storage after 7 days of Safari use without visiting the site. Home-screen apps are exempt and their storage is separate from Safari's ([WebKit, tracking prevention](https://webkit.org/tracking-prevention/)). A holiday can therefore wipe months of practice.
- Call `navigator.storage.persist()` after the first session. WebKit grants it on heuristics such as being a home-screen app ([WebKit storage policy](https://webkit.org/blog/14403/updates-to-storage-policy/)).
- Show iOS users how to install: Share, then Add to Home Screen. iOS has no `beforeinstallprompt` ([firt.dev](https://firt.dev/notes/pwa-ios/)), so today's "Instalar la app" button never appears there.
- Warn that a newly installed iOS app starts empty, and offer "save a copy, then recover it". Include own pieces and settings in the copy.

## 4. What the evidence says

- **How one practises beats how long.** 17 advanced pianists learnt a hard three-bar passage. Next-day quality had no significant relation to minutes or number of repetitions. It did relate to the *share of correct* trials (r = -.51, and -.71 for complete trials; rank 1 is best) and to the number of wrong ones (r = .48) ([Duke, Simmons and Cash 2009](https://doi.org/10.1177/0022429408328851)). Small and correlational, but it argues directly against speeding up by lap count.
- **Alternate, do not grind.** 10 clarinettists practised in 12-minute blocks or in alternating 3-minute turns. Where raters saw a difference, alternating won, though raters varied ([Carter and Grahn 2016](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2016.01251/full)).
- **Come back tomorrow.** 60 musicians improved overnight on a short melody. Learning a second, similar one straight after seemed to inhibit the gain ([Allen 2013](https://doi.org/10.1177/0305735612463947)). A later study with strictly limited practice found no overnight gain ([2013](https://doi.org/10.1177/8755123313502350)).
- **Hearing oneself: promising, not proven.** 25 piano students rated their second performance higher after hearing the first; outside judges heard no significant change ([Nusseck et al. 2025](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2025.1568021/full)).
- **A drone does not measurably fix intonation.** 68 college wind players were no more in tune with it, but most *felt* they were ([Warnet et al. 2020](https://doi.org/10.1177/0022429420974389)). Offer it as pleasant company, promise nothing.
- **Live feedback can distract.** With 12 beginner violinists it helped some and hurt others ([Pardue and McPherson 2019](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.00627/full)). The app's rule of speaking only afterwards is right.
- **Practice matters, with limits.** It explained 21 % of the differences in music performance ([Macnamara et al. 2014](https://pubmed.ncbi.nlm.nih.gov/24986855/)).

**What flute teachers ask for.** Roderick Seed lists a body and lip warm-up, a simple melody, tone, then sequences and scales, each with one thing to listen for. He says 30 mindful minutes are worth a lot and that plain long tones need variation: crescendo and diminuendo, added notes, octaves ([Just Flutes](https://www.justflutes.com/blog/what-should-i-be-practising/)). Spanish conservatories ask for scales with their relative minors and arpeggios in several articulations, plus chromatic scales, breathing and memory (Ciudad Real syllabus, `.tools/syllabi/ciudadreal.txt`).

## 5. What the others offer, and what their users say

| App (US App Store rating) | Offers | Users praise | Users miss or hate |
|---|---|---|---|
| [Tomplay](https://apps.apple.com/us/app/tomplay-sheet-music/id1054809074) (4.7) | Recorded bands, loop, recording, notes on the score, printing, pedal, fingering chart for flute | Slowing down, looping, muting their part | Price and trial charges, [printing hard to find, controls that stop the music, recordings that are hard to share](https://itunes.apple.com/es/rss/customerreviews/page=1/id=1054809074/sortby=mosthelpful/json) |
| [Metronaut](https://apps.apple.com/us/app/metronaut-sheet-music/id1202148484) (4.4) | Band that follows the player, note feedback, audio or video take in sync with the score, teacher assignments | Playing with a band, slow tempo, printing | [Trial charges, a metronome that lags, melodies adapted instead of the real part](https://itunes.apple.com/us/rss/customerreviews/id=1202148484/sortBy=mostRecent/json) |
| [tonestro flute](https://apps.apple.com/us/app/id1447013504) (4.3) | Lessons with live pitch and rhythm marks | Good for beginners and returners | Right notes marked wrong, nearly everything paid |
| [Modacity](https://apps.apple.com/us/app/modacity-pro-music-practice/id1351617981) (4.3) | Practice plan, recording, metronome with drone | "My practice is now much more focused" | [Old recordings and lists locked behind a subscription](https://itunes.apple.com/gb/rss/customerreviews/id=1351617981/sortBy=mostRecent/json) |
| [TonalEnergy](https://apps.apple.com/us/app/tonalenergy-tuner-metronome/id497716362) (4.8) | Tuner, drones, analysis, recording | Accuracy, all in one place | Not studied in depth |
| [forScore](https://apps.apple.com/us/app/forscore/id363738376) (4.8) | PDF reader, writing on the score, pedal | Replaces paper | iPad and Mac only, no band of its own |

Yousician and Practice+ were not studied: I found nothing about them specific to the flute. Forums are thinly covered: searches returned no Reddit threads.
**The gap this app can fill:** real flute works, a verdict that prefers silence to a false accusation, everything free and kept on the device.

## 6. Ranking

Cost: S = one or two files, M = a new module and a screen, L = several modules and new tests. "Ear" means repair A.

| # | Feature | Value to the student | Cost | Risk | Depends on |
|---|---|---|---|---|---|
| 0 | Repairs A and B | Everything rests on them | S + M | Low; A needs a real flute | Ten minutes with a real flute |
| 1 | **Passages that resist**: list, clean-lap ladder, back tomorrow | Very high, best evidence | M | A false mistake sends one to practise what is fine | Ear; without it, the player's own rating |
| 2 | **Record with the band and listen back** | Very high: a flautist cannot judge while blowing | M | iOS sound while the microphone is open; memory | Nothing |
| 3 | **Warm-ups made on the device** | Very high, used daily, weighs nothing | M | Notation errors in rare keys | Nothing |
| 4 | **Fingerings from a tapped note** | High: third octave, B flat choices, trills | S, M with trills | A wrong fingering teaches a wrong habit | A flautist checks the table |
| 5 | **Today's plan** by minutes | High: removes "what do I do now?" | M | Becoming a nag | 1 and 3 |
| 6 | Intonation report by note ("your C♯5: 14 cents high in 43 notes") | High for intermediate | S-M | Vibrato and leaking speaker; needs many notes | Ear |
| 7 | Breath and reminder marks, fixed to a note | High: breaths are the first thing a teacher writes | M | Crowding the score | Nothing |
| 8 | Teacher link: piece, bars, speed | Medium-high with a teacher | S | Ids that vanish with the new catalogue | Catalogue settled |
| 9 | Memory mode: hide more bars each time | Medium: syllabi ask for memory | S | Low | Nothing |
| 10 | Passage variants: dotted, reversed, in groups | Medium, classic teacher advice | M | Notation | 3 |
| 11 | Printing | Medium, asked for in reviews | S-M | Uncertain in installed iOS apps | Nothing |
| 12 | Pedal: explain it, add "repeat this line" | Low-medium, tiny cost | S | None | Nothing |

**Suggested building order:** 0B, 4, 2, 0A, 3, 1, 5, 6. Fingerings and recording come early because they do not need the ear. Long-tone analysis is part of 3 and 6, not a feature of its own.

## 7. Designs for the top five

**1. Passages that resist.** Stop calling repetition a difficulty: `heat` keeps counting for statistics, and a new optional `spots` in `PieceState` holds `{ from, to, rate, clean, days, due }`. Being an optional field, it needs no database upgrade and travels in the backup. A spot is born from notes judged wrong or missing (never "doubt") in two different takes, from pausing at the same bar three times, or from "Guardar este trozo" on a loop. Neighbouring bars merge into 2-4 bars. In the loop, `rateOf()` rises 5 % only after a clean lap and drops 5 % after two bad ones. With the microphone on, the worker judges each finished lap from `engine.log`, so the change arrives one lap later. With it off, the present ramp stays and the player answers "¿Limpia?" on stopping. A spot comes back the next day and retires after being clean at full speed on three different days (my choice, not a research figure). `Piece.vue` shows up to three spots in place of today's single button; "Se resisten" in `Progress.vue` lists those due.

**2. Record and listen back.** *Built, without the band and without saving: see “Listening back” in `docs/architecture.md`.* Extend `ear.worker.ts` to keep a second copy of the microphone at 24 kHz, 16 bits: 2.9 MB a minute, 14 MB for five minutes. This is better than `MediaRecorder` because it stays aligned to the sample with what the app played. "Escucharme" appears on the paused stand and in `Results.vue`. `Engine` gets a third track that plays the take unstretched while the band repeats the same passes from `log`, so cursor and score follow for free. If the speaker leaked into the microphone (`report.leak`), mute the band in the replay, since it is already in the take. With headphones, mix both and offer a "tú / banda" slider. `judge()` works out the headphone delay (`D`) but returns 0 in that case, so it must be exposed. Show the pencil marks only *after* listening, so that the ear works first. Takes live in memory until "Guardar esta toma". That needs a `takes` store (database version 2), three per piece, shareable as a file and left out of the backup.

**3. Warm-ups made on the device.** A pure module `core/drills.ts` turns `{ kind, key, octaves, articulation, bpm }` into a MusicXML string plus the `solo` list. The card is marked `made`, with one branch each in `pieceInfo()` and `pieceFiles()`, next to `imported`. `TimeMap.steady` and `alone: true` do the rest: speed, loops, metronome, guide flute and verdict all work unchanged. Kinds: long tones (single, swelling, by semitones as in Moyse), major scales, both minors, chromatic, arpeggios, dominant sevenths, thirds; five articulations; range C4-A6 by level. Write our own patterns rather than copying a method. ABRSM's speed table gives sensible starting tempos (63 to 84 for grades 3 to 5, note values in the [syllabus](https://www.abrsm.org/)). An optional tonic-and-fifth drone joins as `backing` through `engine.join()`. Long tones reuse `pitch()` to say length in seconds, drift from start to end, and steadiness. Tests must draw every key and pattern in Verovio, with the same rules as `bt.check`. One screen, three choices, and a "Sorpréndeme" button that picks the key least practised.

**4. Fingerings from a tapped note.** Tapping a paused score already picks a bar. Let the same tap also find the nearest notehead in `pts`, take its pitch from `info.solo`, and show a small card above the controls: name, drawing, and alternatives with one line on when to use them. No new gesture and no hidden one. `core/fingers.ts` is a plain table (pitch to keys) and `ui/Fingering.vue` draws one SVG of our own from it. No piece in the catalogue goes below C4 or above A6, so 34 notes cover everything; 45 of 296 pieces reach D6 or higher. Trills: 138 in 23 pieces, on 23 different written notes, so that table is small too. Where a note has a trill sign, show the trill fingering first. Show the card only for the flute, also in children's mode. See section 8 for the data.

**5. Today's plan.** The library opens with "¿Cuánto tiempo tienes?": 15, 30 or 45 minutes. A pure `core/plan.ts` fills it: about a fifth tone, a quarter scales, a third due passages and the current study or piece, and the rest playing something already known, for pleasure. Those shares are my proposal, following the teachers' usual order. Due passages rotate in turns of about 3 minutes instead of one long block. The plan is a short list whose items open the stand as they are, moving on through the existing `route.suite` and `flowing` mechanism. Any item can be swapped or skipped, and the day's list is kept in `kv`. If the player does something else, the plan says nothing. It ends with one sentence about what improved, never with a broken streak. Children's mode does not get it.

## 8. Where fingering data can come from

| Source | Licence | Verdict |
|---|---|---|
| [MuseScore "Fingering Diagram" plugin](https://github.com/eduardomourar/fingering-diagram) | GPL-3.0 | **Best base.** B3 to A7; fits this app's GPL-3.0. From C4 to A6 it agrees with the MIT table below in every note but D6 (and the coupled foot key of C4), and there this one is right |
| [sheet-to-flute-fingering](https://github.com/GustavoSanches55/sheet-to-flute-fingering) | MIT | Readable table, but **its D6 is wrong**: it gives T 1 2, the fingering of A5. The plugin and the Woodwind Fingering Guide give T 2 3 |
| [LilyPond woodwind diagrams](https://lilypond.org/doc/v2.24/Documentation/notation/woodwind-diagrams) | GPL-3.0 or later | Key shapes for the drawing; no table of notes |
| [Woodwind Fingering Guide](https://www.wfg.woodwind.org/) | Redistribution forbidden | Richest for alternates and trills. **Consult, never copy** |
| [Wikibooks](https://en.wikibooks.org/wiki/Flute/Fingering_Chart) | CC BY-SA | A second check |

I found no openly licensed table of *trills*. Write it by hand, compare with two books and have a flautist play each one. The D6 error shows why one source is never enough.

## 9. Browser support

Versions from [MDN's compatibility data](https://github.com/mdn/browser-compat-data), December 2026.

| Need | Android Chrome | iPadOS / iOS Safari | Desktop |
|---|---|---|---|
| Microphone, AudioWorklet | Yes (53, 66) | Yes (11, 14.1) | Yes |
| `MediaRecorder` | Yes (47) | Yes (14) | Yes |
| Band sound while the microphone is open | Test on the tablet | **Weak point.** Volume drops, [open since 2022 and seen on 26.4](https://bugs.webkit.org/show_bug.cgi?id=236219). [Crackling on iOS 27.0](https://bugs.webkit.org/show_bug.cgi?id=326286) only with echo cancellation, which this app turns off; reported gone in 27.2 | Fine |
| Screen kept on | 84 | 16.4; in installed apps only from 18.4 | Chrome 84, Safari 16.4, Firefox 126 |
| `storage.persist()` | 55 | 15.2 | Yes |
| Share a file | 75 | 14 | Chrome 128, Safari 14; else download |
| Bluetooth pedal as keyboard | Yes | Yes, though arrow keys may move the focus instead ([Musicnotes](https://help.musicnotes.com/hc/en-us/articles/205183375-Hands-Free-PageTurn-Support)); prefer Page Up/Down | Yes |
| `window.print()` | Yes | In Safari yes; installed app unconfirmed ([old report of failure](https://developer.apple.com/forums/thread/22911)) | Yes |
| Links that open the installed app | Usually | **No**: they open Safari, with separate storage | Varies |
| Web MIDI, Web Bluetooth, vibration | Yes | No | Chrome only |

A link opened on an iPad will therefore not see the student's own progress. It still works for its main purpose: this piece, bars 12-19, at 70 %. Use `#/p/<id>?b=12-19&v=70` (GitHub Pages has no server routes), say so kindly when a piece no longer exists, and count bars as the app does, with repeats written out.

## 10. What not to build

- **A band that follows the player.** Not to be confused with *the score follows the player* (“Follow me”), which is built: there the app makes no sound at all, only the mark and the page move, and so nothing of what is said here applies to it (`docs/architecture.md`). What stays out is the accompaniment. Metronaut's comes from years of [IRCAM research](https://apps.apple.com/us/app/metronaut-sheet-music/id1202148484). Ours would hear its own speaker and break the single clock. A count-in and good slow speeds give most of the benefit.
- **Live red and green notes.** They distract, invite chasing the screen, and need the certainty the ear lacks. Keep speaking after the music stops.
- **Tone-quality scores or an "AI teacher".** A phone microphone in a living room cannot tell a good tone fairly. Report facts (steadiness, length, cents), never a mark for beauty.
- **Streaks, leagues, points for minutes.** They reward time, which is what the evidence says does not predict improvement. Stars in children's mode are enough.
- **Freehand drawing on the score.** Lines reflow when zoomed or turned, so ink would land on the wrong notes. Marks fixed to a note (row 7) survive.
- **PDF import or reading photographed scores.** forScore does the first, and the second makes errors only an expert notices. MusicXML import already exists.
- **Posture or embouchure by camera.** Costly, unreliable, and the harm of bad advice is real.
- **Accounts, cloud, feed, sharing inside the app.** A file and a link cover teacher and second device without anybody's data.
- **A practice diary to fill in.** Sessions are already recorded. Nobody writes with a flute in their hands.

## 11. What I could not confirm

- Nothing here was tried on a real tablet: iOS volume with the microphone open and printing from an installed app need five minutes each on a device.
- The practice studies are small, and none used flautists.
- The full papers by Duke, Allen and Warnet are behind a paywall: I read their abstracts. The Musicnotes pedal note comes from a search summary.
- Reviews come from public App Store feeds, which were empty for some countries. They show recurring complaints, not proportions.
- How Android treats playback while the microphone is open is not documented clearly anywhere I found.
