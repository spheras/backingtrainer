# Searcher D: real accompaniment

Six rounds. The raw notes of every round are in `D/raw_notes.md`; page images in `D/old/`, drawn scores in `D/img/`.

**How far I looked**
- **SEEN**: I opened it and looked at the music. For the PDMX scores this means every part was measured (bars, gaps, range) and the ones marked "drawn" were also engraved and read, first bars only.
- **LISTED**: I only read the catalogue entry, the file names and the licence.
- **IMSLP is LISTED by necessity.** Its robots.txt forbids programs to fetch files. I read its catalogue through its own listing API, which is allowed. **A person has to click the download.** Licences below are copied from the entry of each file.
- **I have not listened to anything**: no recording and no sample. The owner's ear must decide.
- Levels are my estimate. Years marked (W) come from Wikidata, (I) from IMSLP, (P) from other pages; the rest is general knowledge and was not looked up.

## 1. The finds, ranked

### 1. Student concertos with a REAL pianist, free, without the soloist (LISTED)
Udo Kinast, piano, "Private Audio Studio Recording, 2025", **Creative Commons Zero 1.0**, mp3 by movement. The only set of its kind I found.

| Work | Accompaniment | Notes to read from |
|---|---|---|
| Seitz (1848-1918, P), Student concerto no. 5 in D, op. 22 | complete + 3 movements | **LilyPond source**, P. Büttgenbach 2018, CC BY-SA 4.0 |
| Seitz, Student concerto no. 4 in D, op. 15 | complete + 3 movements | old scans |
| Rieding (died 1916 or 1918, W), Concertino in G, op. 24 | 3 movements marked PLAYALONG, the third fast and slow | Bosworth 1904, scan |
| Portnoff (1875-1940, W), Concertino in D, op. 94 | complete + 3 movements | Heinrichshofen 1914, scan |

- Links: [op. 22](https://imslp.org/wiki/Student_Concerto_No.5,_Op.22_(Seitz,_Friedrich)) · [op. 15](https://imslp.org/wiki/Student_Concerto_No.4,_Op.15_(Seitz,_Friedrich)) · [Rieding](https://imslp.org/wiki/Violin_Concertino,_Op.24_(Rieding,_Oskar)) · [Portnoff](https://imslp.org/wiki/Violin_Concertino,_Op.94_(Portnoff,_Leo)). Level 2-4.
- Why: whole, tuneful works for students. Seitz 2 and 5 are in the Suzuki method.
- **Start with op. 22**: it has the pianist and the digital score.
- That a person plays is what the entry says (performer, studio, year); Rieding is credited "Piano (orchestral)", so it may have other sounds.
- Against: written for violin. Notes below D4 and double stops need changes; I could not measure how many. The pianist's tuning is unknown. A human tempo needs a map of seconds to quarters.

### 2. Gluck (1714-1787), Dance of the Blessed Spirits, with its strings
- **Digital, LISTED:** Rutger Hofman, score, parts and **LilyPond source**, CC BY-SA 3.0: [Orfeo at IMSLP](https://imslp.org/wiki/Orfeo_ed_Euridice,_Wq.30_(Gluck,_Christoph_Willibald)). Also his reduction for flute and piano (PDF).
- **Old full score, SEEN:** archive.org [orpheusoperindre00gluc](https://archive.org/details/orpheusoperindre00gluc), ed. A. Dörffel (1821-1905, W), Peters 5518. The flute solo ends on printed p. 79 (image n94). Every part, superb engraving. This is the full score of the vocal score that searcher A found.
- Level 3-4. Same page: "Che puro ciel" and "Che farò" by Michel Rondeau, MusicXML, CC BY 3.0. "Che puro ciel" has solo flute, oboe and cello over murmuring strings: SEEN in Dörffel, images n103-n105.

### 3. Quantz (1697-1773), concerto in C minor QV 5:38, everything digital (LISTED)
- [IMSLP](https://imslp.org/wiki/Flute_Concerto_in_C_minor,_QV_5:38_(Quantz,_Johann_Joachim)), Meg Noah 2025, **CC0**. MusicXML and MIDI of each movement, strings, **a written-out harpsichord part**, and a flute part **with ornaments and cadenzas written out**.
- Level 4-5. A teacher's edition for free: the plain part and the ornamented one side by side is an idea for the app in itself.

### 4. Rameau (1683-1764), Pièces de clavecin en concerts (SEEN)
- [github.com/nsceaux/nenuvar](https://github.com/nsceaux/nenuvar), folder `Rameau/Concerts/PiecesDeClavecinEnConcerts`, LilyPond, "Creative Commons Attribution-ShareAlike 4.0 License". Searcher C reports it too; my ground adds the parts and ranges.
- Rameau wrote the harpsichord out himself, so no modern realisation is needed. Parts: flute, violin, viol, harpsichord. Five concerts, 16 movements with flute.
- Inside the flute's range as they are: La Livri, La Boucon, L'Agaçante, the Menuets, La Timide, L'Indiscrète. The others go below D4 and need octave choices. Level 4-5.

### 5. Bach (1685-1750), Brandenburg 5, complete (SEEN, drawn)
- PDMX `TVCXiY`, declared CC0 or public domain: 586 bars, three movements, flute, violins, viola, cello, violone, full harpsichord.
- Compared with Mutopia's separate edition of movement 3: 91-97 % of the pitches agree in order, part by part. Movement 2 against another PDMX copy: 92-94 %.
- Level 5; the slow movement (flute, violin, harpsichord) level 4. The player sits inside an orchestra.
- Also **Brandenburg 2**, PD, [Mutopia](https://www.mutopiaproject.org), folder `brandenburg_2`, all movements, LilyPond; written for recorder.

### 6. Mozart (1756-1791), the concertos with orchestra
| Work | What there is | How far |
|---|---|---|
| Andante K. 315 | Mutopia `k315`, PD, orchestra in LilyPond | SEEN. Better source than a piano version for `mozart-andante` |
| K. 299, 1st mvt | PDMX `dy2m5F`, 265 bars, full orchestra; Mutopia, PD, agrees 89-99.7 % | SEEN |
| K. 299, all three | orchestra as MIDI, Jacopo Tore, CC BY 4.0 | LISTED |
| [K. 313](https://imslp.org/wiki/Flute_Concerto_in_G_major,_K.313/285c_(Mozart,_Wolfgang_Amadeus)) | score and parts, Paul Sarcich, PDF; MIDI, Tore. Both CC BY 4.0 | LISTED |
| [K. 314](https://imslp.org/wiki/Flute_Concerto_in_D_major,_K.314/285d_(Mozart,_Wolfgang_Amadeus)) | MIDI with and without flute, Tore, CC BY 4.0; cadenzas `.mscz`, Marutti after Gurtner, CC0 | LISTED |

Level 5-6 (K. 315: 4). These are the most wanted works of the whole instrument.

### 7. Saint-Saëns (1835-1921), Volière, with strings and two pianos (SEEN)
- archive.org [ybimslp01550](https://archive.org/details/ybimslp01550), Durand, whole Carnival, 76 images; Volière around printed pp. 28-30 (image n38 read). Second scan: [LeCarnavalDesAnimaux](https://archive.org/details/LeCarnavalDesAnimaux), marked public domain. Very clean and easy to copy. Level 6.
- The first scan is a 1957 printing: check that nothing editorial was added.

### 8. Flute and guitar
- **Giuliani (1781-1829, W), Serenade op. 127, 1st mvt**, Mutopia, LilyPond, CC BY 3.0. SEEN, 552 flute notes. Level 4.
- **Molino (1768-1847, W), op. 61**, PDMX `QxrNp9`, 115 bars. SEEN, drawn: a slow introduction in A minor over arpeggios, then a 3/4. Level 4. A gem.
- **Fauré (1845-1924), Pavane**, Mutopia, CC BY-SA 4.0, arr. Gabriel Hondet (to be credited). SEEN. Level 3-4.
- **Carulli (1770-1841, W), 6 Duos op. 109 and 3 Petits Duos op. 191**, archive.org [op. 109](https://archive.org/details/imslp-duos-for-guitar-and-flute-op109-carulli-ferdinando), [op. 191](https://archive.org/details/imslp-petits-duos-for-flute-and-guitar-op191-carulli-ferdinando). SEEN, one page of each: legible old parts, no score. Level 2-4.
- Paired with the new CC0 guitar samples (section 3), this is the cheapest way to a new sound.

### 9. Bach, "Ich folge dir gleichfalls" from the St John Passion (SEEN, drawn)
- PDMX `b14wFD`: 165 bars, flute, voice, viol and continuo already realised. In B flat, light and dancing. Level 4. A sister for `aus-liebe`.
- In the same family: "Zerfließe, mein Herze" `WCyoti` (128 bars, flute, oboe da caccia, voice).
- Sequenced by Edward J. Maurath, whose realisation it seems to be; PDMX declares it free.

### 10. Handel (1685-1759), trio sonata in F, HWV 389 (SEEN, drawn)
- PDMX `SAe6Ro`: flute, violin and cello, five movements, 255 written bars. The file is wrongly titled "C sharp minor" and wrongly signed "Mozart"; key and movements match HWV 389, not compared note by note. The continuo needs a realisation: ours. Level 4. The app plays the other two.

### More that deserves a place
| Work | Source, format | Licence | Level | Looked |
|---|---|---|---|---|
| Godard (d. 1895), Suite op. 116, in our next batch | [IMSLP](https://imslp.org/wiki/Suite_de_trois_morceaux,_Op.116_(Godard,_Benjamin)), **MusicXML**, J. Lee, corrected 2023 | CC BY-SA 4.0 | 5 | LISTED |
| Bishop (1787-1855, W), Lo! here the gentle lark, voice and flute | archive.org [b10009759](https://archive.org/details/b10009759), 1887 | Public Domain Mark | 5 | SEEN, very clean. Words by Shakespeare |
| C. P. E. Bach, concerto, Allegro with strings | PDMX `er9DaV`, 343 bars, dynamics and articulation | CC0/PD | 5 | SEEN, drawn |
| Quantz, concerto in G QV 5:174 | [IMSLP](https://imslp.org/wiki/Flute_Concerto_in_G_major,_QV_5:174_(Quantz,_Johann_Joachim)), E. Beltrami, PDF | CC0 | 5 | LISTED |
| Quantz, concerto in E minor QV 5:120 | [IMSLP](https://imslp.org/wiki/Flute_Concerto_in_E_minor,_QV_5:120_(Quantz,_Johann_Joachim)), R. Hofman, LilyPond | CC BY-SA 4.0 | 5 | LISTED |
| Frederick II, concerto no. 3 in C | IMSLP, R. Hofman, LilyPond | CC BY-SA 4.0 | 5 | LISTED |
| Frederick II, sonata in E minor SpiF 154 | IMSLP, R. Hofman, LilyPond, old realisation (Waldersee, d. 1906) | CC BY-SA 4.0 | 4 | LISTED |
| Vivaldi, La Notte RV 439 | IMSLP, M. Rondeau, MusicXML and MIDI | CC BY 3.0 | 4 | LISTED |
| Handel, 9 German arias | IMSLP, Rondeau, XML (at least HWV 207); M. Straeten, engraving files | CC BY 3.0 / BY-SA 3.0 | 3-4 | LISTED |
| Telemann, sonata in A minor TWV 41:a3 | IMSLP, Meg Noah, MusicXML | CC0 | 4 | LISTED. Better than the NC copy in repertoire.md |
| Bach, BWV 1039, two flutes and continuo | PDMX `WX8aoJ`, 304 bars | CC0/PD | 4-5 | SEEN |
| Mozart, clarinet concerto, Adagio, flute and harp | PDMX `fHWTXY`, 99 bars; with orchestra `bUn1kS` | CC0/PD | 3 | SEEN, first one drawn |
| Haydn, Serenade, flute and harp | PDMX `ZnDuwX`, 72 bars | CC0/PD | 3 | SEEN |
| Boismortier, Premier Balet de Village, flute, violin, guitar | Mutopia, LilyPond | CC BY-SA 4.0 | 3 | SEEN |
| Akimenko (1876-1945, I), L'improvisateur villageois | IMSLP, `.mscz` from the manuscript | CC BY 4.0 | ? | LISTED. Free in Spain since January 2026 |
| Zandonai (1883-1944, W), Il flauto notturno, piano reduction | IMSLP, V. Kuijken Barta 2025, PDF | CC0 | 5-6 | LISTED |

## 2. Other real accompaniments with a free licence (all at IMSLP, LISTED)
- **Luis Kolodin, piano, CC BY-SA 4.0**: **Schubert, Ständchen D. 889**, which is our `serenata-shakespeare`: the quickest test of a human accompaniment in the app (key and tempo to be checked). Also Durand, Ave Maria; Liszt, Ich liebe dich; Abreu (1880-1935), Tico-Tico.
- **Anthony St. Pierre, piano, CC BY-SA 4.0, about 110**: his own arrangements of folk songs and carols. The Salley Gardens (F and D flat), Huron Carol, Coventry Carol, Noël nouvelet, Sussex Carol, À la claire fontaine, Silent Night; and Holst (1874-1934), In the Bleak Midwinter. Level 1-3, good for beginners.
- **Elgar (1857-1934), The Wind at Dawn**, Micha Broekaert, piano, CC BY 4.0. Words by Alice Elgar (1848-1920).
- Fauré, Les Berceaux, AriaNmore, CC BY 3.0. Respighi (1879-1936), Nebbie, and Schubert, Ganymed: Suika, CC BY 4.0; neither entry says whether a person plays.
- Free but **computer-made**: Chaminade Concertino, orchestra and piano (CC0); Mozart K. 13, 14, 376 (Tore); Telemann 6 partitas and Brandenburg 2, 4, 5 (Rondeau); Vivaldi RV 48, 52, 84, 103, 108 and Chédeville, Il pastor fido (Dillon Upton).
- **Not usable**: Héctor Valls (freepianist.com), the largest set, CC BY-NC · Saint-Saëns, Romance op. 37 without flute, CC BY-NC · Strauss op. 27, accompaniment CC BY but Strauss died in 1949 · YouTube channels "Color is the Piano" (157 for flute, no licence found) and "Piano Accompaniment" (non-commercial).

## 3. Sampled instruments
| Instrument | What | Size | Licence |
|---|---|---|---|
| **Classical guitar** | [Meta Open Sound](https://github.com/facebookincubator/Meta-open-sound), nylon: 348 samples, 6 strings, 3 dynamics, SFZ that its authors tested with sfizz. December 2026 | 421 MB, or 16.5 MB OGG | CC0 |
| Steel guitar, upright piano, electric bass | same | 661, 751, 320 MB | CC0 |
| **Harpsichord** | VCSL: English, Flemish, French, Italian, one unknown, with release sounds | 82, 111, 88, 63, 151 MB | CC0 |
| Harp | VCSL concert and folk harp | 77, 83 MB | CC0 |
| Celtic harp | Etherealwinds Harp II CE, 256 sounds | 363 MB | CC BY 4.0 |
| **Solo cello** | sfzinstruments `bigcat.cello` | 129 MB | CC0 |
| **Double bass** | sfzinstruments `dsmolken.double-bass`; plucked, for jazz: `meatbass` | 259, 249 MB | CC0 |
| Violin, viola, cello, bass, accordion | TinySOL (IRCAM), every semitone | 1 GB | CC BY 4.0 |
| Spanish guitar, small | FreePats | 4.5 MB | CC0 |

- **Strings remain the weak point.** I found no free solo violin better than the VSCO 2 CE you use.
- **Muse Sounds** (free with MuseScore Studio) is probably the real jump in strings. Its site says the audio may be used under its EULA; only finished audio, not the samples. I could not read musehub.com, which blocks programs. **A person should read the EULA before relying on it.**
- No free SFZ of bodhrán, bouzouki or whistle. Pianobook has them in other formats, under its own terms, which I did not read.
- NC or ND, so no: Zell 1737 and Blanchet harpsichords.

## 4. Other play-along projects
| Project | Offers | Users miss |
|---|---|---|
| **Tomplay** | 100,000 arrangements, waits for you, 19.99 USD a month or 119.99 a year | own scores, free scores; complaints about billing and artificial sound |
| **Metronaut** | 20,000 titles; Listen, Sight-read (waits), Practice, Interpret (follows); **measures the Bluetooth delay by itself**; transposes; marks 0-100 | sync faults, subscription |
| **MyPianist** | 60 flute titles, follows the player | easier levels, more baroque |
| **Music Minus One, Dowani** | real musicians; Dowani at three tempos | dated format, few titles |
| **FluteBook** (Mac), **Flutetunes**, **Syrinx** | free; large folk collections, or five modern pieces | - |

**In nearly all of them:** Mozart K. 313, 314, 315 · Chaminade · Quantz QV 5:174 · Vivaldi, La Notte · BWV 1031 · Badinerie · Gluck · Fauré, Sicilienne and Fantaisie · Bizet, Menuet · Reinecke, Undine. All free of rights.

**What nobody gives, and this app could:** an orchestra or a guitar instead of a piano, easy levels with a good accompaniment, no subscription.

## 5. Collections worth mining
- **IMSLP by listing API**: 15,928 works with recordings and 5,124 entries of flute categories (some repeated) read, saved in `D/imslp_audio.jsonl`, `imslp_flute.jsonl`, `imslp_flute2.jsonl`. Free typesets by later editors: `D/fl_cc.txt`, `D/fl_cc2.txt`; with source files: `D/fl_eng.txt`.
  - Editors to follow: **Rutger Hofman** (LilyPond), **Meg Noah** (CC0, MusicXML), **Michel Rondeau** (XML).
  - PDF only, free: Devienne concertos 1 (CC0), 3, 6, 7, 11, 12 and quartets op. 2, 62, 66; Hoffmeister; Hasse op. 3; Fürstenau quartets (CC0); Saint-Georges, sonata for flute and harp (CC BY 4.0).
- **nsceaux/nenuvar**: also Couperin, Les Nations; Boismortier, suites for two musettes; Charpentier; operas by Rameau and Handel.
- **PDMX**: my lists of 214 scores with guitar, 15 with harp, 80 with orchestra, 78 with strings in `D/pd3.txt`.
- **archive.org `imslp-*`**: about 20 old editions for flute and guitar (Giuliani op. 53, 81, 85, 126, 136; Küffner; Fürstenau).

## 6. Dead ends
- archive.org recordings titled accompaniment, minus one or play along: 87, nearly all radio serials or NC.
- Musopen: no version without soloist found. ccMixter jazz: NC. No free jazz trio, Irish session or opera backing found.
- Performance datasets PianoCoRe, SUPRA, PCD-K: NC. Spheres and KRAISLER are not accompaniments for us.
- PDMX files titled "[Rec-Hch]" (Corelli, Vivaldi, Albinoni, Telemann): the realisation belongs to a named modern editor. Avoid. Damaged or unsuitable: `c69Hgx` (Badinerie), `dq89ru`, `TjCbfp`.
- RV 440 by Paul De Bra (MuseScore): an arrangement for accordions, Allegro only.
- Adam, Le toréador, `letoradoropr00adam`: vocal score, the flute is only cued.
- archive.org has the manuscript parts of QV 5:174, not a score.
- Closed to programs or unanswered: musehub.com, musescore.org, stretta-music, justuseapp, freepianist.com, Zenodo, Gallica. Wikimedia Commons was "too busy" for most queries.

## 7. Leads left
1. A person downloads from IMSLP: Seitz op. 22 (audio and LilyPond), Rieding, Portnoff, Gluck, QV 5:38, Godard, Kolodin's D. 889. About ten clicks.
2. Listen to: Kinast, Kolodin, two of St. Pierre; the Meta guitar; the VCSL harpsichords.
3. Commons again on another day: at least two accompaniments by Tarnowski (public domain).
4. Full scores still to find: Debussy, Faune; Saint-Saëns, Odelette and Romance op. 37; Handel, Sweet Bird; Adam's bravour variations. Bizet's Entr'acte: only arrangements found with source files.
5. Freesound and FMA were hardly searched.

## 8. Not checked
- No sound was heard. No IMSLP file was opened: that they are complete is what the entry says.
- PDMX licences are the ones its catalogue declares, not verified with each author.
- PDMX scores were measured whole, but read only in their first bars.
- The range of the violin concertos on the flute.

## Summary
1. **Seitz op. 15 and 22, Rieding op. 24, Portnoff op. 94**: a real pianist without soloist, CC0. Op. 22 also has a LilyPond score. For violin: range to be checked.
2. **Gluck, Dance of the Blessed Spirits** with strings: LilyPond, CC BY-SA, and a superb old full score.
3. **Quantz QV 5:38**: CC0 MusicXML with harpsichord, ornaments and cadenzas written out.
4. **Rameau, Pièces en concerts**: LilyPond; six movements fit the flute untouched.
5. **Brandenburg 5** complete, checked against a second edition.
6. **Mozart K. 315 and K. 299/1** with orchestra in our hands; K. 313 and 314 at IMSLP, CC BY.
7. **Saint-Saëns, Volière**: clean full score.
8. **Flute and guitar**: Giuliani op. 127, Molino op. 61, Fauré Pavane, Carulli.
9. **Bach, Ich folge dir gleichfalls**: flute, voice and continuo, realised.
10. **Handel, trio sonata HWV 389**: the app plays the other two.

Instruments: a new CC0 classical guitar made to work with sfizz, five CC0 harpsichords, a CC0 cello and basses. Strings are still the weak point.

What surprised me:
- Real accompaniments with a free licence almost do not exist. The biggest collection is non-commercial; the best free one is one pianist recording student concertos in 2025.
- One of the free ones is a song we already have (Schubert D. 889).
- Amateurs have typeset dozens of flute concertos under free licences.
- The paid apps offer mostly free-of-rights works, usually with piano. An orchestra or a guitar would set us apart.

Not done: nothing was listened to, and nothing at IMSLP was opened. A person must download those files.
