# Repertoire for BackingTrainer: free flute music worth adding

Research of 2026-12-26. Nothing in the repository was changed.

## How to read this

**Status of each find**

| Mark | Meaning |
|---|---|
| **SEEN** | File downloaded; at least one page of music looked at, or the LilyPond source read. Usually 1-3 pages, not the whole file. |
| **PARSED** | Digital score read by a script: bars, metres, keys, range, parts. Nobody looked at the notes. |
| **LISTED** | Only the catalogue entry was seen. |

**What was not done, for any find**

- No note-by-note comparison with an edition, no build, no listening.
- One OMR trial finished (find 6). Two more were cut off at 105 s with three running at once, so they say nothing about those scans.
- **Levels (1-6) are my estimate** from the pages or the range, helped by the syllabi in `.tools/syllabi`. They are not official grades.

**Death years.** `*` = seen in this research (Wikidata or the library record). The others are from general knowledge; confirm them before publishing.

**Licences**

- "PDM" = the library marks the scan with the Public Domain Mark.
- PDMX licences are what the uploader declared, no more.
- CC BY-SA files need credit and the same licence on the engraved score.

**PDMX bar counts.** When a file has two staves, the parser often counts every bar twice. Counts marked "real" are already corrected.

**Base addresses**

- archive.org: `https://archive.org/details/ID`; the PDF is at `https://archive.org/download/ID/…`
- Mutopia: `https://www.mutopiaproject.org/ftp/` + path
- PDMX: local, `.tools/px/Qm<id>…json`

---

## 1. The 40 best finds, ranked

### Top tier: right level, notes within reach

**1. Telemann (d. 1767), 12 Fantasias for solo flute: the nine we lack** · level 4-6 · solo
- **Why:** the core of the solo repertoire. The catalogue has only nos 2, 6 and 8.
- **Notes:** https://github.com/lluritu/scores/tree/HEAD/Telemann_fantasias (`f1.ly` … `f12.ly`) · LilyPond · CC BY-SA 4.0
- **SEEN:** nos 1, 3, 5, 10 and 12 downloaded; no. 1 read (A major, Vivace / Adagio-Allegro / Allegro 3/8, trills marked). Clean, simple source.
- **Work:** low. `bt/ly.py`, split by movement, compare with an old source. No recording needed.

**2. Andersen (d. 1909), 18 Studies op. 41: the 14 we lack** · level 4-5 · solo
- **Why:** the best musical studies at this level; nos 1, 3, 4 and 8 are already in.
- **Notes:** archive.org `imslp-etudes-for-flute-op41-andersen-joachim` · scan of an old edition
- **LISTED** here; the scan is already known to the project from the first four.
- **Work:** medium, the usual hand copy plus Audiveris.

**3. Devienne (d. 1803), duets from the *Nouvelle méthode*** · level 2-4 · 2 flutes · **DONE**, all eighteen (`devienne-duos-1` … `-6`)
- **What was found while making them:** the method has eighteen; the four that are not labelled are `bN5Hoq` (no. 5), `SDNWgL` (6), `ZhSTSM` (11) and `RWN7ie` (15). The files have some wrong notes and broken bars and miss many slurs: slurs, trills and small notes come from the German edition in the Bavarian State Library (`bsb12040696`), against which every bar was compared.
- **Why:** short classical duets written for teaching, in ten keys. Exactly the missing middle step.
- **Notes:** PDMX, labelled as from the method: `SDVriX` `YA8RGX` `UGxoTw` `cC6tKK` `b1BseT` `Sa967v` `ahyKs1` `eTBRES` `QNkHiL` `NaT9yV` `c5zLQY` `e2MeMW` `dEZuYw` `a8Q4Gt`. Also `S8wqWh` (Allegro) and `XL75tV` (Duet in G, several movements).
- **Licence:** declared free by the uploader.
- **PARSED:** the 14 labelled ones have 16-36 real bars, two separate parts, range D4-E6. Some have articulation, others almost none.
- **Work:** low. Tempi are missing (all say 120) and must be set. Compare with a scan of the method.

**4. Andersen (d. 1909), 8 Performance pieces op. 55** · level 4-5 · flute and piano
- **Why:** Elegy, Waltz, Notturno, The Mill, Legend, Scherzino, Album leaf, Tarantella. Short character pieces with the composer's own piano part.
- **Notes:** archive.org `imslp-performance-pieces-for-flute-and-piano-op55-andersen-joachim` · 8 PDFs · Zimmermann, Leipzig
- **SEEN:** no. 1 (4 pp.): sharp black-and-white print, score with flute line. Nos 2-8 LISTED.
- **Work:** medium-high; the piano part must be copied too.

**5. Köhler (d. 1907\*), 6 Easy fantasies on German folk songs op. 63** · level 3-4 · flute and piano
- **Why:** singable tunes with light variation and a real accompaniment.
- **Notes:** archive.org, no. 1 `b10274339`, no. 2 `b10274340`, no. 3 `b10274352`, no. 4 `b10306158`, no. 5 `b10274637`, no. 6 `b10274625` · score and separate part · no. 1 is PDM, Zimmermann 1893
- **SEEN:** no. 1 (6 pp.): excellent print, moderate piano part. Nos 2-6 LISTED.
- **Work:** medium.

**6. Soussmann (d. 1848\*) / Popp (d. 1903\*), Complete Method, part 2: easy duets and progressive studies** · level 2-4 · 2 flutes and solo
- **Why:** a graded course of duets with metronome marks, in score.
- **Notes:** archive.org `completemethodfo02sous` · 52 pp. · C. Fischer, 1906
- **SEEN:** printed p. 56 (Allegretto in G, two flutes, half note = 84). Very clean.
- **OMR trial:** Audiveris read this page: 25 bars, 19 of them with the right length in the first voice (one of the other six is the pickup). It put both flutes in one part and some high repeated notes look wrong. Useful for comparing, not for copying blindly.
- **Work:** low-medium per duet.

**7. Donizetti (d. 1848), Sonata in C minor** · level 4-5 · flute and piano
- **Why:** an operatic Largo and Allegro, and it is in a Spanish conservatory syllabus we hold.
- **Notes:** archive.org `imslp-sonata-in-c-major-donizetti-gaetano` · 17 pp., modern typeset by F. Smelzo
- **Licence:** the page itself says "public domain"; IMSLP says CC BY 3.0. Credit the typesetter to satisfy both.
- **SEEN:** p. 2, perfect vector print, original piano part.
- **Work:** medium. Compare with the autograph listed on IMSLP.

**8. Reichert (d. 1880), 7 Daily exercises op. 5** · level 4-6, adjustable by speed · solo
- **Why:** a standard daily routine through all keys. It suits our speed control and loops perfectly.
- **Notes:** archive.org `7exercicesjourna00reic` · 24 pp. · Schott
- **SEEN:** no. 2, a two-bar arpeggio pattern carried through the keys, with metronome range 120-152.
- **Work:** low. Regular patterns can be generated from the first line and checked against the page. Mind the 8va lines.

**9. Kummer (d. 1870), 3 Easy duets op. 20** · level 2-3 · 2 flutes
- **Why:** three-movement duets for near beginners.
- **Notes:** archive.org `imslp-easy-flute-duets-op20-kummer-kaspar` · two part books, 8 pp. each
- **SEEN:** flute 2, no. 1 (Andante con moto, Poco adagio, Allegretto). Readable, slightly worn. Flute 1 LISTED.
- **Caution:** a later Costallat reprint. Leave out its fingering letters (B, C) and breath marks.
- **Work:** low.

**10. Andersen (d. 1909), Solo for young flautists op. 47** · level 3-4 · flute and piano
- **Why:** a theme with variations written for students.
- **Notes:** archive.org `imslp-fr-junge-fltenspieler-op47-andersen-joachim` · 7 pp. · Zimmermann, 1894
- **SEEN:** cover and p. 3. Very clean, simple piano.
- **Work:** medium; one of the easiest piano parts here.

**11. Popp (d. 1903\*), First flute lessons op. 387** · level 1-2 · solo
- **Why:** fills the bottom of the ladder with real exercises.
- **Notes:** archive.org `ersterflotenunte00popp` · 66 pp. · 1887
- **SEEN:** a page of octave and slur exercises, extremely clean.
- **Work:** low per item, but someone must choose the musical ones.

**12. Telemann (d. 1767), Canonic sonatas nos 1 and 2** · level 4 · 2 flutes · **DONE**, all six (`telemann-canon-1` … `-6`), copied from the edition of 1738 on archive.org (`imslp-canons-mlodieux-twv-40118-123-telemann-georg-philipp`) and not from Mutopia
- **Why:** both players read the same line a bar or so apart. It is great fun and an ideal use of "the app plays the other voice".
- **Notes:** Mutopia `TelemannGP/TelemannGP-canons-sonate1/` and `…sonate2/` · LilyPond · Public Domain. Second copy of no. 1: PDMX `TciNWY` (153 bars).
- **SEEN:** no. 1 (6/4, 2/4, 2/4), three movements; no. 2 (4/4, 3/4, 3/8).
- **Caution:** Mutopia's version is set for viola and the PDMX one for alto recorder. Return both to the flute key and octave.
- **Work:** low.

**13. Handel (d. 1759), Sonata in G minor HWV 360** · level 3-4 · flute and bass
- **Notes:** Mutopia `HandelGF/HWV360/Sonata/Sonata-lys.zip` · LilyPond · CC BY-SA 3.0 (stated in the file)
- **SEEN:** the archive holds Larghetto, Andante, Adagio and Presto, each with separate flute and bass files.
- **Work:** low-medium: `bt/sonatas.py`, same route as HWV 365. Written for recorder.

**14. Telemann (d. 1767), Sonata in B minor TWV 41:h4** · level 4-5 · flute and bass
- **Notes:** https://github.com/lluritu/scores/tree/HEAD/Telemann_Flute_Sonata_TWV41_h4 · LilyPond · CC BY-SA 4.0
- **SEEN:** Cantabile read, flute and bass, no keyboard realisation. Files for four movements.
- **Work:** low-medium: `bt/sonatas.py`, chords by hand.

**15. Handel (d. 1759), Sonata in F HWV 369** · level 3-4 · flute and bass
- **Notes:** already in `.tools/mutopia`. A MusicXML copy exists in https://github.com/eduardomourar/music-scores-musicxml (CC BY-SA 4.0).
- **LISTED** here.
- **Work:** low-medium. Written for recorder.

### Second tier: excellent, but harder or more work

**16. J. S. Bach (d. 1750), Sonata for two flutes and bass BWV 1039** · level 5
- PDMX `WX8aoJ`, declared free. **PARSED:** 304 bars, 4 movements, separate parts for both flutes and gamba. The cleanest Bach file found.
- **Work:** medium. Our own keyboard, or none; compare with the old Bach edition.

**17. J. S. Bach (d. 1750), Sonata in E BWV 1035** · level 5
- PDMX `ex72PQ`. **PARSED:** 379 bars (repeats probably written out), 4 movements.
- **Caution:** flute and keyboard are merged in one harp track, and the keyboard is probably a modern realisation. Extract flute and bass only.
- **Work:** medium-high.

**18. J. S. Bach (attributed), Sonata in E flat BWV 1031** · level 4-5
- The famous Siciliana, inside the complete work. PDMX `SFEDKv`. **PARSED:** 247 bars, 3 movements, two tracks. The keyboard part is original here, not a realisation.
- **Work:** medium.

**19. J. S. Bach (d. 1750), Sonata in E minor BWV 1034** · level 5
- PDMX `bWzRQc`. **PARSED:** 332 bars, 4 movements. Same caution as no. 17.

**20. Godard (d. 1895\*), Suite de trois morceaux op. 116** · level 5 (Idylle about 4)
- Listed in several syllabi we hold. No. 3, Valse: archive.org `b10273074`, score 11 pp. and part, PDM. **SEEN:** very clean.
- Nos 1-2: IMSLP lists the Durand print of 1889, and for no. 1 a MusicXML by J. Lee (CC BY-SA). **LISTED.**
- **Work:** high; complete only with the IMSLP files, which a person must download.

**21. Gaubert (d. 1941), Sur l'eau** · level 4-5 · flute and piano
- archive.org `surleaupourfltea00gaub` · Lemoine, 1910 · 24 pp. in the PDF. **SEEN:** one page; good print, fading at one edge.
- **Work:** high (key changes, rich piano).

**22. Köhler (d. 1907\*), 6 Salon pieces op. 60** · level 4-5 · flute and piano
- archive.org `b10274200` (Romance), `b10274212` (Gavotte), `b10274224`, `b10274236`, `b10274248`, `b1027425x` (Dance of the marionettes). No. 1 is PDM, 1892.
- **SEEN:** no. 1 (6 pp.), clean. Others **LISTED.** **Work:** medium-high.

**23. Terschak (d. 1901\*), 3 Duos on English, Scottish and Irish songs op. 166** · level 3-4 · flute and piano
- archive.org `b10276889` (Rose), `b10276890` (Thistle), `b10276907` (Shamrock). No. 1 is PDM.
- **SEEN:** no. 1 (15 pp.), clear print, repetitive and easy piano. **Work:** medium.

**24. Kummer (d. 1870), 3 Easy and instructive duets op. 74** · level 3 · 2 flutes
- archive.org `imslp-easy-and-instructive-flute-duets-op74-kummer-kaspar`. **SEEN:** flute 1, no. 1; readable, worn. Flute 2 **LISTED.** Same caution as no. 9.

**25. Chaminade (d. 1944\*), Concertino op. 107** · level 6 · flute and piano
- archive.org `b10273712` · Enoch, 1902 · score 12 pp. and part 4 pp. · PDM. **SEEN:** very clean, a few pencil marks.
- The most famous romantic flute solo. **Work:** high.

**26. Gaubert (d. 1941), Nocturne et allegro scherzando** · level 6
- archive.org `b10273694` · Enoch, about 1906. **SEEN:** part, very clean. **Work:** high.

**27. Mouquet (d. 1946\*), La flûte de Pan op. 15** · level 6
- **Free only from 1 January 2027.** archive.org `b10273700` · Lemoine, 1904. **SEEN:** part (10 pp.), very clean. **Work:** very high.

**28. C. P. E. Bach (d. 1788), Sonata in A minor Wq 132** · level 5 · solo
- Mutopia `BachCPE/Wq132/` · LilyPond · CC BY-SA 2.5 · from the Giedde manuscript. **SEEN:** 3 movements, about 363 bars. **Work:** low; no accompaniment.

**29. J. S. Bach (d. 1750), Sonata in B minor BWV 1030** · level 6
- Mutopia `BachJS/BWV1030/bwv1030/bwv1030-lys.zip` · Public Domain. **SEEN:** flute and Bach's own harpsichord part for all 3 movements. **Work:** medium.

**30. Debussy (d. 1918), Syrinx** · level 6 · solo
- PDMX `TijWbu`. **PARSED:** 35 bars, range C4-E flat 6. First printed in 1927. **Work:** low, but every rhythm must be checked against that edition.

**31. Berbiguier (d. 1838), 18 Exercises in all keys** · level 5 · solo
- archive.org `dixhuitexercices00berb` · Breitkopf, 1818 · 24 pp. **SEEN:** clear engraving on grey paper. **Work:** medium.

**32. Boehm (d. 1881), 24 Studies op. 37** · level 5-6 · solo
- archive.org `twentyfourstudie37bhmt` · C. Fischer, 1903 · 40 pp. **SEEN:** very clean. **Work:** medium.

**33. Soussmann (d. 1848\*), Method, part 3: 24 grand studies** · level 5 · solo
- archive.org `completemethodfo03sous` · 60 pp. **SEEN:** no. 3 in G, with a warm-up scale and practice advice in English. Many small notes. **Work:** medium-high.

**34. Terschak (d. 1901\*), Daily studies op. 71** · level 5 · solo
- archive.org `imslp-studien-for-flute-op71-terschak-adolf` · 1867 · 35 pp. **SEEN:** no. 3 in G; readable, some broken staff lines. **Work:** medium.

**35. Köhler (d. 1907\*), Study op. 93 no. 20** · level 5 · 2 flutes
- PDMX `ShmJ2L`. **PARSED:** 82 bars in 3/8, A major, range C sharp 4-F sharp 6, well articulated. **Work:** low.

**36. Quantz (d. 1773), Allegro and Minuetto with variations** · level 4-5
- Mutopia `QuantzJJ/Allegro/` and `QuantzJJ/Minuetto/` · CC BY-SA 3.0 · from the Giedde manuscript. **SEEN:** Allegro in G read; the Minuetto is a theme with variations. **Work:** low.

**37. Handel (d. 1759), Nine German arias HWV 202-210** · level 3-4 · voice, flute, bass
- Mutopia `HandelGF/HWV202/NineGermanArias/` · CC BY-SA 3.0. **SEEN:** archive opened; voice, obbligato and figured bass, no modern realisation. The flute could take either line. **Work:** medium.

**38. Kuhlau (d. 1832), 3 Sonatas op. 83** · level 5-6 · flute and piano
- archive.org `imslp-flute-sonatas-op83-kuhlau-friedrich` · 1827 · 77 pp. **SEEN:** one page, readable but dense. **Work:** very high.

**39. Mozart (d. 1791), Sonata in C K. 14** · level 4 · flute and keyboard
- PDMX `YMwY5Q`. **PARSED:** about 320 real bars; Allegro, Allegro, Menuet; both parts complete. **Work:** medium; compare with the old Mozart edition.

**40. Boismortier (d. 1755), Sonatas for two flutes op. 13** · level 3-4 · 2 flutes
- archive.org `imslp-sonatas-for-2-flutes-op13-boismortier-joseph-bodin-de` · 26 pp. **SEEN:** original print in score, legible, French clef.
- **Caution:** the file name says "Op3"; settle the opus first. **Work:** medium; hand copy, OMR is unlikely to help.

**In reserve:** Marcello, Ciaccona op. 2 (Mutopia, about 321 bar marks) · Mozart, flute and harp concerto K. 299 (Mutopia, first movement orchestra only) · Popp, Erinnerung an Steinbach (PDMX `NwXytR`, 74 bars, flute and piano) · Giuliani op. 127, first movement, with guitar (Mutopia, CC BY 3.0) · Berbiguier op. 72 (see dead ends).

---

## 2. Proposed first batch of 12

Chosen for level, little work per piece, and variety. The first eight need no recording, so they cost almost no space.

| # | Add | Level | Why now |
|---|---|---|---|
| 1 | Devienne, 14 duets (done: the 18) | 2-4 | Digital, short, separate parts |
| 2 | Telemann, fantasias 1, 3, 5, 10, 12 | 4-6 | Digital; extends a set we already have |
| 3 | Andersen op. 41, next 5 studies | 4-5 | Proven scan and method |
| 4 | Reichert, exercises 1-3 | 4-6 | First daily routine; suits speed and loops |
| 5 | Kummer op. 20, duet 1 | 2-3 | Complete three-movement work for early players |
| 6 | Soussmann part 2, 4 duets | 2-4 | Graded, with metronome marks |
| 7 | Telemann, canonic sonata no. 1 (done: the six) | 4 | A new kind of play-along |
| 8 | C. P. E. Bach, Wq 132 | 5 | A major solo work, already digital |
| 9 | Handel HWV 360 | 3-4 | Same route as HWV 365 |
| 10 | Andersen op. 47 | 3-4 | Variations for students, easy piano |
| 11 | Köhler op. 63 no. 1 | 3-4 | Folk tunes with real piano |
| 12 | Donizetti, Sonata | 4-5 | Syllabus piece, perfect print |

**Order:** 1, 2 and 7 first, because the notes are already digital. Then 9. Items 10-12 depend on copying piano parts from print, so try one (op. 47) before promising the rest.

**Next batch:** BWV 1039, BWV 1031, Andersen op. 55, Terschak op. 166, Godard op. 116. Mouquet can be started in January 2027.

---

## 3. Collections worth mining

| Collection | Size | Licence | Worth |
|---|---|---|---|
| Gaylord Music Library, archive.org: `collection:gaylordmusiclibrary AND flute` | 190 items | PDM on all 5 records read | **Best for flute and piano.** About 35 Köhler, 25 Terschak, 11 Popp; score plus separate part, very clean |
| IMSLP mirror, archive.org: identifiers `imslp-*` | 371 with "flute" in the title | Mixed; old scans free, modern typesets vary | **Best for studies and duets.** Andersen nearly complete. Check every file: some are modern or incomplete |
| PDMX (on disk) | 254,077 scores | Declared CC0/PD by uploader | Duets and baroque. Expect transpositions, merged tracks and modern keyboard parts |
| Mutopia | About 50 works seen for flute; more for recorder, oboe, violin | PD, CC BY, CC BY-SA, stated per piece | Small but the cleanest digital notes. Repository: github.com/MutopiaProject/MutopiaProject |
| lluritu/scores | 12 fantasias and 1 sonata | CC BY-SA 4.0 | Take it all |
| Old methods on archive.org (BYU, UNC, Toronto) | About 10 found | Old editions | Soussmann 1-3, Popp op. 387, Berbiguier `nouvellemthodepo00berb`, Drouet `mthodepourlaflte00drou`, LoC 72 studies `loc-american-sheet-mus-2023809947-72-studies-for-the-boehm-flute` |
| Lichtenstein flute collection, archive.org `alfredlichtenstein_*` | 4 reels found, 816-1,327 images each | No licence field | Rare works on microfilm. PDFs of 180-305 MB, not opened. Only for a specific title |

**Not explored:** the Library of Congress and Digitale Sammlungen (Munich) allow access but were not searched. The Spanish national library gave no usable answer.

---

## 4. Dead ends

**Closed to programs. Do not retry**

- **IMSLP files:** robots.txt forbids them. Its API is fine for listings; use the archive.org mirror for files, or a person downloads them.
- **Gallica, Zenodo:** blocked. **UR Research (Sibley), wima.fr:** disallow everything.
- **8notes, musescore.com:** forbid automated use or download.
- **kern.humdrum.org:** down. **ccarh.org:** timed out. **SLUB, Stanford stacks:** certificate errors, not bypassed.

**Licence says no**

- **MuseData / CCARH on GitHub** (Vivaldi, Bach, Corelli): academic research only, no sound recording, no teaching materials. It has no Vivaldi op. 10 either.
- PDMX `VdPPN2` (Telemann TWV 41:a3, CC BY-NC), `b47tGc` (Hotteterre, © Peter Lim), `WufvPn` (Gluck Menuet, © Peter Corbey).
- Boismortier op. 7 on the mirror: only a modern typeset, © Les Éditions Outremontaises.
- Fauré, Morceau de concours on the mirror: Kamioka's non-commercial arrangement.
- Bélières (Chédeville) and Bolognani (Pergolesi): non-commercial; only for comparison.
- Gariboldi, 15 Études modernes: modern typeset, reportedly marked not for sale.
- `GuitarMusic/Trios` on GitHub: no licence.

**Traps**

- **Berbiguier op. 72, 36 easy duets:** the scan holds **only the first flute** (17 pages, checked to "Fine"). A second flute was not found. Usable at most as small solo pieces.
- Loeillet op. 2 no. 12 (Mutopia): comes from a 1911 edition; take only flute, violin and bass.
- PDMX Handel sonatas HWV 363b, 376, 378, 379: transposed for recorder, modern harpsichord.
- PDMX BWV 1033: transposed. BWV 1032: a reconstruction, and already in the catalogue.
- Gaubert, Romance on IMSLP: a 1951 print.

**Not free yet:** Moyse, Hüe, Hahn, Enescu, Jongen, Ibert; Gaubert's Sonatine (1937); Holst's Terzetto (published 1944).

**Searched and not found in digital form:** Gariboldi, Blavet, Taffanel, Reinecke's Undine and Fauré's Fantaisie in PDMX. Köhler op. 33 and Donjon's 8 studies are on IMSLP (old editions) but not on the mirror. Köhler op. 66, Stamitz op. 29 and the Taffanel-Gaubert method returned nothing, perhaps because of a wrong page title: that does not prove they are absent.
