# Make a library of pieces

Tutti Academy comes with its own pieces. It can also open the ones that you make: you put them on a web page of yours, you tell people its address, and they add it to the app. That is a **library**. Nobody has to give you permission, and it costs nothing.

This guide is for musicians. You do not need to know how to program, nor to have used GitHub before. If you can already export a score from your music program, count on an afternoon for the first library and a few minutes for each piece after that.

1. [What you need](#1-what-you-need)
2. [Start your library](#2-start-your-library)
3. [Put a piece in](#3-put-a-piece-in)
4. [Build it](#4-build-it)
5. [Try it on your computer](#5-try-it-on-your-computer)
6. [Publish it](#6-publish-it)
7. [Add it to the app](#7-add-it-to-the-app)
8. [Change it later](#8-change-it-later)
9. [What you may publish](#9-what-you-may-publish)
10. [When something goes wrong](#10-when-something-goes-wrong)
11. [Reference](#11-reference)

## 1. What you need

- **Your scores in MusicXML.** MuseScore, Sibelius, Finale, Dorico and others export it: look for *Export* and choose *MusicXML*. Both `.musicxml` and `.mxl` will do. A PDF will not: the app has to know which notes there are.
- **An mp3 of the accompaniment**, if you want one. Without it the app opens the score just the same, for playing alone. Duets do not need it: the app plays the other voice.
- **Python**, a free program that runs ours. Download it from [python.org](https://www.python.org/downloads/) and install it. On Windows, tick the box **Add python.exe to PATH** on the first screen.
- **Our program**, a single file: open [library.py](https://github.com/tutti-academy/tutti-flute/blob/main/library.py) and press the button that downloads it (*Download raw file*).

## 2. Start your library

Make an empty folder, for example `music` in your documents, and put `library.py` inside. Now open a terminal in that folder:

- **Windows**: open the folder, click on the address bar, write `cmd` and press Enter.
- **Mac**: open *Terminal*, write `cd ` (with the space), drag the folder on top and press Enter.

Write this and press Enter:

```
python library.py new my-library
```

(On a Mac or Linux it is `python3` instead of `python`, here and in the rest of the guide.)

It asks you four things, and leaves a folder `my-library` with this inside:

```
library.txt      who you are and what the library is called
library.py       a copy of the program
pieces/          where your scores go
```

Open `library.txt` with any text editor (Notepad, TextEdit) and read it: it explains itself. From now on, open the terminal in `my-library`, or just double-click `library.py`.

> **Two things are for ever.** The line `id:` in `library.txt`, and the names of your score files. The progress of the people who practise with your pieces hangs from them. The title of a piece can be changed whenever you like.

## 3. Put a piece in

Everything about a piece goes in the folder `pieces`, in files **with the same name** and different endings. Only the first one is compulsory:

| File | What it is |
|---|---|
| `minuet.musicxml` | The score. The part to be played has to be the first one |
| `minuet.txt` | Title, composer, where it comes from… |
| `minuet.mp3` | The accompaniment, **without** the solo instrument |
| `minuet.bars.txt` | The second at which each bar begins, if the tempo is not steady |
| `minuet.guide.mp3` | The solo instrument on its own, as long as the accompaniment |
| `minuet.sample.mp3` | Some twenty seconds to know what it is about. Without it, the beginning is taken |
| `minuet.2.musicxml` | The second voice of a duet |

### The score

- **Concert pitch.** The app needs the notes as they sound, and transposes by itself for a clarinet or a saxophone. In MuseScore, turn on *Concert pitch* before exporting. The program tells you if you forget.
- **Repeats are played.** `library.py` writes them out one after another, first and second endings included, *D.C.* and *D.S.* too. Your recording has to play the same ones.
- **The first part is the one that is read.** If your score also has a piano, put the solo instrument at the top, or export only that part.

### The page of the piece

`minuet.txt` is plain text: a name, a colon and what it is. Copy `example.txt`, which is there for that.

```
title: Minuet in G
subtitle: From the notebook for Anna Magdalena Bach
composer: Christian Petzold
about: It dances in three. Lean on the first beat of each bar and let the other two go.
rights: Work in the public domain (1725). Typed by me from the manuscript.
licence: CC0-1.0
bpm: 104
starts: 0.6
```

`rights` is the only compulsory line, and it can also be written once for all in `library.txt`. All the others are [in the reference](#the-lines-of-a-piece).

### The recording

The app moves the cursor over the score while your mp3 plays, so it has to know where each bar falls. There are two ways:

**The tempo is steady** (it was recorded with a click, or comes out of a program). Two lines are enough: `bpm`, the beats per minute, and `starts`, the second at which the first bar begins. If there is a count-in or a silence, `starts` is where they end.

**The tempo moves** (people playing, a ritardando at the end). Then the bars are marked one by one, and there is a comfortable way of doing it, with [Audacity](https://www.audacityteam.org/), which is free:

1. Open the mp3 and press play.
2. At the beginning of each bar, press **Ctrl+M** (**Cmd+.** on a Mac) and then Enter. Count the repeats too.
3. If one went wrong, drag it to its place.
4. *File*, *Export Other*, *Export Labels*, and save it as `minuet.bars.txt`.

You can stop marking when the tempo becomes steady: the rest goes on like the last bar. One more mark, where the last bar ends, makes the ending exact.

Export the mp3 at 160 kbps. It has to be under 20 MB and 20 minutes.

### The guide

People can ask to hear the solo as well. For a flute the app plays it by itself, from the score. For other instruments, and above all for low ones, record it and leave it as `minuet.guide.mp3`: the same length as the accompaniment, and nothing else in it.

### Duets

Put each voice in its own file, `duet.musicxml` and `duet.2.musicxml`, with the same bars. No mp3: whoever plays chooses a voice, and the app plays the other.

### A teacher

A library can also bring somebody who teaches with it: a face, a course, advice for each piece. That is another guide: [Make a teacher](make-a-teacher.md).

### Works in several movements

Call them `sonata-1`, `sonata-2`, `sonata-3`, and give them all **the same title**. The app shows a single card and plays them one after another. To say something about the whole work, write it in `library.txt`: `work.sonata: Written in 1724…`

### In more than one language

Write in the language you want, and say which one in `library.txt` (`language: fr`). If you want to add another, repeat the line with its code: `title.es:`, `about.es:`. It is optional, and whatever is missing is shown in the first language. The app itself speaks English and Spanish, so those are the two that are of use today.

## 4. Build it

```
python library.py build
```

It goes over each piece, tells you what is wrong and how to put it right, and leaves everything in a new folder, `site`:

```
ok     minuet: 92 s, level 2, 32 bars
WRONG  gavotte: gavotte.bars.txt: 40 marks for 48 bars (with the repeats)…
```

While something is wrong, `site` stays as it was. When all is well, it says how many pieces there are and how much they take.

The program works out the level, from 1 (first notes) to 5. If you do not agree, write yours: `level: 3`.

## 5. Try it on your computer

```
python library.py try
```

Leave that window open. In **Chrome or Edge, on the same computer**, open [Tutti Academy](https://tutti-academy.github.io/), go to *Settings*, *Libraries*, *Add a library*, and write `localhost:8000`. If the browser asks whether the page may reach this computer, say yes.

Play every piece from beginning to end, and look at:

- Does the cursor go with the music **at the end**, and not only at the beginning? If it drifts, the `bpm` is not exact or a repeat is missing.
- Does it start where it should? If the cursor is always early or late by the same amount, change `starts`.
- Can the score be read well? What is untidy in your music program will be untidy here.

If you change something, build again, and in the app press *Look for new pieces* on the page of the library (the button with three dots).

## 6. Publish it

These are the steps for GitHub, which is free and works well for this. Any other web space will do if it meets [two conditions](#another-web-space).

1. Make an account at [github.com](https://github.com/signup). Your user name will be part of the address.
2. Press **+**, at the top right, and *New repository*. Give it a short name without spaces, for example `flute-duets`. Leave it **Public**, tick *Add a README file* and press *Create repository*.
3. Press *Add file*, *Upload files*. Open the folder `site` on your computer, **select everything that is inside it** and drag it to the page. It has to be what is inside, not the folder itself.
4. Wait until everything has gone up and press *Commit changes*.
5. Go to *Settings*, *Pages*. Under *Branch* choose `main`, leave `/ (root)` and press *Save*.
6. Wait. The first time it takes up to ten minutes.

If you use git, there is a shorter way: keep the whole folder in the repository, not only `site`, and let GitHub build and publish it each time you change something. Copy [publish.yml](https://github.com/tutti-academy/tutti-flute/blob/main/.github/workflows/publish.yml) into `.github/workflows`, and in *Settings*, *Pages*, choose *GitHub Actions* as the source. That is how [tutti-flute](https://github.com/tutti-academy/tutti-flute) works.

Without git, GitHub takes 100 files at a time on that page: with more than some twenty pieces, drag the folders in several goes, and leave `index.json` and `library.json` for the last one.

Now see that it is right, from the terminal:

```
python library.py check your-name/flute-duets
```

It looks at the published library as the app will. “Everything is right” means that you can tell people about it.

## 7. Add it to the app

*Settings*, *Libraries*, *Add a library*, and write `your-name/flute-duets`. That is all that you have to tell people. (The complete address, `https://your-name.github.io/flute-duets/`, works too, and shows a page that explains what it is.)

Before adding it, the app shows who makes it, under which licence and how many pieces it has. Afterwards the pieces appear in the library with the rest, in a row with the name of yours. Each person can switch it off or remove it. In the children's mode it is only seen if a grown-up allows it, and only the pieces with `children: yes`.

## 8. Change it later

Put the new pieces in, or correct the old ones, build, and upload what is inside `site` again: GitHub replaces what has changed. The app looks for news once a day, and whoever cannot wait has **Look for new pieces** in Settings, Libraries.

- **Take a piece away.** Delete its files from `pieces`, and build. It is no longer offered, and what people had practised with it is kept.
- **Take it away from everybody**, because it should not have been published. Do the same and write in `library.txt`: `withdrawn: minuet`. The app deletes it from the devices when it next looks.
- **Move to another address.** Publish the library in the new one with the same `id`. In the old one, write `moved: https://the-new-address/` in `library.txt`, build and upload. The app tells people, and they decide.
- **Take works from another library**, because they are also for your instrument. Do not copy them: name them in `library.txt`, with the id of that library before each one, and in as many lines as you like if they begin with a space: `also: btmusicbooks:telemann-canon-1, btmusicbooks:satie-gymnopedie-1`. Whoever has both libraries and learns with your teacher sees them among yours. The music stays where it is, and so do its corrections and the progress of whoever plays it on both instruments. A work in several movements is named whole.
- **Lost the folder?** Everything but the names in `library.txt` can be made again. The `id` is in `library.json`, in your published library: copy it.

## 9. What you may publish

You answer for what you publish. It is easier than it looks if you ask three questions about each piece:

1. **Who wrote the music?** In most countries it is free seventy years after the death of its author (longer in some). A tune that nobody remembers the author of is free too. Film, pop and most jazz is **not**, even in your own arrangement.
2. **Whose is this edition?** An old work in a modern edition may be protected. Copy from an old one, or from the manuscript, and never the fingerings, the breaths or the comments of a modern editor. If you typed it yourself from an old edition, it is yours to give.
3. **Whose is the recording?** You need to have made it, or permission from who did. An accompaniment found on the internet, or the one that comes with a book, is not yours. If you made it with sounds from others, say which ones in `credits`.

Write the answers in `rights`, in your own words. Everybody will read them under the piece.

Then choose what others may do with it:

| `licence` | It says |
|---|---|
| `CC0-1.0` | Do as you like |
| `CC-BY-4.0` | Do as you like, saying that it is mine |
| `CC-BY-SA-4.0` | The same, and what you make with it has to be as free |
| `CC-BY-NC-4.0` | Saying that it is mine, and not to make money |
| `LicenseRef-Public-Domain` | It belongs to nobody |
| `LicenseRef-With-Permission` | It has an owner, who lets me publish it here. Say who, in `rights` |

`contact` is where people write if something is wrong, and **everybody sees it**. An address of your own is not needed: the page *Issues* of your GitHub repository will do (`https://github.com/your-name/flute-duets/issues`).

## 10. When something goes wrong

| What you see | What it usually is |
|---|---|
| `python` is not recognised | Python was installed without the box *Add to PATH*. Install it again, or write `py` instead of `python` |
| *“name” is still to be written* | There are still words to replace in `library.txt` |
| *it is not MusicXML* | It was saved in the format of the music program (`.mscz`, `.sib`). Export it |
| *it is written for a transposing instrument* | Turn on *Concert pitch* and export again |
| *it is not an mp3* | It is a `.wav` or `.m4a` with its name changed. Export it as mp3 |
| *with those times the score ends at…* | The `bpm` is wrong, or the recording leaves out a repeat |
| *40 marks for 48 bars* | The repeats have not been marked |
| *There is no library at that address* | GitHub has not finished yet; or the folder `site` was uploaded instead of what is inside; or *Pages* is not on |
| *It is not well made* | Something was left halfway when uploading. Upload it again, and use `check` |
| *It does not answer* | There is no connection, or that web space does not let the app read it (below) |
| The new piece does not appear | The page of the library, *Look for new pieces*. GitHub may take ten minutes |
| The cursor drifts away | The tempo moves: mark the bars |

If you do not find it here, [ask us](https://github.com/tutti-academy/tutti-academy.github.io/issues), with the address of your library.

## 11. Reference

### The lines of a piece

| Line | |
|---|---|
| `title`, `subtitle`, `composer` | Without them, those of the score are used |
| `about` | Two or three sentences for whoever is going to play |
| `collection` | To put together pieces of the library: `Easy duets` |
| `form` | If it is counterpoint, how its voices go together: `two voices`, `canon`, `fugue` or, for the rest, `counterpoint`. Several, with commas |
| `rights` | Where the music comes from and why it may be published. **Compulsory**, here or in `library.txt` |
| `licence`, `credits`, `source` | The licence, who else took part, and the page it comes from (`https://…`) |
| `level` | 1 to 5. Without it, it is worked out |
| `children` | `yes` if it can be offered in the children's mode |
| `bpm`, `starts` | Beats per minute, and the second of the recording at which the first bar begins |
| `beat` | What the metronome counts, in quarter notes: `1.5` for a dotted quarter. Without it, it comes from the time signature |
| `key` | `G major`, `B♭ minor`. Without it, it comes from the score |
| `instrument` | In English: `Flute`, `Clarinet`, `Trumpet`… |
| `with` | Who accompanies, with commas: `Piano, Cello` |
| `colours` | Three for the cover, from dark to light: `#12343b #2c7a7b #ffb454` |
| `mood` | What floats on the screen, for those who want it: `fireflies`, `stars`, `snow`, `petals`, `bubbles`, `confetti`, `sparks` or `none` |

A line that begins with a space goes on with the one above. A line that begins with `#` is a note to yourself.

### What another program knows

If the score comes out of a program of yours, `minuet.more.json` may say what cannot be read in the score. All of it is optional:

- `map`: `{"q": […], "t": […]}`, quarters, and the second at which each one sounds. It takes the place of `bars.txt`.
- `played`: what sounds, with its ornaments and its short notes, for each voice: `[[quarter, length, pitch, strength], …]`.
- `band`: what the others play: `[[instrument, quarter, length, pitch], …]`.
- `swing`: `true` if the quavers are.
- `traits`: what the score asks for, measured by the app itself (`app/scripts/measure.mjs`), so that it can be compared with the others. Without it, the app goes by the level.

### Another web space

It has to be `https`, and it has to let other pages read its files: the header `Access-Control-Allow-Origin: *`. GitHub Pages does both by itself. Google Drive, Dropbox and the like do not work. `python library.py check https://…` tells you.

### Limits

Each score, 3 MB. Each mp3, 20 MB and 20 minutes; the sample, 1 MB. A library, 3,000 pieces. GitHub Pages gives 1 GB for each repository, and its upload page takes files of up to 25 MB.

### An example

[tutti-flute](https://github.com/tutti-academy/tutti-flute) is a real library made with this guide: the one of our first teacher. Look at its [library.txt](https://github.com/tutti-academy/tutti-flute/blob/main/library.txt) and at its folder [pieces](https://github.com/tutti-academy/tutti-flute/tree/main/pieces), and see [what comes out](https://tutti-academy.github.io/tutti-flute/).

### For programmers

What `library.py` leaves in `site`:

```
library.json      who makes it, licence, languages, and a mark that changes with the lists
index.json        one card for each piece
es.json …         the texts in each of the other languages (optional)
<piece>/          piece.json  score.musicxml  [score2.musicxml]  [backing.mp3]  [guide.mp3]  [sample.mp3]
teacher/          teacher.json  [es.json …]  [lessons-1.json …]  face.webp  [….webp]  [voice.mp3]  [line.mp3]   (optional)
```

The pages of the lessons of a teacher are the heaviest thing there is, so `build` takes them out of `teacher.json` and leaves them by levels, `lessons-1.json` to `lessons-5.json`, each with its translations: the app brings a year when its first lesson is opened. In your folder it is all together, and there is nothing to do.

The rules are JSON Schemas, and they are inside `library.py` (`python library.py schemas FOLDER` writes them down): the app applies those very rules to whatever it opens. If you make libraries with a program of your own, `python library.py check` is what decides. Tutti Academy's own pieces are published in this same format.

What does not fit the rules is not opened: a piece that is wrong is left out, and the rest of the library works. Fields that the app does not know are ignored. `schema` is 1, and will only go up if a change would leave the apps that are already installed unable to read a library.
