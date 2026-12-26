# Searcher C: scores a machine can already read (final report, 2026-12-26)

Twelve rounds: GitHub, GitLab, Hugging Face, Kaggle, OpenScore, Mutopia, IMSLP (through its API), PDMX by engraver and composer, engravers' own pages, folk databases, academic corpora.

**How to read it**
- **SEEN**: the file was opened by a program *and* I looked at a drawing of the notes (normally the first page of one or more movements, never every page). **PARSED**: opened, with bars, parts and range counted, nobody has looked at it. **LISTED**: catalogue entry only.
- "Bars add up" = my own readers counted every bar. They are not a proof-reader: a wrong note in a bar of the right length passes.
- **Nothing was compared with the original print**, and nothing was listened to.
- **Levels are my estimate** on our scale of 1 to 6.
- PDMX ids are the base name of the file in the local copy. The licence there (CC0 or public domain) is the uploader's own word.
- Dates marked (WD) were read in Wikidata; the rest come from the score itself, or are from memory and need a look before publishing.
- My working folder is `.tools/search/C/`: readers `lily.py`, `den.py` (Denemo), `ms2x.py` (MuseScore 3), each able to write MusicXML; drawings in `see/`.

---

## 1. Ranked finds

### 1. Robert Valentine (1671-1747, WD), Six sonatas op. 12 for transverse flute and bass (Rome, 1730)
Flute + figured bass · level 2-3 · **SEEN** (4 movements drawn, all 25 parsed)
- Notes: `https://www.denemo.org/~rshann/DenemoScores/valentine/Op12/Sonata1.denemo.gz` to `Sonata6.denemo.gz`. Denemo (plain XML).
- Licence: CC BY-SA 4.0, written on [IMSLP](https://imslp.org/wiki/6_Flute_Sonatas,_Op.12_(Valentine,_Robert)) for the same edition by the same editor (Richard Shann, 26-10-2024). The folder of sources itself states no licence: keep a note of the IMSLP page.
- Why: written for our instrument, always D4-D6, 25 short singing movements (1,142 bars). Nobody plays them, and they are exactly at the level of our student. The two parts have the same length everywhere.

### 2. Boismortier (1689-1755), Six sonatas for three flutes and bass, op. 34 (1731)
3 flutes + figured bass · level 3-4 · **SEEN** (no. 4)
- Notes: `https://noten.kuhnen-musik.de/01-Urtext/Boismortier/op_34/Boismortier_op.34_lilypond.zip`. LilyPond, German note names.
- Licence: CC BY-SA 3.0, in the files. The right hand of the harpsichord is by the engraver (Franz-Rudolf Kuhnen): it has the same licence, but we can leave it out and use `bt.continuo`.
- Why: the player takes one flute and two others answer. All six sonatas parsed, 24 movements: not one bar check fails and the four parts are always equal; flutes D4-D6. The engraver himself says it suits intermediate students.

### 3. Carillon book of Joannes de Gruijtters (1709-72), Antwerp, 1746
Treble + real bass · levels 1-3 · **SEEN** (3 pieces drawn; 186 of 198 parsed)
- Notes: PDMX, 186 ids with title, range and length in `.tools/search/C/gru.txt`. CC0. Transcribed by [Johan Van der Elst for violin and cello](https://musescore.com/user/69096/sets/5098942).
- Why: Couperin, Fiocco, De Fesch, Vivaldi, Handel, de Croes and anonymous dances, 16 to 151 bars, nearly all in D4-D6, one note at a time in both parts. The best mine for beginners that I found. Choose twenty, not all.

### 4. Anne Danican Philidor (1681-1728, WD), Sonata in D minor and suites, books 1 (1712) and 2 (1714)
Flute + figured bass · level 3-4 (suites 2-3) · **SEEN** (sonata, and suite 1 of book 2)
- Notes: `https://noten.kuhnen-musik.de/01-Urtext/a_danican-philidor/1.livre/lilypond.zip` and `.../a_danican-philidor/2.livre/A.Danican-Philidor_2.livre.zip`. LilyPond. CC BY-SA 3.0.
- Why: the sonata is one of the most loved of the French baroque (5 movements, 228 bars, F4-E6, bars add up). With it come 9 suites, 44 movements more, D4-D6. One movement of suite 3 of book 1 fails in my reader (21 checks): look at it.

### 5. Two flutes and piano: Mendelssohn, Kinkel, Horrocks
Two high voices + the composer's own piano = two flutes and piano · level 2-3 · **SEEN** (op. 63/3, op. 11/1, two by Horrocks); every bar adds up
- Notes: [github.com/OpenScore/Lieder](https://github.com/OpenScore/Lieder), folder `scores/`, MuseScore, **CC0**. `bt/lied.py` already imports from there.
- **Mendelssohn (1809-47), 6 Duets op. 63**: lc7074684, lc7076589 (*Farewell of the birds of passage*), lc7163985 (*Greeting*), lc7374512 (*Autumn song*), lc7374854, lc7380386. 25 to 109 bars.
- **Johanna Kinkel (1810-58, WD), 3 Duets op. 11**: lc6128281 (*The nightingale's song*), lc6126574, lc6125479.
- **Amy Horrocks (1867-1919)**: *The Cuckoo* lc6636042, *The Blackbird* lc6637145, *Cottage Cradle Song* lc6635580.
- Why: the six duets of the app have no piano. This opens a new shelf, romantic, and half of it by women.
- Care: some go down to A3-B3 (move them up a tone or a third). Check the dates of the poets before using the words; without words there is no problem.

### 6. Bach (1685-1750), *Domine Deus* from the B minor Mass, and Brandenburg Concerto no. 4
Solo flute, soprano, tenor, muted strings and continuo · two flutes, solo violin, strings and continuo · level 5 · **SEEN** (first page of both)
- Notes, MusicXML, scores **CC0** (OpenScore Orchestra, [MarkGotham/Hauptstimme](https://github.com/MarkGotham/Hauptstimme)); ready files in `https://github.com/marmooo/sheetmusic-db/tree/HEAD/docs/mxl/OpenScoreOrchestra/Bach,_Johann_Sebastian/`: `B_Minor_Mass,_BWV.232/Bach_BWV.232_07a.mxl` (95 bars, flute D4-G6) and `Bach_BWV.1049_1`, `_2`, `_3` (427, 71 and 244 bars, no bad bar; flute 1 up to G6, flute 2 F4-G6).
- Why: two of the great flute parts of all music, with an accompaniment that is all Bach. *Domine Deus* leads into the next number without a close: it needs an ending decided by a person.
- In the same folder: *Benedictus* `_20` (58 bars, here given to the violin; often played on the flute).

### 7. Clémence de Grandval (1828-1907, WD), *Villanelle*, for voice, flute and piano
Level 4-5 · **SEEN** (5 of its pages)
- Notes: `https://raw.githubusercontent.com/OpenScore/Lieder/HEAD/scores/Grandval,_Clémence_de/_/Villanelle/lc6626468.mscx`. MuseScore, **CC0**. Words by Passerat (1534-1602).
- Why: dedicated "À Monsieur de Vroye", a flautist. 150 bars of 6/8, 540 notes for the flute, C4-G6, true piano part, no bad bar. The only one of the 1,352 songs with a flute, and hardly anybody knows it. The voice can go to another instrument.

### 8. La Barre (1675-1745, WD), eleven suites for two flutes without bass (1709-25)
Two flutes · level 3-4 · **SEEN** (suite 2)
- Notes: `https://noten.kuhnen-musik.de/01-Urtext/de-la-barre/Pieces-a-deux-flutes/01-fl.ly` ... `09-fl.ly`, `20-fl.ly`, `21-fl.ly`. LilyPond, CC BY-SA 3.0.
- Why: the first flautist who printed duets for the flute. 56 movements, D4-D6. Suites 4, 5, 7, 8 and 9 are clean; 1, 2, 3, 6 and 21 have one to three movements with a few bars that my reader finds odd; **suite 20 has doubtful bars in all four movements**: leave it for the end. I did not look into whether the fault is the file's or my reader's.

### 9. Mysliveček (1737-81, WD), Trio in G for two flutes and cello
Level 3-4 · **SEEN**
- Notes: [pl-wnifc/humdrum-polish-scores](https://github.com/pl-wnifc/humdrum-polish-scores), `pl-sa/kern/pl-sa--269-a-vii-29--001-00{1,2,3}_myslivecek-josef--trio-*.krn`. Humdrum kern, **CC BY 4.0** (in every file). From a manuscript in Sandomierz.
- Why: by a friend of Mozart, whole (51, 49 and 71 bars), written for flutes (D4-D6), no keyboard to invent. Every bar adds up.

### 10. Boismortier, twelve suites op. 11 and op. 17 (Paris, 1727)
Two equal trebles · level 2-3 · **SEEN**
- Notes: [nsceaux/nenuvar](https://github.com/nsceaux/nenuvar), `Boismortier/SuitesADeuxMusettes/<piece>/{global,voix1,voix2}.ily`. LilyPond, CC BY-SA 4.0.
- Why: the title page offers them to the transverse flute. 92 rondeaux, gavottes, contredanses and a chaconne, F4-D6, both voices of the same length in 92 of 92. Easier than the usual duets, and gay.

### 11. *XXIV New Cotillons or French Dances* (Longman, London, c. 1768-70)
Treble + real bass · level 2 · **SEEN** (*Le Biberon*)
- Notes: `https://raw.githubusercontent.com/Gubbledenut/ABC_TuneBooks/HEAD/Longmans%20Cotillon%209236.abc`. ABC, the repository says CC0; typed by David Jacobs, 2016.
- Why: the title page says "for the harpsichord, violin, German flute, or hautboy". With names like *La Culotte*, *Le Cocu* and *Le Charlatan*. Treble and bass agree bar by bar in 23 of the 24 (bar 8 of *Le Diable Boiteux* is wrong in the bass). A few notes below C4 in nos. 6, 10, 21 and 23.
- Not checked: whether the typist agreed to the CC0 of the repository.

### 12. Telemann (1681-1767), Concerts TWV 42:D6, g2 and A3 (1734)
Flute + harpsichord · level 4-5 · **SEEN** (D6 and g2, first page)
- Notes: `https://noten.kuhnen-musik.de/01-Urtext/Telemann/Six-concerts-et-six-suites/Telemann_TWV42{D6,g2,A3}.zip`. LilyPond, CC BY-SA 4.0.
- Why: the harpsichord is a second soloist. Four movements each; bars add up.
- **Take care**: the harpsichord is *not* all Telemann's. The running melody and the bass are his; the chords, where he only wrote figures, are Kuhnen's ("Basso continuo realization: Franz-Rudolf Kuhnen"). Credit it, or redo those bars.

### Second line, also good

| Work | Where | What it is | State |
|---|---|---|---|
| César Alcedo Alvarado (1890-1931), *Isabel (Brisas mesanas)*, pasillo from Panama | [linkmoises/musica-folklorica](https://github.com/linkmoises/musica-folklorica), `V02 - Pasillo - Alcedo, César - Brisas Mesanas.ly`, CC BY 4.0 | Melody + chord names, 60 bars of 3/4, C#4-B5, level 3. A real find for a Spanish-speaking app. The dates are only in that file: confirm them. **Every other named composer in the repository died after 1945 or has no dates** | SEEN |
| Caldara (1670-1736, WD), *Chiacona* op. 2/12 | PDMX `fERsrx`, CC0 | Two flutes + cello, 171 bars, C4-D6, level 4 | SEEN |
| Corrette (1707-95, WD), Suites 1-4 | PDMX `Ns1fvD` `UjEDF3` `U2g5Tc` `X2qkad` | Flute + bass (no. 2, two flutes), 128-304 bars, G4-D6, level 3 | SEEN (no. 1) |
| Leonardo Leo (1694-1744, WD), Sonata in F | PDMX `YkWTPK` | Recorder + bass, 195 bars, 4 movements, B4-F6, level 3-4 | SEEN |
| Anna Bon (born c. 1738), Sonata op. 1/5 in G minor | PDMX `SrPspP` | Flute + bass, 152 bars, D4-D6, level 4 | SEEN |
| Rameau (1683-1764), *Pièces de clavecin en concerts* | nenuvar, `Rameau/Concerts/PiecesDeClavecinEnConcerts/`, CC BY-SA 4.0 | 16 pieces with a flute part; harpsichord written out by Rameau himself; level 4-6 | SEEN |
| Gervasio (c. 1725-85), Trio Gimo 150 in D | [Mutopia](https://www.mutopiaproject.org/ftp/GervasioGB/gimo-150/), public domain | Two trebles + bass, 3 movements, level 3-4 | SEEN |
| Młynarski (1870-1935, WD), *Berceuse slave* op. 4/2 | humdrum-polish-scores, `pl-wtm/kern/pl-wtm--iii-41-946_*.krn`, CC BY 4.0 | Violin and piano, 39 bars, F4-G5, level 2-3 | SEEN (first bars) |
| Ernst Stahl (1846-1924, WD), *Nocturne* op. 66 | [codello-scores/stahl-nocturne](https://github.com/codello-scores/stahl-nocturne), MIT | Flute, violin, cello and piano or harp, print of 1896 | PARSED |
| Quantz (1697-1773), Sonata in G minor QV 1:114 | [Rutger Hofman](https://www.cs.vu.nl/~rutger/sheet-music/), `quantz-qv-1-114/src.zip` | Flute + figured bass. No formal licence: only "you may modify layout or contents at will" | PARSED |
| Songs for one flute: Chausson *Le Colibri*, Bizet *Tarentelle*, Chaminade *L'été*, Debussy *La flûte de Pan*... | OpenScore Lieder, CC0; ids in round 11 | With the composer's own piano | PARSED |

## 2. Collections worth mining

1. **[Kuhnen, Urtextausgaben](https://noten.kuhnen-musik.de/01-urtext.php)**: CC BY-SA, from the prints, LilyPond. Besides the above: Dornel op. 3, Hotteterre, Dieupart, Mancini, P. D. Philidor, Telemann's Methodical sonatas (plain, ornamented and bass). Round 7.
2. **OpenScore Lieder**: range, bars and parts of all 1,352 songs in `C/osall.json`. Round 11.
3. **Shann's 1,354 Denemo sources**: a treasure, but *most editions are CC BY-NC-SA and cannot be used*. The editor has been moving to CC BY-SA since 2024 (op. 11 and op. 12 of Valentine, Schickhardt op. 23, Boismortier op. 3). **A letter from the owner could free the rest.** I wrote to nobody. Round 10.
4. **IMSLP**: 1,138 works for flute, recorder or oboe with a modern edition under a free licence, 158 of them with the source file; table in `C/ims/dig.txt`. A person has to download them (robots.txt forbids `/images/`). First: Blavet *Premier recueil*, Caix d'Hervelois, De Fesch op. 11, Quantz op. 2. Rounds 8 and 9.
5. **Gubbledenut/ABC_TuneBooks**: 44 English dance and song books in ABC, CC0. Two parts in Longman's cotillons, Rutherford 1772, Straight & Skillern's *Minuets* (1777) and John Moore's third book. The rest are single lines. Only Longman was measured.
6. **[Public Domain Song Anthology](https://doi.org/10.32881/book2)** (Berger and Israels, 2020, CC0): 348 American songs in MusicXML with chord names; 50 parsed, B3 to D6, one page each. For playing with chords, level 2. "Public domain" there means the United States: **check composer and lyricist against 1945 one by one** (*Tico-tico*, for example, needs it).
7. **[CCE-ID](https://gitlab.com/algomus.fr/cce-instrumental-difficulty)** (CC BY-SA 4.0): 42 flute excerpts graded by groups of teachers. Not repertoire: a ruler for our levels.

## 3. Dead ends (do not repeat)

- **Not free**: baroquemusic.it and the BMdataset (NC-ND) · Tobis Notenarchiv, DCMLab Couperin, Drescher's Corelli, partitions.bzh, pghardy.net, most of Shann (NC) · MuseData, Vivaldi (forbidden) · **thesession.org: its licence forbids use with language models; I stopped there** · le-concert.pagesperso-orange.fr (NC) · Slovenian folk songs of Algomus (NC).
- **No licence written**: vivaldi flute concertos of philipmayr, codello's others, Spillemandskredsen, norbeck.nu, campin.me.uk, Nigel Gatherer, Village Music Project (asks for credit only), cellist/Lilypond-Sheet-Music ("free to use and share"), the 2014 Netzel edition of Levande musikarv (© on its notes; take the old Hachette print).
- **Closed to a program, and I stopped**: CPDL and Musopen (403), Codeberg, Zenodo, tunearch.org, studioemc.it, hansmons.com, Bitbucket (no search). FolkWiki and abcnotation.com did not answer.
- **Nothing for the flute**: Hugging Face and Kaggle (only PDMX and OpenScore again), GitLab (only Algomus), Icking's archive (merged into IMSLP), the symphonies of OpenScore Orchestra.
- PDMX: `bA2VVv` holds a reconstruction of 1966, `RLEHaW` is unfinished, and the files "[Rec Bsn Hch]" have modern harpsichord parts.

## 4. Leads left

- Suite 20 of La Barre; suite 3 (book 1) of A. D. Philidor.
- Boismortier, 6 flute sonatas op. 3: CC BY-SA 4.0 on IMSLP since November 2026, PDF only. Its source may appear in Shann's folder.
- Barret (1804-79), *Forty Progressive Melodies* for oboe with bass: only 1, 2 and 38 are typed (MIT). The whole set, from an old print, would be ideal for levels 2-4.
- The *Minuets* of 1777, Rutherford 1772 and *Festin joyeux* (1738: cookery recipes sung to known airs; econrad003/music-abc, MIT): LISTED.
- By hand, with a browser: CPDL, Musopen, FolkWiki, Tune Archive, Wikisource and Wikimedia Commons.

## 5. What was not checked

- No find was compared with its original print, nor heard, nor read whole by a person.
- SourceForge, Wikimedia Commons, Wikisource and the `<score>` fragments of Wikipedia were **not** gone through; CPDL and the choral sites only as far as the 403.
- Mutopia: all headers read, only some thirty works measured. PDMX: searched by engraver, composer and instrument, not opened file by file.
- Licences are what the page or file says. I cannot tell whether a PDMX or CC0 uploader copied a modern edition.

---

# Log of the twelve rounds

Written while searching and kept for its file names and measures. **Where it disagrees with the ranked part, the ranked part is right.**

## Round 1: first finds in PDMX

| Work | Source | Parts | What was measured | State |
|---|---|---|---|---|
| Corrette (1707-1795), Suite 1 / 2 / 3 / 4 | PDMX `Ns1fvD` / `UjEDF3` / `U2g5Tc` / `X2qkad` | 1: flute+bass; 2: two flutes | 304 / 271 / 143 / 128 bars, G4-D6, ornaments marked | PARSED |
| Anna Bon, Sonata op.1/5 in G minor | PDMX `SrPspP` | flute + cello | 152 bars, D4-D6 | PARSED |
| Leonardo Leo, Sonata in F | PDMX `YkWTPK` | recorder + cello | 195 bars, 4 movements, B4-F6 | PARSED |
| Wendling, Sonata op.1/5 | PDMX `eTJKmi` | flute + bass | 127 bars, E4-F6, maybe one movement only | PARSED |
| Mercadante, Duetto concertante 3; Fantasia | PDMX `cAKLEY`; `cgzozh` | two flutes; flute + flute/violin | 360; 276 bars, advanced | PARSED |
| Drouet, Duo concertant, Allegro vivo | PDMX `SxgeHR` | two flutes | 210 bars, advanced | PARSED |
| Popp, op.371/2; Russisches Zigeunerlied; Jugend-Trios | PDMX `cd8QSn`; `S9knqb`; `boE2pq` | flute+piano; flute, violin, piano | 51; 144; 422 bars | PARSED |
| Montéclair, 4th and 5th concerts | PDMX `P66SKU` `crvx59` `eChxRX` | two flutes | 75, 19, 58 bars, D4-C6 | PARSED |
| Donjon, Élégie-Étude | PDMX `ekVPMN` | flute alone | 37 bars, C#4-G6 | PARSED |
| Hook, Sonata in G (one movement) | PDMX `RaHNfo` | recorder + piano | 123 bars, "arr. and edited by Ben Geurts" | PARSED |
| Bingham, Airs anglois | PDMX `XLhCtB`, `NQzMp2`, `bGDtQu` | two recorders; solo; solo+bass | 262, 313, 94 bars | PARSED |

## Dead ends
- BMdataset (Zenodo 18723290): CC BY-NC-ND. `GuitarMusic/Trios`, `philipmayr/Vivaldi-Flute-Concertos`: no licence.
- PDMX `bA2VVv` (BWV 1032) holds the 1966 Dürr reconstruction; `RLEHaW` (Corrette op.23/4) is unfinished.
- PDMX files "[Rec Bsn Hch]": modern harpsichord realisations, often transposed. Only flute+bass could be taken.

## Big finds of round 2: `github.com/nsceaux/nenuvar` (Nicolas Sceaux, LilyPond, from the original prints)
Licence, from `common/common.ily`, used by every book: "Creative Commons Attribution-ShareAlike 4.0 License". Italian note names, absolute pitches, one file per part.
- **Boismortier (1689-1755), 12 suites "à deux musettes", op. 17 (6) and op. 11 (6), Paris 1727**: `Boismortier/SuitesADeuxMusettes/<piece>/{global,voix1,voix2}.ily`. The original title says they suit "vièles, flûtes à bec, traversières, et hautbois". 92 movements (rondeaux, chaconne, passacaille, gavottes, brunettes, contredanses, gigues...). Both voices and the bar plan have the same length in 92 of 92. Voice 1: F4-D6; voice 2: F4-C6. Ornaments marked. Level 2-3. **SEEN**.
- **Rameau (1683-1764), Pièces de clavecin en concerts, 1741, all five concerts**: `Rameau/Concerts/PiecesDeClavecinEnConcerts/<piece>/{flute,violon,viole,clavecin}.ily`. Rameau wrote the harpsichord part himself, so there is no modern realisation. Separate flute file in 16 pieces (La Livri, Le Vézinet, La Timide, Tambourins, La Pantomime, La Cupis, La Marais...); flute, violin and viole agree in length. Some spots go below C4 (down to G3). Level 4-6. **SEEN**.
- **François Pfeilsticker, Concerto pour flageolet in G** (Allegro, Pastorale, Rondeau): `Pfeilsticker/ConcertoFlageolet/{A,B,C}/*.ily`, with 2 oboes, 2 horns and strings; solo D4-B5. A real curiosity. Dates still to be checked. **SEEN** (solo part).
- Couperin (1668-1733), La Steinquerque and Les Nations: trio sonatas, 2 trebles + bass, `Couperin/SonatesEnTrio`, `Couperin/Nations`. Bars not verified (my counter does not follow all the macros).

## Big finds of round 3: `github.com/pl-wnifc/humdrum-polish-scores` (Chopin Institute, "Heritage of Polish Music in Open Access")
8,918 Humdrum files typed from Polish libraries, **CC BY 4.0** (written inside every file, `!!!YEM`). All headers read (instruments, bars, composer dates in `!!!CDT`); my table is in `.tools/search/C/polish.tsv`.
- **Josef Mysliveček (1737-1781), Trio in G for two flutes and cello**, Sandomierz manuscript 269/A VII 29: `pl-sa/kern/pl-sa--269-a-vii-29--001-00{1,2,3}_myslivecek-josef--trio-*.krn`. Larghetto 3/8 (51 bars), Allegro C (49), Allegro 3/8 (71). Flute 1 D4-D6, flute 2 D4-B5, cello D2-D4; every bar adds up; trills, staccato and slurs written. Written for flutes, no keyboard to invent. Level 3-4. **SEEN**.
- **Emil Młynarski (1870-1935), Berceuse slave op. 4 no. 2**, violin (or cello) and piano, F major: `pl-wtm/kern/pl-wtm--iii-41-946_*.krn`. 39 bars, F4-G5, real piano part, dynamics. Every bar adds up. Level 2-3. **SEEN** (first bars read, the rest measured).
- Władysław Żeleński (1837-1921), Romance op. 29/1 (93 bars, 6/8, G3-B6) and Berceuse op. 32 for cello or violin (70 bars, E3-A5, an octave up for flute): `pl-wn--mus-iii-69-873`, `pl-wn--mus-iii-96-914`. PARSED, bars fine.
- Feliks Janiewicz (1762-1848), 6 trios for 2 violins and bass (`pl-wn--mus-iii-601--*`, 17 movements). Mostly violinistic, but the Andante of no. 3 (F#4-G#5) and the Adagio of no. 4 (F4-E♭6) fit the flute as they are. PARSED.
- Wieniawski (1835-1880), Chanson polonaise op. 12/2, Dudziarz op. 19/2, Kujawiak; Szymanowska (1789-1831), Divertissement for violin and piano. Double stops and notes below C4: they need arranging. PARSED.
- Dead: Pugnani's trios (bass part lost), Różycki (d. 1953), Szymanowski (d. 1937 is free, but nothing for flute seen).

## Smaller finds on GitHub
- **Barret (1804-1879), Forty Progressive Melodies** for oboe with bass: `paddlefish/barret-progressive-melodies`, MIT. Only nos. 1, 2 and 38 are typed (24-26 bars, C4-D6, full articulation, original second part). **SEEN**. The set itself is ideal for levels 2-4 and worth taking from an old print.
- Purcell (1659-1695), 12 Sonatas of 3 parts and 10 Sonatas of 4 parts: `Zipheir/purcell-12-sonatas`, `Zipheir/purcell-10-sonatas`, CC0, from the 1683 and 1697 prints. First sonata **SEEN**, the others LISTED.
- Giovanni Chinzer (1698-c. 1750), 6 trio sonatas (four movements each), plus Abel op. 3/1, Sperger's Terzetto in G, Finger, Corbett, Prowo: `cellist/Lilypond-Sheet-Music`. The README only says "Please feel free to use and share": no formal licence, and the typesetter arranges for cello. PARSED.

## More dead ends
- `DCMLab/couperin_concerts` (all of Couperin's Concerts royaux and Goûts réunis, MuseScore) and `WolfgangDrescher/corelli-trio-sonatas`: CC BY-NC-SA. `musedata/vivaldi`: CCARH licence forbids it.
- GitLab: nothing but forks of LilyPond. Codeberg answered 429 (too many requests).

## Big find of round 4: the "Gimo" collection in Mutopia (Naples, about 1760, Uppsala library)
Twenty works for one or two mandolins and bass, or mandolin and strings, typed in LilyPond by one person, **Public Domain** (one file CC BY-SA 3.0). No keyboard realisation. Address: `https://www.mutopiaproject.org/ftp/<Composer>/gimo-N/gimo-N-lys.zip`.
- **G. B. Gervasio (c. 1725-c. 1785), Trio Gimo 150 in D**, `GervasioGB/gimo-150`: two trebles and bass, 3 movements (28, 26 and 49 bars). Treble 1 D4-B5, treble 2 A3-B5 (two or three low notes). The three parts have the same length in the three movements. Fits two flutes and bass as it is. Level 3-4. **SEEN** (first movement).
- **E. Barbella (1718-1777), Sonata Gimo 18**, `BarbellaE/gimo-18`: two trebles and bass, 51, 17 and 39 bars, second part D4-B5, first G3-B5. Level 3. PARSED.
- Gervasio, sonatas for treble and bass Gimo 141, 142, 144, 145 and Trio 149; Barbella, duets 12-15; Cocchi (1712-1796) Sinfonia 76; anonymous trio 359; concertos with strings by Cecere (1706-1761) 60, Gabellone (1727-1796) 88, Caudioso 58, Ugolino 297, Giuliano 153. They go down to G3 and have some double stops, so they need small changes. PARSED.
- **Boismortier, Premier Balet de Village op. 52** (Paris 1734): `BoismortierJBd/O52/Premier_Balet_de_Village`, CC BY-SA 4.0 (Mike Blackstock, 2019), flute, violin and guitar in three suites (154, 42, 149 lines). The guitar is a modern realisation: take flute, violin and bass. **SEEN** (flute, first page).

## Round 5: PDMX mined by engraver

- **Antonio Caldara, Chiacona op. 2 no. 12, two flutes + cello**: PDMX `fERsrx`, CC0, edition of Felix Scharpf (“twoflutes”). 171 bars of 3/4, C4-D6 / C4-C6 / D2-D4. PARSED, clean.
- **Joseph Dall’Abaco (1710-1805), Capricci 3, 4 and 6 for solo flute** (from the cello): `f3QzMK` (54 bars, B3-F#6), `eY7BCY` (68, C4-G6), `ci78sP` (51, C4-G6). CC0, same engraver. PARSED.
- Same engraver, CC0: Legrenzi Sonata quarta op. 18/4 flute, bassoon, cello `bWcnkv` (137 bars); Anna Amalia of Prussia, Trio fl/vn/vc `Y8KheH` (69); Mozart Adagio K. 393 fl+vc `bfvWFJ`; Stradella 2 fl+vc `NZWqQc`; Handel Capriccio HWV 483 `YpGWFn`; Jacquet de La Guerre Presto `amxAFe`; J. C. F. Bach Tempo di minuetto `T9Psuo`; Weldon Lady’s Ramble `cBcoEY`.
- **Carillon book of Johannes de Gruijtters, Antwerp 1746 (“HS.dGJ”)**: 198 two-part pieces (treble + bass), CC0: Couperin, Fiocco, De Fesch, Corelli, Vivaldi, Handel, Locatelli, de Croes, Raick.
- **“HS.81.Vanpelt”** (c. 1790): 311 tunes, mostly one line.
- Loeillet op. 1/8, flute + cello: `dbLLTx` (88 bars), `dtBqCK` (32). Quantz Affettuoso `abbzsa`. Finger Ground `VX2Zkx`.
- zid-web/zid-web-flute-partitions (MIT): Borne, Carmen, only the habanera excerpt, with piano (130 bars, bars add up).
- CPDL and Musopen answer 403 (Cloudflare) to a script; Codeberg shows a check against bots; abcnotation.com does not answer: stopped there.
- **thesession.org / TheSession-data: DO NOT USE.** The licence of the data forbids any use “with Large Language Models” or tools of that kind. I stopped at the licence and opened no tune.

## Round 6

- **The carillon book of Joannes de Gruijtters (1709-72; Antwerp, 1746), in PDMX: 186 of the 198 pieces parsed.** Treble + real bass, nearly all in D4-D6, 16 to 151 bars, one note at a time in both parts. Transcribed by Johan Van der Elst for “violin and cello” ([MuseScore set](https://musescore.com/user/69096/sets/5098942)). Titles, ids, ranges and lengths of every one: `C/gru.txt`. The best material found for levels 1-3.
- **Quantz, Sonata in G minor QV 1:114, flute + FIGURED bass**, LilyPond source, page of [Rutger Hofman](https://www.cs.vu.nl/~rutger/sheet-music/) (`quantz-qv-1-114/src.zip`). No formal licence; the page says “I include the source so you may modify layout or contents at will”.
- Same page: **Joseph Schmitt (1734-91), Concerto for 2 flutes op. 15**, complete in LilyPond; the zip of sources there is a dead link (404), but [IMSLP](https://imslp.org/wiki/Concerto_for_2_Flutes,_Op.15_(Schmitt,_Joseph)) has the engraving files.
- C. P. E. Bach, Concerto in D minor H. 484 / Wq 22, first movement, traverso + strings: PDMX `er9DaV` (343 bars, all add up). Köhler op. 93 no. 20 for TWO flutes: `ShmJ2L` (82 bars). Telemann Dolce flute+violin `WpKTHL`.
- **baroquemusic.it (Mario Bolognani, about 390 works in LilyPond, also the BMdataset of Zenodo): CC BY-NC-ND 4.0. Cannot be used.** Good only as an index of manuscripts with flute (Giedde, Dresden, Karlsruhe): Abel, Fasch, La Barre, Boccherini.
- Drawn with verovio from PDMX and looked at (first page; drawings in `C/see/`): Corrette suite 1, Anna Bon op. 1/5, Leo, Caldara Chiacona, Mercadante Duetto 3, Drouet, Köhler, Montéclair, de Croes, De Fesch, Vivaldi and Couperin of the carillon book, Loeillet. All clean → **SEEN**.

## Round 7: a gold mine for the flute
- **[Franz-Rudolf Kuhnen, Urtextausgaben](https://noten.kuhnen-musik.de/01-urtext.php)**: CC BY-SA 3.0, from the original prints, nearly all with the LilyPond source to download, written FOR the transverse flute: **La Barre (1675-1745), 11 suites for two flutes**; La Barre book 2 (suites 3, 9) and trios book 3; **Boismortier op. 34, 3 flutes and bass**; **A. D. Philidor books 1 (1712) and 2 (1714)**; P. D. Philidor op. 1 suites 4-6; Dieupart 6 suites; Dornel op. 3; Hotteterre op. 3 and op. 5; Mancini; Marcello op. 2; Telemann op. 2 duets, Methodical sonatas, Six Trios, Essercizii musici... Details below when parsed.
- [Christoph Dalitz, Notenarchiv](https://music.dalitio.de/instr/parts-de.html): trio sonatas with flute (Petzold, J. C. Richter, Quantz ×2, Telemann TWV 42:A9), CC BY 3.0. Formats still to be checked.
### Kuhnen, measured (70 files downloaded and read with my own LilyPond reader `C/lily.py`; per movement in `C/kuh/*.txt`)
Bars, voices of equal length and bar checks counted. Address of each file: `https://noten.kuhnen-musik.de/01-Urtext/...`
- **Boismortier (1689-1755), Six sonatas for 3 flutes and bass op. 34 (1731)**: `Boismortier/op_34/Boismortier_op.34_lilypond.zip`. 6 sonatas opened, 24 movements, 4 parts: not ONE bar check fails, four parts always of equal length. Flute 1 F4-D6, 2 D4-D6, 3 D4-C6. Figured bass typed. The engraver says “very suitable for intermediate students”. Level 3-4. **SEEN**.
- **La Barre (1675-1745), 11 suites for two flutes without bass (1709-25)**: `de-la-barre/Pieces-a-deux-flutes/{01..09,20,21}-fl.ly`. 56 movements, D4-D6 (one E6). Most bars add up (not in suite 20). Level 3-4. **SEEN**.
- **Anne Danican Philidor (1681-1728), first book (1712): 3 suites and the famous Sonata in D minor**, flute + figured bass: `a_danican-philidor/1.livre/lilypond.zip` (20 movements); **second book (1714), 6 suites**: `a_danican-philidor/2.livre/A.Danican-Philidor_2.livre.zip` (29 movements). D4-D6 (sonata to E6). Level 2-4. **SEEN**.
- **P. D. Philidor (1681-1731), suites 4, 5, 6 op. 1**: `p_danican-philidor/op1/...zip`. 15 movements, D4-D6. PARSED.
- **Telemann, Six Concerts et six Suites (1734), TWV 42:D6, g2, A3, flute + obbligato harpsichord** (the chords over the figures are by Kuhnen, see find 12): `Telemann/Six-concerts-et-six-suites/Telemann_TWV42{D6,g2,A3}.zip`. 4 movements each, both hands complete, bars add up. Level 4-5. PARSED.
- Telemann, Methodical sonatas 2 and 4 (plain line, ornamented line and bass), D4-C6; 6 duets op. 2 TWV 40:101-106 (typed for recorder, the file transposes to the flute key); TWV 42:a7; Six Trios no. 2; Essercizii TWV 42:c2 and F3. PARSED.
- La Barre book 2 suites 3 (E minor) and 9 (G, with a chaconne of 177 bars), book 3 trio suite in B minor; Dornel (1680-1756) op. 3, seven trio sonatas (a few bars in 3/1 my reader does not follow); Hotteterre op. 5 suite 4 and op. 3 no. 2; Dieupart suite 1; Mancini 1, 2, 12; Paisible; Sammartini 1 and 9; Handel's recorder sonatas. PARSED.

## Round 8: IMSLP read through its API
Wiki text of about 8,900 works for flute, recorder, oboe and violin with bass (only the API, allowed by robots.txt; **no file was downloaded: robots.txt forbids `/images/`, a person has to press the button**). So far 1,116 works for flute, recorder or oboe have a modern typeset PDF under CC0, CC BY or CC BY-SA, and 157 of them have the SOURCE file too (MuseScore, MusicXML, Finale, LilyPond). Full tables: `C/ims/dig.txt` and `C/ims/free.json`. The best with source:
Blavet *Premier recueil de pièces* (2 flutes, XML) · Godard *Suite de trois morceaux* op. 116 (MusicXML, CC BY-SA) · Andersen *Ballade et danse des sylphes* op. 5 (engraving file) · Mozart K. 314 (mscz, CC0) · Caix d'Hervelois book 1 and op. 6 (XML) · Boismortier op. 35 and op. 52 (XML) · De Fesch 30 duets op. 11 (XML) · Molter duets (XML) · Anna Bon op. 1/4 (XML) · Quantz 6 duets op. 2 (Sibelius) · Quantz trios QV 2:40, 2:34, 2:Anh.18 · Hotteterre op. 3/1 (MuseScore) · Bach BWV 1039 (LilyPond) and 1030 (XML) · A. E. Müller sonata op. 38, Guilmant *Romance sans paroles* op. 85 (MusiXTeX) · Schmitt *Air varié* (LilyPond) · Akimenko (1876-1945) *L'improvisateur villageois* (mscz) · Suk *Bagatela* (mscz) · Friedrich II sonata SpiF 154 (LilyPond) · Pleyel duos.

## Round 9: IMSLP finished, Mutopia headers, more dead ends
- IMSLP, final numbers: 8,927 works read; 1,824 have a free modern typeset, 1,138 of them for flute, recorder or oboe; 253 have the source file as well (158 for flute, recorder, oboe).
- **Free typeset PDFs without source** (clean modern print, no scan to fight with; licence CC0, PD, CC BY or CC BY-SA as declared by the engraver; LISTED, none opened): *with piano*: Popp 6 Sonatinas op. 388 · Drouet 2 Fantaisies faciles · Holmes 3 Petites pieces · Massenet 2 Morceaux a dechiffrer · Louise Farrenc *Venez dans la prairie* · Woodall Serenade and Berceuse · Valverde Adagio · Briccialdi Bolero op. 84 · Duvernoy Concertino op. 45 · Genin Faust · Taffanel Mignon · Demersseman op. 7 and op. 82/6 · Damare *Danse des korrigans* · Berbiguier *La solitaire* op. 131 · Gaubert Fantaisie and sonata 3 · Reinecke Sonata op. 167 and Ballade · Morlacchi *Il pastore svizzero*. *Flutes alone*: Gariboldi 15 Etudes modernes, op. 132 and duets op. 145 (CC0) · Kummer op. 116 (CC0) · Kuhlau op. 39, 86, 119 · Devienne 24 easy duos (PD) · Blavet op. 1 · Naudot op. 10 · Walckiers op. 46, 4 flutes (PD). *Bass or strings*: Roman 12 sonatas (CC BY 4.0) · Blavet op. 2 and 3 · Naudot op. 1, 9 · Leclair flute sonatas (CC BY 4.0) · Kirnberger 8 sonatas · Hasse op. 3 (CC0) · Locatelli op. 5 (CC0) · Devienne concertos 1, 3, 6, 7, 9, 11, 12. *Guitar*: Giuliani op. 74 (CC0), 77, 81, 86, 127 · Diabelli op. 99 and 24 Landler · Kuffner · Molino · Carulli op. 102.
- Mutopia (headers read, not measured): Marcello *Ciaccona* op. 2, recorder + bass, from the Giedde manuscript · Quantz Allegro, Minuetto, Capricio · C. P. E. Bach Wq 132 · Mozart K. 315 full score (CC0) · Telemann duet TWV 40:107 and canonic sonatas 1-2 (CC0) · Devienne oboe sonata movements (Sieber 1798, CC0).
- Dalitz: only PDFs, CC BY 3.0.
- Dead ends: baroquemusic.it and BMdataset (NC-ND) · Tobis Notenarchiv (CC BY-NC-SA 4.0 on its own site; the same person uploads some works to IMSLP as CC BY-SA 4.0) · le-concert.pagesperso-orange.fr (NC) · FolkWiki and abcnotation.com no answer · studioemc.it 403 · hansmons.com robots.txt says no · Zenodo blocks scripts · Icking's archive now holds only software, its scores were merged into IMSLP.

## Round 10: Richard Shann's Denemo sources
- **[denemo.org/~rshann/DenemoScores](https://www.denemo.org/~rshann/DenemoScores/)**: open folder with **1,354 sources** (`.denemo.gz` = plain XML, explicit accidentals, figures typed; my reader is `C/den.py`, it also writes MusicXML), mostly flute/recorder/oboe/violin + bass: Boismortier op. 9, 12, 19, 34, 35, 44; Naudot op. 1, 2, 7, 9, 14, 16; Blavet; Quantz (29); Telemann (108); Schickhardt (102); Loeillet (79); G. Sammartini (82); Kerntl, Graeff, Braun, Campioni, Stanley... List of files: `C/web/shann.json`.
  **BEWARE of the licence.** The folder states none. On IMSLP the same editor publishes the same editions, most of them CC BY-**NC**-SA (cannot be used), but since 2024 they use **CC BY-SA 4.0**. Only these are free, checked in the IMSLP pages (`C/sh/imslp.txt`):
  - **Robert Valentine (c. 1671-1747), 6 sonatas op. 12 for TRANSVERSE FLUTE and bass (Rome, 1730)**: sources `valentine/Op12/Sonata{1..6}.denemo.gz`; licence in [IMSLP, 26-10-2024](https://imslp.org/wiki/6_Flute_Sonatas,_Op.12_(Valentine,_Robert)). 25 movements, 1,142 bars; flute always D4-D6; the two parts always of equal length; the few bars that "fail" are whole-bar rests in the bass. Short, singing, varied movements; level 2-3. **SEEN** (4 movements drawn). One of the best finds of all.
  - Valentine, 6 sonatas op. 11 (recorder, G4-F6; a tone or a third down for the flute): `valentine/Op11/`, CC BY-SA 4.0 (9-9-2026). 26 movements, clean. PARSED.
  - Schickhardt (c. 1681-1762), 12 sonatas op. 23, recorder: `Schickhardt/Op 23/`, CC BY-SA 4.0 (11-5-2026). 60 movements, F4-F6, clean. PARSED. (Movement 1 of sonata 1 "completed by Richard Shann": leave it out.)
  - **Boismortier, 6 flute sonatas op. 3**: CC BY-SA 4.0, on IMSLP since 17-11-2026, PDF only (its source is not in the folder yet). LISTED.
  - Marcello, sonata in A minor S.774 (`Marcello/`) and Mancini (one sonata of the twelve): CC BY-SA 4.0. PARSED.
  - Since they have been moving to CC BY-SA, **a polite letter from the owner could free the rest** (Boismortier op. 9 and 44, Naudot op. 16, Quantz Q.19/Q.33 are complete sets for the flute).
- [codello-scores/stahl-nocturne](https://github.com/codello-scores/stahl-nocturne) (MIT, LilyPond): Ernst Stahl, *Nocturne* op. 66 for flute, violin, cello and piano or harp (print of 1896). A sweet salon piece, 12/8, complete source. Stahl: 1846-1924 (Wikidata). PARSED (text read).
- Dead ends: **partitions.bzh / celticscores.com** (773 tunes for flute with LilyPond): CC BY-NC-SA. partiturasflautatravesera.blogspot.com: modern pop.
- Levande musikarv (Swedish Academy): Laura Netzel (1839-1927) *Suite pour flute et piano* op. 33 and Erik Drake (1788-1870) *Divertimento* for piano and flute have a free modern edition in PDF; see below for the licence.

## Round 11: OpenScore Lieder read complete (1,352 scores, CC0; `C/osall.json` has range and bars of all)
All in [github.com/OpenScore/Lieder](https://github.com/OpenScore/Lieder), folder `scores/`, MuseScore format; the app already knows how to import them (`bt/lied.py`). My converter is `C/ms2x.py`. Twenty of them converted: **every bar of every staff adds up**. The piano part is always the composer's own.
- **Clemence de Grandval (1828-1907), *Villanelle* "A Monsieur de Vroye", for voice, FLUTE and piano** (words of Passerat, 1534-1602): `Grandval,_Clemence_de/_/Villanelle/lc6626468.mscx`. A real flute part written for a famous flautist: 150 bars of 6/8, 540 notes, C4-G6. The only one of the 1,352 with a flute. The voice can be played by another instrument. Level 4-5. **SEEN**.
- **A shelf of duets for two high voices and piano = two flutes and piano** (the app has six duets, all without piano):
  - **Mendelssohn (1809-47), 6 Duets op. 63**: `Mendelssohn,_Felix/6_Duets,_Op.63/` 1 lc7074684 (57 bars, C#4-F#5), 2 *Farewell of the birds of passage* lc7076589 (44, D4-G5), 3 *Greeting* lc7163985 (54, Bb3-G5: up a tone), 4 *Autumn song* lc7374512 (109, D4-F#5), 5 *Folk song* lc7374854 (25, Bb3-F5), 6 *Lily of the valley* lc7380386 (93, B3-G5). Level 2-3. **SEEN** (no. 3).
  - **Johanna Kinkel (1810-58), 3 Duets op. 11**: *The nightingale's song* lc6128281 (61 bars, D4-G5), *The ghost island* lc6126574, *The mermaid's song* lc6125479. Level 2-3. **SEEN** (first).
  - **Amy Horrocks (1867-1919)**: *The Cuckoo* lc6636042 (79 bars, A3-G5), *The Blackbird* lc6637145 (55), *Cottage Cradle Song* lc6635580 (46). **SEEN** (two).
  - Luise Adolpha Le Beau (1850-1927), 2 Duets op. 6: lc5883528, lc5883655 (C#4-G5). Louise Reichardt *Duettino* lc5062143. Helena Munktell *Osterns natt* lc6652787. Sophie Gail *Les langueurs* lc6604179. Coleridge-Taylor *Oh, the Summer* lc6232117 (125 bars, C4-F5). PARSED.
- **Songs that sit well on the flute and are not in the app** (range as written, one octave up where low): Chausson *Le Colibri* lc5077780 (The hummingbird, in 5/4, F4-F#5) and *Les Papillons* lc5077660 · Debussy *La flute de Pan* lc5079442, *Les cloches* lc7086632, *Romance* lc7163829 (Eb4-Ab5; words of Paul Bourget, d. 1935) · Bizet *Chanson d'avril* lc6877413, *Pastorale* lc6898041, *Adieux de l'hotesse arabe* lc6878940, *Tarentelle* lc6908450 (255 bars, a showpiece) · Chaminade (d. 1944, free since 2025; the app has nothing by her) *L'ete* lc5987667, *Berceuse* lc6264559, *Aubade* lc6262515, *Amoroso* lc4999292, *Rosemonde* lc5000347 · Liza Lehmann (1862-1918) *Bird Songs*: Woodpigeon lc6420897, Starling, Yellowhammer, Wren lc6421815, Owl (words by "A. S.", unknown: we do not use the words) · Viardot *Hai luli!* lc6639381, *Havanaise* lc6641589, *Gentilles hirondelles* lc6641060 · Grandval *Les lucioles* lc6626192 · Faure *Barcarolle* lc6772888, *Mandoline* lc5598547 · Chabrier *Villanelle des petits canards* lc5077917. PARSED.
- **LEVELS MEASURED BY TEACHERS: [algomus CCE-ID](https://gitlab.com/algomus.fr/cce-instrumental-difficulty)** (ISMIR 2026, CC BY-SA 4.0). 42 flute excerpts (30 of Popp's method of 1887, 8 to 38 bars) in MusicXML with the grade given by groups of real teachers in the British (ABRSM 0-8), Chinese and French systems. Not repertoire: **a ruler to calibrate the levels of our own pieces**. **SEEN** (4). Also 42 for oboe and 42 for violin, and the methods of Popp (1887) and Gariboldi (1880) as PDF.
- [algomus telemann-voices-interleave](https://gitlab.com/algomus.fr/telemann-voices-interleave): the 12 Fantasias of Telemann in MusicXML/MEI with their hidden voices marked (no licence seen: useful as a check only). Syrinx in MusicXML in `early20thsoloflute` (no licence seen).
- Dead ends: tunearch.org says 403 to a script (its licence is now said to be CC BY-SA 4.0: a person could copy tunes one at a time) · pghardy.net CC BY-NC-SA (only its "Pete Mac Tunebook" is CC0) · norbeck.nu, campin.me.uk, nigelgatherer.com: no licence, "ask first" · Spillemandskredsen (Danish tunes in 1, 2 and 3 parts, MusicXML): free to download but no licence, arrangements by living people · algomus slovenian-folksongs CC BY-NC-SA · Village Music Project (some 50 English manuscripts in ABC): "free with credit", no formal licence, single lines · Hugging Face: nothing beyond PDMX and OpenScore · Bitbucket and Gitea do not allow anonymous search · GitLab: only the Algomus repositories.

## Round 12: the last leads
- `github.com/marmooo/sheetmusic-db`: index of ready MusicXML from CC0 and CC BY corpora. Through it, OpenScore Orchestra (96 movements) and the Public Domain Song Anthology.
- B minor Mass, numbers with flute: 01, 03, 04, 06, **07a (*Domine Deus*, solo)**, 07b, 09b, 14, 15, 19/21, 23. Lili Boulanger, *D'un matin de printemps*, full orchestra, 207 bars.
- Panama, cotillons: see finds 11 and the second line.
- bbloomf/lilypond-songs: some 380 files, public domain, songs harmonised for four voices by a living person. LISTED.
- Mutopia measured: Telemann concertos and sonata for 4 trebles, Handel HWV 361 and 370 with the piano of Sitt (d. 1922), Mozart K. 315: bars add up.
