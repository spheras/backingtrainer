# Games

Built on 2026-12-27, asked for by the owner: rhythm games in which every note is tapped on the screen, and the fun of the guitar games. The game by ear is in [by-ear.md](by-ear.md).

## What was agreed

- **With the real works**, whole, and their band: whoever plays with *Greensleeves* ends up knowing it. Nothing has to be prepared for each piece; the notes are the ones of its melody.
- **What is tapped is what is written.** The notes that come down have the shape of their figure, and higher is further to the right.
- **What is missed is not heard.** The melody goes down when a note gets away and comes back with the next one that is hit. There is no other punishment: a work always gets to its end.
- **Nothing flashes.** What is hit fades; with the system set to less movement, there are no sparks either.

## The rain of notes

`screens/Hero.vue`, with the rules in `core/hero.ts` and the drawing in `ui/highway.ts`.

| Way | Lanes | Notes |
|---|---|---|
| Only the rhythm | The whole screen is one button | Every note |
| Easy | 3 | At the most two in a second, the ones on the beat first |
| Normal | 4 | Nearly all |
| Hard | 5 | Every note |

- **Lanes.** Each note goes where it is between the lowest and the highest of the nine around it, but it always moves as the melody does: up is to the right, a repeated note stays.
- **When.** The moment of a touch is that of its event, and not that of the frame after it. `Run` learns how late the taps come as a rule (loudspeakers, fingers) and takes it off, so nobody has to calibrate anything. The delay of a Bluetooth speaker comes from the settings, as in the stand.
- **Points.** 100 for an exact note and 60 for a near one, times up to four with a streak; a long note gives more while it is held. Stars: half of the notes, 80 % and 95 %.
- **On stopping** it goes on from the beat before, after a count, and what was hit stays hit.
- Works with several movements are not here yet, nor those without a band.
- With keys too: the space bar, or `D F J K`.

## The machine of rhythms

`screens/Beats.vue`, over `core/rhythm.ts`, the one of the exams. A bar comes, it is read, and it is tapped after the count. Each one right counts, they get harder, and there are three lives.

## Where they are

In the exercises, in the class and in the page of each piece. For children, a big button in their library.

## Left for later

- **Playing the rain with the instrument**, through the microphone, instead of tapping it. The follower of `audio/` already hears notes as they are played, but it has to answer within a tenth of a second, and without headphones the band gets in. First, a test with a real flute.
- Works with several movements, and duets between two people on the same screen.
