# Games

Built on 2026-12-27, asked for by the owner: rhythm games in which every note is tapped on the screen, and the fun of the guitar games. The game by ear is in [by-ear.md](by-ear.md).

## What was agreed

- **With the real works**, whole, and their band if they have one: whoever plays with *Greensleeves* ends up knowing it. Nothing has to be prepared for each piece; the notes are the ones of its melody.
- **What is tapped is what is written.** The notes that come down have their name or their figure, and higher is further to the right.
- **What is missed is not heard.** The melody goes down when a note gets away and comes back with the next one that is hit. There is no other punishment: a work always gets to its end.
- **Nothing flashes.** What is hit fades; with the system set to less movement, there are no sparks either.

## Where they are

They were behind three doors, and nobody found them. `ui/GameCards.vue` has the two that are played with real works, each with a picture of itself (`assets/games`): in the first page of the library, in the class, in the page of each work, with that work, and among the songs of the children. `screens/Games.vue` (`route.games`) has all of them together, and the last ones that were played.

## The rain of notes

`screens/Hero.vue`, with the rules in `core/hero.ts` and the drawing in `ui/rain/`.

| Way | Lanes | Notes |
|---|---|---|
| Only the rhythm | The whole screen is one button | Every note |
| Easy | 3 | At the most two in a second, the ones on the beat first |
| Normal | 4 | Nearly all |
| Hard | 5 | Every note |
| Survival | 4 | Every note, and beats between them, round and round, while there are lives left |
| With your instrument | 5 | Every note, and nothing is tapped: it is played |

- **Lanes.** Each note goes where it is between the lowest and the highest of the nine around it, but it always moves as the melody does: up is to the right, a repeated note stays.
- **Survival.** A tune that is lovely to play may be dull to tap: a note each half a second. What is fun in the games of the guitar is the maze of what comes, and that is made here for each work.
  - **The dance** (`core/dance.ts`). Beats, which are pearls without a name, are put between the notes, on the fractions of the bar where the band plays. Two lanes are of each hand, and everything goes in figures: trills, zigzags, stairs, a hand that holds while the other one dances. A phrase of four bars has one rhythm and one figure, which comes again, comes the other way round in the third bar, and is broken in the fourth: it is seen coming, and learnt. No hand is ever asked for more than it can do, and the same work has always the same dance. A beat that is missed does not silence the melody.
  - **Without an end** (`core/survive.ts`). The work goes round and round, with no gap. Something that gets away takes one of five lives, and for a second and a half nothing else does; a whole phrase gives one back. A level lasts a turn, or some forty seconds if the work is long, and two are gone up at once if nothing got away. Each level makes the next turn 3 % faster, and after the sixth, which has the last dance, 6 %. The stars are for levels 3, 5 and 7.
  - Its clock is that of the player, and not that of the recording, which begins again in each turn and changes its speed. The notes are put on the road phrase by phrase, five seconds before.
  - What the faster turns need is got ready while the first one is counted in. If it is not there, they go at the same speed.
- **Again.** The theatre stays, and only goes back to its beginning (`Hall.rewind`): a tablet that had to make another one ended up with the flat road. And where it has gone well once, the trial does not take it away until the app is closed.
- **What gets away** makes the tune softer, but does not take it away: many bands can hardly be heard on the speaker of a phone, and some works have none.
- **When.** The moment of a touch is that of its event, and not that of the frame after it. `Run` learns how late the taps come as a rule (loudspeakers, fingers) and takes it off, so nobody has to calibrate anything. But **if the user has set the delay of the speaker, it is that one and no other**: nothing is learnt, nothing is looked for and nothing is offered, neither with fingers nor with the instrument. There, only what the microphone takes is found out, the first time.
- **The score, above.** A roll of paper goes from one wooden roller to the other with the whole work on one line (`ui/rain/line.ts` engraves it, `ui/rain/Roll.vue` moves it). What sounds is under the needle, in a ring, and each note has the colour that it has on the road, so that one learns to read while tapping. It can be put away.
- **The theatre** (`ui/rain/hall.ts`). The road is the neck of an instrument, with a string for each lane and a fret on each beat; it goes through an opera house towards the stage, where whoever wrote the work is, with other composers in the boxes. The lamps go up with the streak, slowly: nothing flashes.
  - `tools/blender/theatre.py` makes one bay, the chandelier and the stage from nothing, and works out their light, which is kept in the corners of the mesh, a channel for each kind of lamp. There is no lamp in the scene, and so it is cheap: 60 frames a second with 400 000 triangles, and the reflection of the floor, which is the hall drawn again upside down with the mesh of few triangles (`light.py` makes it from the other: a fifth of them).
  - It was made on a good computer, and a tablet could not do with it. There are five steps (`RUNGS`): all of it; fewer pixels and triangles; no reflection; and two in which **the hall stands still**: it is photographed twice, dark and lit, the lamps go up by mixing them, and only the road is drawn (30 000 triangles instead of half a million, and it is hardly noticed). Before the music each step is tried on the device (`warm`), beginning with the best; if later it cannot keep up, it goes down one, and begins there the next time. If not even the last one will do, the road is drawn flat. The user can ask for the hall that moves or the one that is still.
  - The jumps of a phone were none of that. What is made on the way is a jump: every enamel, note and program is ready before the music, and whoever is in the boxes is a number, not another material. What Vue makes again in each picture (points, progress) is written by hand. On the page over the canvas there are no filters, and nothing fades inside an `svg`: each note of the stave is a layer of its own. And the picture is drawn for its own moment (`requestAnimationFrame` gives it), not for the one in which its turn comes.
  - A device so slow that its pictures took over 50 ms was the one that was never helped: they were taken for accidents, and left out of the mean. Without a graphics card, or with the theatre put away, the road is drawn flat (`ui/rain/flat.ts`). If the card is taken away in the middle, the game stops, and goes on with a new one.
- **To crush them has to feel good.** The rings are holes, with depth (`crush.ts`). What is hit is flattened against its ring, breaks into its own enamel and is swallowed. A long note charges while it is held (`energy.ts`): the light goes up its tube, and an arc closes around the ring. It makes no noise of its own: it was tried, and what one wants to hear is the music.
- **Nothing covers what comes.** What each note was (“Spot on!”, “A little late”) is said for less than a second over its ring, or at the sides if there is only one lane (`Tally.vue`).
- **What is hit falls on a stave** under the keys (`Stave.vue`), where the score has it, with its colour and the name that it has there, D sharp and not E flat: one learns to read without noticing. It is not there if there is no room for it.
- **With one lane, the figure is on the coin**, as the name is in the others. Stems standing on it looked like sticks.
- **Points.** 100 for an exact note and 60 for a near one, times up to four with a streak; a long note gives more while it is held, and 50 if it gets to its end; four bars without a gap, 500, and a gold star on the score. Stars: half of the notes, 80 % and 95 %.
- **The end** (`Finale.vue`) says where the points come from, a line after another, over a roll; then a chord for each star, and the hall claps as much as it was. Without stars the lamps go down, and a trombone gives up. Meanwhile one goes along the road until the stage. `python -m bt.ending` makes the four recordings, from VSCO 2 and two applauses, all CC0, and their moments are those of `TIMES`. A tap goes straight to the stars, and the music can be turned off. What the app has to say waits until the game is left (`hush`).
- **With the instrument** (`PLAY` in `core/hero.ts`, `audio/catch.ts`). Each note is played when it gets to its ring, and the microphone says which ones have sounded; the melody is not heard, because it is the player's. A note breaks about a tenth of a second after it begins, which is what it takes to know which one it is, but what counts is when it began. Above, what is being heard. It needs no exact beginning: what is asked is to be there with the right note. Headphones are the best; with a loudspeaker some notes are not heard under the band.
- **On stopping** it goes on from the beat before, after a count, and what was hit stays hit.
- A work for one flute has no band: a soft click keeps the time, because what is missed is not heard, and then there would be nothing. In a duet, the other voice is the band (`audio/bring.ts`).
- Works with several movements are not here yet: each movement is.
- With keys too: the space bar, or `D F J K`.

## The score in the wind

Built on 2026-12-28: `screens/Wind.vue`, with the rules in `core/wind.ts` and the room in `ui/wind/`. A real work sounds and never stops. The wind has torn its page, and its pieces are on the floor: one listens, and touches the one that is sounding. What is learnt is to follow a score by ear without getting lost, and it asks for no speed and hardly any reading to begin with.

| Way | On the floor | Pieces |
|---|---|---|
| Breeze | 3, as unlike as there are | Two bars or more, 5 s at least |
| Wind | 4 | Two bars or more, 4 s |
| Gale | 5, two of them from another work | Two bars or more, 4 s, the most alike |
| Storm | 5, one of them from another work | One bar if it lasts 2.4 s, the most alike |

- **How it is torn.** So many bars as it takes to last that, by fours rather than by threes; the notes before the first bar go with it; and as many as it takes for nearly every piece to have three notes. A piece with fewer than three notes is on the page from the beginning: nobody could recognise it.
- **What sounds the same is the same.** Of two pieces with the same notes at the same moments, either is right, and they change places if they have to.
- **The next two are always on the floor.** When the work has no more pieces to put there, some come from another one, of the same key and beat: the last piece would be found without listening.
- **There is time.** A piece can still be placed for a good part of the following one, and then the wind takes it. There are no lives, and the work always gets to its end. A wrong touch only takes a little from the stars.
- **The first time, the first piece goes by itself**, with its notes in red as they sound; the second one ends up stirring if it is not found. In the breeze, all of them do.
- **The tune is heard**, with the voice of the guide and as loud as the band: without it nobody could know which piece it is.
- **When it is over**, the page, with its gaps. It sounds from wherever it is touched, and the gaps can be tried again, from the piece before each one. The best result is how much of the page was put together (`<piece>:wind-<way>` in `profile.games`); the stars are those of the first try.
- **What moves is optional**, here and on pausing: the wind and the light, and the noise of paper. With the system set to less movement, the pieces go straight to their place.
- With keys, the numbers of the pieces.

## The machine of rhythms

`screens/Beats.vue`, with the rules in `core/ribbon.ts`, the music in `core/patterns.ts` and the drawing in `ui/ribbon/`. Until 2026-12-29 a rhythm came, was read, tapped after a count, and judged; the owner asked for music that does not stop.

- **A ribbon of paper** goes by, bar after bar, and each note is struck when it gets to the mark. The notes are as far from each other as they are long, so the ribbon goes at one speed: that is why it is drawn here (`Bar.vue`) and not by the engraver.
- **One slip in a bar is forgiven**, and two take one of four lives. The pattern that got away comes again twice before the next level, with a flag that says so. Eight bars without a slip give a life back.
- **What grows is the rhythm, and not the hurry.** It got quicker with each level and the bars were invented by chance; the owner had no time to read them, and there was nothing to learn in them. Then each level was one new figure, from crotchets on, and that was dull. Now **a level is a rhythm that everybody has heard**: the can-can, five knocks at the door, the clapping of a stadium, the Fifth of Beethoven, the minuet, the gallop, the conga, the habanera, the clave of the son, swing, the polonaise, the bossa nova… A phrase of one or two bars, with long and short notes from the first level on.
- A phrase is played twice, then its cousin twice, and then they are joined and closed with a third one (`AABBABC`). The speed is that at which one can still read, and it does not go up; there are three to choose from.
- **What was learnt comes back**: every fourth level has nothing new, and mixes patterns of the ones before, the very same ones. After the last figure all of them do, and each bar changes.
- The name of the rhythm is said on the ribbon, and how many times each phrase comes. Most levels have two rhythms, one of which is chosen by chance, so games are not the same.
- **What comes next** is always seen under the ribbon, whole, to get ready for it.
- One may begin with the level one has got to, or a few before.
- After a rest it begins again from the same bar, with its count.

## The circles of rhythm

`screens/Slices.vue`, `core/slices.ts` and `ui/slices/`. An idea of the owner, from an exercise of schools: each circle is a beat, cut in slices as large as its notes are long, and beside it, how it is written. It is struck for four beats, and then comes the next one.

- **The queue.** The next four are always seen, as in Tetris, and one gets ready for them. The one that comes down gets to its place exactly with its beat.
- Nine figures, which come in one by one, each level (four circles) a little quicker. One of the four beats may go wrong.
- A hand that goes round shows where the beat is inside the circle; it may be put away, and so may the slices, and then only the figures are read.
- It is struck anywhere: to aim at each slice would be a test of aim.

Both share `ui/pulse.ts`: a metronome without an end, whose ticks are written a little before they sound, and the clock against which touches are measured. How late the touches come is learnt while playing, as everywhere.

## The drum

`ui/Drum.vue`, wherever a rhythm is tapped: a drum or a tambourine (`ui/drums.ts`, chosen in the settings), both drawn by the owner with Gemini. The skin gives where the finger falls, two waves leave from there, and a light grows as far as the rim for as long as the note lasts. It sounds in the very moment of the touch (`strokes`, by the quick way out, `audio/quick.ts`): two short strokes of each, from VSCO 2 CE, kept as wav because an mp3 begins late. Through a wireless speaker it would come after the finger and lead astray, so there it is silent; and there is a switch. **Only the strike counts**, not how long the finger stays: see [training.md](training.md).

## Where they are

In the exercises, in the class and in the page of each piece. For children, a big button in their library.

## Left for later

- Works with several movements, and duets between two people on the same screen.
