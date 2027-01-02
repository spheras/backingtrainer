# Accompaniments written by hand

Most accompaniments of our own arrangements are worked out from the chords (`bt/arrange.py`): a style repeats one figure from the first bar to the last, and the form is only that more instruments pile up. It is correct, and it sounds like an exercise: a funny instrument, then everybody, and the end. **They are being replaced, one by one, by accompaniments that somebody has written note by note**, with the same score and the same time, so nothing else of the piece moves: neither the notes, nor the progress, nor what the ear expects.

## How it works

- `tools/scores/orchestra/ID.py` has `write(s, p)`: what each instrument plays, in the notation of `bt/band.py` (slurs, dynamics, breaths, short notes with their own recordings). If the file is there, `bt.build ID` uses it instead of `bt/arrange.py`.
- `tools/bt/patterns.py` has what nearly every band needs: the bass of each bar (`feet`), the chord where the bass is not (`off`), the chord note after note (`wave`) and long notes that breathe every four bars (`hold`), for every metre that there is. They are the floor and not the piece: whoever plays, when they come in, and what belongs to this piece only, is written by hand. Changing it expires the recordings of the bands that use it. **A bass or a long note that is written by hand is compared with the chord that the others are playing in that bar**: two basses a semitone apart are heard.
- `tools/bt/small.py` is for the tunes for the smallest: it works out the voices of the strings from the chords, and each band says only who plays, when and why. Held notes leave out the seventh, which rubs against a tune that moves by steps.
- **A tune ends at home**: its last note, and the chord under it, are those of its key (`tests/notation_test.py` checks it). A dance that ends where it begins again gets one bar more, with the note where it comes to rest (`home` in `folk.py`); a last note that is the pick-up of another verse is left out at the end (`close`).
- The sounds: `python -m bt.fetch` brings them to `tools/samples/orchestra`. All are CC0, except the piano.
- **A work whose notes came with a reduction** (an old print for piano, a transcription for harp) keeps its score, its time and its flute, and only its band is recorded again: `python -m bt.reband ID` (`bt/reband.py`), also with `write(s, p)`. Nothing is invented there: the notes of the reduction, that are kept in `tools/scores/first`, are given to the instruments that the composer had, and `p.notes_of(...)` hands them over. For one of the *Arrangements*, `Hands(p)` (`bt/hands.py`) reads its hands voice by voice, with the loudness of the print: the second violins and the violas are often there, one in each voice, and its helpers take the lowest note of each chord, hold what the piano had to strike again, or leave out the quick notes that a section cannot say. Its texts say who plays (`about`, in both languages): when the band changes, they do. First ask what it was written for: a piece for flute and piano stays with its piano. Where a keyboard was the reduction of a concerto, everybody plays where it has full chords, and only the continuo in between.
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
8. **Each one, what it can say.** A recorded bow or a breath needs a moment to speak: under a quarter of a second a note, a run sounds smeared. Runs are for violins (*Notes that run*, below: write the slur, and the engine does the rest), harp, guitar, piano, plucked strings and mallets; the other bows and the winds hold, or play short notes.
9. **Every instrument has a reason, and the reason is written** at the top of the file, one by one: because its composer gave it that, because it was sung or danced with it, because of the place and the time of the piece, because of what it has to do there. “It sounds nice” or “somebody had to play the quick notes” is not a reason: harp, guitar and piano are the easy answers. In a classical work, first look at what its composer wrote it for. An instrument that cannot be justified is taken out. If the right one sounds bad here (its recordings are poor, or cannot play that), another one is not put in its place in silence: it is said when the piece is given to be heard, and an alternative is looked for.
10. The colours of one piece are not those of the one before. Drums only if it is danced.

## Is it whole?

**Before a piece is orchestrated, ask whether it is as long as the work it comes from.** Many of the first arrangements took the famous bars and stopped. Doing the piece again is the moment to put that right, because the orchestra has to be written for its real form.

1. **Suspect first, from what is known**: the bars and the minutes that the work has, a part that everybody knows and is not there, repeats that were left out, an ending that is not its own. If nothing smells of that, go on: nobody starts by looking for scores.
2. **If it smells of it, find out why**: its recipe, its history in git and its text usually say it (the source had only the tune, the rest does not fit a flute, it was cut on purpose for beginners).
3. **Then look for the rest, the nearest first**: the sources already on disk, then the usual free ones (`.claude/skills/create-piece/sources.md`). Compare two versions before trusting one.
4. **Make it with the length of the work**, with its repeats and its coda. What lies too high goes down an octave, and what the flute does not play goes to the band.
5. If it cannot be (nothing free, or it does not suit one instrument), it stays as it is and the text of the piece says what part of the work it is. The reason goes in the note about it, below.

6. **If the short one is needed as it is**, because beginners learn with it and the whole work is another thing (`largo-nuevo-mundo`: 27 bars of the first year, and a movement of eleven minutes), both stay: the short one with its id, and the whole one as a new piece. `tools/texts/versions.txt` says which is which (`easy`, `short`, `whole`, and `main` for the one that needs no label), and the app shows it: on the page of each one, with the way to the others, and in the lists. **It is the exception**: a second version is made only if somebody would play both, never by habit.

A longer piece keeps its id. Look for what names its bars: the notes of the teachers, the lessons, its texts. And look at its **range**: what was left out may be too high or too low for an instrument that had it in its course (`jesus-alegria` goes up to C6, and left that of the recorder). With the `site` of each teacher built, `tests/lessons.test.ts` says so. `rey-montana` had 35 bars of 88: that is where this rule comes from.

## Time

**The pulse does not move, except at the end of the piece** (`ritard`, the last bars, that close it). A piece is studied with a metronome and is what the games of rhythm are played with, and a slowing that is recorded cannot be taken away. So the recorded band never gives way at the end of a phrase, however natural it would be: that is what `rubato = 0` says, for every piece of ours. What breathes is written in the notes, the dynamics and the silences. The exceptions are in the score, where whoever plays reads them: a change of tempo that a composer wrote, or a piece whose joke is to go faster and faster (`accel`).

The recipes are already still, and `bt.check` gives an error (`pulse`) for a recording that moves. The old recordings are not made again for this alone: each one is put right when its accompaniment is written again, in the order below, and until then the error says which are left.

## Round and round

A short piece ends when one begins to enjoy it. With `ROUND = (36, 4)` in its file it can be played several times without stopping: where bar 36 (the first is 0) should begin, that is the coda, it goes back to bar 0, and from bar 4 on it is as it was the first time. Whoever plays chooses how many rounds, and changes their mind while playing.

- The way back is recorded, not cut: `bt.orchestra` plays two rounds in a row and keeps their joint (the last two seconds of one and the beginning of the other, with what still rings) in the same file, after the piece. `piece.json` says where: `round: { to, until, at }`.
- `to` is where the coda begins, and the bars from 0 to `until` must work after the last chord before it as well as after silence: the same key, and a bass that leads there. Enough bars for the longest tail to die away.
- The introduction is a rest for the player: that is where they breathe between rounds.
- If the last phrase of the flute ends on a note that belongs to the coda, somebody has to finish it: `back(s, at)` writes what sounds over the first bars only when one comes back (`canon-pachelbel`: the voices let go one by one).
- Beside `ROUND` go `WHY` it goes back there, and `CODA`, whose is the ending that is left for the last time: `"ours"`, of our arrangement, or `"work"`, of the work. The page of the piece says so: nobody should take for the tune what is not in it.
- Whoever plays has to know it is coming. The app writes on the score the signs of always (⊕, D.C. al Coda, ⊕ Coda), says it four bars before and shows the beginning. Nothing has to be done for that, but it only reads well if the place is a real end of a phrase.

**Where to go back**, by how the piece is made. It is decided for each one, reading it, and somebody who did not decide it goes over it:

| The piece | What is done |
|---|---|
| A tune with an ending of our arrangement (`greensleeves`) | Before the ending, once the tune has closed |
| Verses that end with no coda (`amazing-grace`) | After the last note; the band needs a way back written for it, and perhaps an ending of its own for the last time |
| Variations over a bass that never stops (`canon-pachelbel`) | After the last one, where the bass begins again: to the beginning, that grows again from the bass alone. Going back to one of the variations, and not to the beginning, is not made in the app |
| A dance of repeated parts | Where who plays it goes back: to its first part. If the first part comes again at the end, that is the ending of the last time, and no bars are added (`minueto-sol`) |
| A whole work of a composer, a study, an exercise | Never. Only the repeats that are written |

**A song, a carol, a dance or a short tune goes round; a whole work of a composer, a study or a sonata does not.** When a piece is written again, that question is not left for later: `londonderry` was, and it was the only one of its kind that did not come back.

Three states, and `python -m bt.orchestra rounds` lists them: it **has** them; **must not**, and why, in `tools/texts/no-rounds.txt` (a piece, or a whole collection); and **pending**, that is, nobody has looked at it. `bt.check` complains if a piece has them and must not. When an accompaniment is written, the question is answered in the same commit: `ROUND`, or a line there.
- Listen to the joint with `try`, and look at the loudness on both sides of it.

## Notes that run

A long bow needs a moment to speak, and a quick slurred run came out smeared. For `violins`, the slurred notes under a quarter of a second, and the ones beside them, are played by three layers at once (`RUNS` in `bt/players.py`): one violin and the section, both with their slow beginning cut off and each note reaching a little into the next one, and a bow that bounces, that says every note. Write the slur and nothing else. Other instruments do not have it yet.

**A section that accompanies is written in one line, from silence to silence.** Printed music has a slur for each beat, and whoever copies it gets an attack in each of them: the recorded section takes a second to open, so every beat sinks and comes back, and it is heard cut into pieces. Real sections change their bows without anybody noticing. `legato` in `bt/band.py` does it with any line that is written or copied (`from bt.band import legato`); a breath (`'`) or a repeated note still lets go. Inside a slur, the engine begins each note where the section is already open (`skip` in `bt/band.py`).

A section that plucks is not quite together either, and it is heard at the height of the note and not where it begins: the engine measures that (`plucked`), take by take, and starts it earlier.

## Guests: what no free sound can play

Nothing among the free sounds sings. `bt/guest.py` lets an instrument play that is only a plugin in the computer of whoever records, as one more of the band: a choir is the first one (`oda-alegria`). It is an exception, with these rules:

- **Read its licence first**: it has to allow publishing the music that is made with it. The usual limits stay true here: its sounds are never copied, and never published alone.
- In git there is only the music (`GUESTS` in the file of the piece) and its name, that goes in the credits of the piece. The plugin, its state and what it recorded live in `tools/samples/guests`, that is not in git.
- Without them a piece with a guest is not recorded, and it says why: nobody publishes it without its choir by mistake.
- Only for what the free sounds do not have, and with its reason, as any instrument (rule 9). Voices sing vowels around the tune, and never the tune.
- It is a colour for a few works, where people did sing, and not a habit: bows, piano and the winds of the orchestra (a bassoon, a clarinet, a horn) are the base.
- Not one that is only a trial, that stops after some minutes.

## What sounded false, and what it was

Everything that somebody has heard badly in these recordings, so that it is not done twice. **Read it before writing, and add a row in the same commit that mends a new one**; if a program can notice it, it becomes a warning of `try` as well.

| What was heard | What it was | What is done now | Who watches |
|---|---|---|---|
| A violin that startles, seconds after the start | A new attack in the middle of a line, on a loud take | Entrances *pp* that grow, leaps inside a slur; `gentle` levels the takes | `try`: entrances (“rises … over the others”) |
| Violins cut at every note | A slur for each beat, as printed, with samples that take a second to open | One slur from silence to silence (`legato`), broken only where a note is repeated; each note begins where the section is already open (`skip`) | `try`: “heard in slices” |
| Violas cut, though their line is in one slur | They open even more slowly than the other sections, and some of their notes (B3, C4) most of all | They begin later inside their sound than the others (`skip`) | `try`: “heard in slices” |
| A tiny hole after the first note of a phrase, and only after that one | The first note is started up to 0.17 s before, since the section opens slowly, and it was let go as much before too; the second one, slurred, begins almost on time | Each slurred note lasts until the next one speaks (`_hands`) | `tests/notation_test.py`; `try`: “heard in slices” |
| A quick run smeared, or chopped | Long bows cannot speak so fast; and without overlap there is a hole between notes | Three layers for `violins` (`RUNS`), each note reaching into the next | The ear: only `violins` have it |
| Plucked strings that come late | A section plucks a little apart, and is heard at the height of the note, not at its start | Measured take by take, and started earlier (`plucked`) | The engine |
| Short notes of violas or cellos that are not there | The note is over before the section has opened | They begin inside their own sound | `try`: “cannot be heard” |
| …and then they came in like a knock | That same quick beginning, after a silence | What answers after a silence is written *pp*, and the line goes on *p* (`coming_in`) | `try`: entrances |
| A band louder than before, though nobody asked | Notes that are tied sound fuller than cut ones | After changing slurs or samples, the levels are looked at again (`trim`) | `try`: who is heard |
| Winds that cover the flute | A trumpet or an oboe in the octave of the flute | Down with `trim`, or to another octave; a held melody comes in *pp* and grows (`sung`) | `try`: the table of bars |
| A great ending with no air | The limiter held back four or five decibels | A lower `LOUDNESS` for that piece, instead of pressing it | `try`: “held back” |
| A stumble where the tune runs on | A pulse that gives way at each phrase | It is still until the last bars | `bt.check`: `pulse` |
| A band heavy below, with a drum over all | Weighed only one by one | Under 120 Hz, about a third at most: `trim` for the drum and the bass | `try`: energy |
| A pop, now and then, in plucked or slurred notes of any instrument (a small click at the start of the note) | Notes that began without their attack, in the middle of the wave: `ampeg_dynamic=1`, an option of the sound files that sfizz does not do well when a note begins inside its own sound | The option is taken out of every file before it is played (`lined`), and never written in one of ours | `try` says it (“begin with a pop”) and `bt.build` refuses the piece (`pops`); `tests/notation_test.py` |
| A hiss, “fff”, as of an old tape, while a soft instrument plays, that goes with its last note. The piano has it most; also harp, guitar, bassoon, plucked bows | sfizz writes 16 bits. A soft note reached it so low that it used five of their 32768 steps, and the mix, bringing it up by more than thirty decibels, brought up the roughness of those steps. The sample was clean, and so was the mp3 | Every instrument plays close to full scale and is brought down afterwards, in numbers that lose nothing (`play`, `lifted`, `room_above`): the notes are as loud as before, and the hiss some 28 dB lower | The engine refuses a take with so few steps (`coarse`), so that neither `try` nor `bt.build` finishes; `tests/notation_test.py` |
| A pop where an instrument stops, above all near the end, when the others are already silent | sfizz stops at the last message that it is given and does not look at where the track ends: each instrument was cut dead at its last note, with no time to die away. Three that stop together before the coda were three pops. It was in every orchestra, and nobody saw it because the detector of pops looked only at how notes begin | A last message, nine seconds later, that does nothing (`take`) | The engine refuses a take that ends while it still sounds (`severed`); `tests/notation_test.py` |
| A tiny tick, now and then, just after a note begins | sfizz says one sample twice in each note, always at the same place (the first of the second block of 256 after the one where it begins), and in a steep wave it is heard | That sample is put back from its neighbours (`whole`) | `tests/notation_test.py` |
| A pop when a bow or a wind comes in again after a breath, in lines with many short phrases | The engine made that entrance gentle by bringing the sound down to a sixteenth at once, and what still rang of the phrase before was cut with it | It goes down in a tenth of a second (`gentle`) | `leaps`: each instrument, alone and whole; `try` says it and `bt.build` refuses the piece |
| Soft timpani, and the lowest soft notes of plucked double basses, that crackle while they die | Their softest samples were recorded with some hundreds of the 32768 steps, and the sound file raises them by up to 27 dB | Those samples are not used: the next ones are played softly (`CRACKLES`, `without_crackle`). Long low notes of the plucked basses marked `pp` or `p` can still do it in the samples next to those: write them `mf` with a lower `level`, which plays the good sample | `leaps` |
| A note under the range of its instrument (a tuba at G1) that breaks off after three seconds | The sample is short and its end is heard; an octave higher it holds | It is written where the instrument is at home | `leaps` |
| “no two takes are alike”, in a piece that was fine | The computer is doing too much at once, and the disk gives the samples late | It is recorded again with fewer things at once: four builds and nothing else | `play` |
| An odd instrument with no reason to be there | It was the easy one to write for | Rule 9: each one with its reason written; if the right one sounds bad, it is said | Whoever goes over it |

**All the orchestras were recorded again with these cures**, once, and every one has passed the check in `bt.build`. The simple accompaniments (`bt/render.py`) still are cut dead at their last message (`midi`); mending it there expires all of them, so they lose it when each one gets its orchestra.

A program without warnings does not mean that it sounds well: it only means that it does not have the faults of this table.

## Before anybody hears it

`try` prints it: nothing under `LOOK AT THIS`; **no entrance that startles**; every rub with the flute looked at (a leading note or a seventh is right; a held semitone is not); and the table of bars: the band a little under the flute, never more than four decibels over it, and only in the great moment. The sections must differ, and the loudest must be where the piece wants it.

Then somebody listens to it, before it is published. A machine does not hear.

## Before recording many

The same works were recorded four times in two days: for a pop, for a hiss, for a hole and for another pop. Each time the fault that had been heard was mended, everything was recorded, and the next one was waiting. So, **before changing the engine or recording more than five pieces again**:

1. **Mend the cause, and look for its relatives**: the beginning, the middle and the end of each note, of each take, of the round and of the file; and each instrument alone, since in the mix the others hide it.
2. **Record the fewest pieces that use every instrument between them** (some fifteen do; quick and slow) and go over each instrument of them **from the first second to the last**, and not only where the fault was (`leaps`, `pops`, `severed`, `coarse`, `slices`, `missing`). Look also at what stays just below each limit, and at the wave itself before saying what it is.
3. **Let somebody hear one of them**, with the seconds where it was before.
4. Only then all the others, once; and the check stays in `bt.build`, that refuses what does not pass it.
5. Compare the new recordings with the ones before: the loudness of each stretch has to be the same, or the change has to be wanted.
6. Small faults that nobody hears do not make a catalogue be recorded again: they are noted in the table above, and wait for the next time that it has to be done.

## Order

First what is most known and most worth playing on a flute, in order of importance; the tunes for the smallest come last, with fewer players at a time. Works with the accompaniment of their composer are not touched. Each piece that is done again is also asked whether it can go round (above).

| | Pieces |
|---|---|
| Written | `greensleeves`, `londonderry`, `canon-pachelbel`, `amazing-grace`, `la-manana`, `rey-montana`, `largo-nuevo-mundo`, `jesus-alegria`, `noche-de-paz`, `adeste`, `campana-sobre-campana`, `scarborough-fair`, `oda-alegria`, `nana-brahms`, `minueto-sol`, `when-the-saints`, `swan-lake-theme`, `habanera`, `blue-danube`, `allegretto-beethoven`, `emperor-hymn`, `barcarolle`, `pomp-and-circumstance`, `spring-vivaldi`, `sleeping-beauty-waltz`, `la-donna-e-mobile`, `surprise-haydn`, `toreador`, `radetzky`, `libiamo`, `papageno`, `little-night-music`, `hungarian-dance`, `william-tell`, `turkish-march`, `can-can`, `over-the-waves`, `kalinka`, `para-elisa`, `fur-elise`, `funiculi`, `santa-lucia`, `sakura`, `hava-nagila`, `korobushka`, `bella-ciao`, `arirang`, `aloha-oe`, `oh-susana`, `matilda`, `wellerman`, `marseillaise`, `daisy`, `acebo-hiedra`, `adios-liverpool`, `aguas-tyne`, `agujero-muro`, `agur-jaunak`, `alegria-soldado`, `angel-del-cielo`, `angeles-campos`, `anita`, `antorcha`, `arroyo-claro`, `auld-lang-syne`, `blaydon`, `boda-mairi`, `bonnie-dundee`, `branle-chevaux`, `buena-luna`, `buey-burro`, `buffalo-gals`, `burra-a-belen`, `cabeza-jabali`, `cae-la-nieve`, `campanita`, `canaries`, `canon-easy`, `carmanola`, `chica-atras`, `chico-suizo`, `ciudad-david`, `cock-north`, `concierto-carolan`, `connacht`, `coro-cazadores`, `cosecha`, `cripple-creek`, `cucaracha`, `cumpleanos`, `cuncti-simus`, `deck-the-halls`, `ding-dong`, `dios-os-guarde`, `droemte-mig`, `dulces-campanas`, `en-belen`, `endearing`, `first-noel`, `fisher`, `flores-edimburgo`, `fyvie`, `gatatumba`, `gaudeamus`, `gaudete`, `gloucester`, `goiko-mendian`, `golondrina`, `granaderos`, `greensleeves-easy`, `ha-nacido`, `haste-wedding`, `hator`, `hector`, `hervir-coles`, `hevenu`, `hija-sion`, `hombre-armado`, `hornpipe-marinero`, `in-dulci-jubilo`, `jarrita-marron`, `jenny-lind`, `jingle-bells`, `john-peel`, `jose-querido`, `keel-row`, `kelvingrove`, `labrador`, `lannigan`, `lavanda`, `lavandera`, `llego-mayo`, `lobo`, `maitia`, `mallow`, `mananitas`, `marcha-real`, `maria-espinos`, `mas-vale-trocar`, `mesias`, `minuet-g-easy`, `morning-easy`, `musica-acuatica`, `nanita-nana`, `nonesuch`, `o-du-frohliche`, `off-she-goes`, `oh-salvador`, `old-joe-clark`, `pavo-paja`, `peixe-vivo`, `pelirrojo`, `pello-joxepe`, `pensamientos`, `petronella`, `por-georgia`, `quieto`, `rattling-bog`, `rey-hadas`, `reyes-magos-marcha`, `rosa-silvestre`, `rosin-beau`, `san-nicolas`, `santo-dios`, `sarabande-handel`, `scotland-brave`, `scots-wha-hae`, `si-fuera-pajaro`, `silent-night-easy`, `song-of-the-birds`, `staines-morris`, `staten-island`, `stella-splendens`, `strela-do-dia`, `taberna`, `tambor-rey`, `tannenbaum`, `te-deum`, `tengo-que-irme`, `todos-los-anos`, `tres-barcos`, `tres-hojitas`, `tu-bajas`, `varmland`, `venid-ninos`, `venid-pastores`, `viento-primavera`, `viento-sur`, `virgen-lavando`, `wassail`, `wish-you-merry`, `yankee-doodle`, `ye-banks`, `zapatillas-oro`, `alondra-manana`, `camino-dundee`, `diez-peniques`, `drowsy-maggie`, `escarapela`, `garryowen`, `ha-brotado`, `marinero-borracho`, `minstrel-boy`, `planxty-irwin`, `tierra-hermosa`, `abejita`, `adios-invierno`, `alouette`, `aranita`, `arroz-con-leche`, `atardecer`, `avinon`, `barquero`, `bells-do-ring`, `bobby-shafto`, `bom-bam-beieren`, `bon-tabac`, `canto-madre`, `capucine`, `carillon-vendome`, `chinche`, `claro-de-luna`, `comadreja`, `come-to-the-grove`, `copa-arbol`, `copo`, `corderito`, `cuco-burro`, `cucu`, `dagobert`, `dodo-colas`, `duende`, `duque-york`, `eia-popeia`, `estrellita`, `farolillo`, `flowers-fair`, `fuente-clara`, `gallo-muerto`, `gato-tejado`, `gegant-pi`, `gloria-aleluya`, `granja-pepito`, `hans`, `hansel-gretel`, `hejo`, `hoedje-papier`, `humpty`, `joys-of-summer`, `llueve-pastora`, `mambru`, `martinillo`, `matarile`, `montana-vendra`, `morgens-frueh`, `naranjas`, `nick-nack`, `pajara-pinta`, `pajarito`, `pajaros`, `patitos`, `pirolito`, `pollitos`, `polly`, `ratoncito`, `row-your-boat`, `san-serenin`, `santos-faciles`, `schlaf-kindlein`, `trencito-suabo`, `tres-notas`, `vibora`, `viudita`, `zorro` |
| Written over a reduction (`bt.reband`) | `belle-qui-tiens`, `fum-fum`, and of the library of the flute `concierto-sol`, `lago-cisnes`, `bizet-carmen`, `mozart-andante`, `massenet-meditation`, `aus-liebe`, `pequenos-cisnes`, `bizet-arlesienne`, and among its *Arrangements* `bach-air`, `bach-arioso`, `bellini-casta-diva`, `brahms-hungarian-5`, `donizetti-furtiva-lagrima`, `elgar-nimrod`, `elgar-salut-d-amour`, `faure-pavane`, `gossec-gavotte`, `grieg-solveig`, `hoffstetter-serenade`, `marcello-adagio`, `mascagni-intermezzo`, `massenet-elegie`, `mozart-ave-verum`, `mozart-clarinet-adagio`, `rachmaninoff-vocalise`, `rameau-sauvages`, `ravel-pavane`, `rimsky-bumblebee`, `tarrega-gran-vals`, `vivaldi-winter-largo` |
| With their piano for good, since that is what they were written for | the other *Arrangements*: what Chopin, Debussy, Satie, Schumann, Liszt, Joplin and the others wrote for the piano alone; songs and pieces with a piano (`glinka-lark`, `monti-csardas`, `saint-saens-swan` with its two, `bach-gounod-ave-maria`); the counterpoint for a keyboard. And those that were arranged for a small band from the beginning: `callado-flor-amorosa`, `franck-bearnais`, `franck-creuse`, `ivanovici-danube`, `jessel-wooden-soldiers` |
| Without a band, and why | *Warm-ups*, that are exercises; the rounds and duets for two flutes (`round-five-notes`, `round-three-notes`, `round-merry-lay`, `clock-round`, `london-bridge`), where the other voice is the company |

Move a piece to *Written* in the same commit that adds its file. The app knows them by that file: they have *With an orchestra* on their page and in the filter *Accompaniment* (`orchestra` in the index).

`para-elisa` is its first page, for who begins, and `fur-elise` the whole work. `blue-danube` stays with the theme of the first of its five waltzes, `allegretto-beethoven` with its theme: the whole works would be other pieces.

## Recordings whose pulse still moves

All the accompaniments of our own are going to be recorded again, little by little, and each one leaves with three things done: **a better band**, **the answer to whether it goes round**, and **a still pulse**. These 48 are the ones that still slow down in the middle; take each out of the list in the commit that records it again (`bt.check` knows them too: error `pulse`).

The *Concert songs* keep the piano of their composer and do not go round: they only have to be recorded again.

- **Concert songs** (42): `a-la-musica`, `acorde-perdido`, `caminar`, `cancion-marinero`, `cancion-mayo`, `cancion-pastor`, `canto-caminante`, `dedicatoria`, `diva-imperio`, `domingo`, `doncella-lodi`, `eres-el-reposo`, `flor-de-loto`, `flores-primavera`, `golondrinas-brahms`, `habanera-viardot`, `herrero`, `je-te-veux`, `junto-al-mar`, `lorelei`, `marmota`, `nana-arroyo`, `nana-cornelius`, `nana-escocesa`, `no-guardo-rencor`, `noche-de-luna`, `nogal`, `nunca-dijo`, `organillero`, `pastoral-haydn`, `pescadora`, `rosas-palidas`, `saludo-manana`, `serenata-schubert`, `serenata-shakespeare`, `si-amas-belleza`, `suenos-wagner`, `tras-un-sueno`, `trucha`, `una-nota`, `venecia`, `violetas`
- **Christmas** (4): `arbol-navidad`, `estrella-belen`, `noel-holmes`, `tres-reyes`
- **Songs of the world** (2): `fado-coimbra`, `trigueira`
