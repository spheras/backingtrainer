<img src="docs/icon.png" alt="" width="120" align="right">

# Tutti Academy

A music academy in your pocket: choose a teacher, read the score, and a real accompaniment plays with you. The first teacher, Aurelia, teaches the **transverse flute**; others will bring their own instruments.

**Try it: <https://tutti-academy.github.io/>** (phone, tablet or computer; it can be installed and works offline)

- Real music notation, with a cursor that never loses the music, at any speed and without changing the pitch.
- Almost 300 pieces so far: studies, works for flute alone, duets, sonatas, songs with their original piano, and tunes from many countries. Only music in the public domain, in old editions or in new ones whose licence lets it be shared. A few of those may not be sold, and say so.
- Loops that speed up by themselves, metronome, count-in, tuner, a guide flute that is played live, statistics of what you practise, and a teacher, if you want one: she prepares a class for the minutes you have, follows a course of 35 units, listens, decides what to repeat and sets homework.
- It can listen to you through the microphone and mark which notes came out different. The sound never leaves your device.
- A mode for children, and your own MusicXML files, with or without audio.
- In English and Spanish. No account, no server, no adverts.

It is a Progressive Web App written in TypeScript and Vue, with [Verovio](https://www.verovio.org) for the engraving and [Signalsmith Stretch](https://signalsmith-audio.co.uk/code/stretch/) for the change of speed. The pieces come out of a small factory in Python that arranges, plays and checks them.

## Run it

You need Node 22 or later.

```sh
cd app
npm install
git archive origin/gh-pages:content --prefix=content/ | tar -x -C public   # the published pieces: they are not in this branch
npm run dev
```

The microphone and the change of speed only work on `https` or `localhost`. On Windows, `open-app.cmd` builds the app and serves it over https to the devices of your wifi.

| | |
|---|---|
| `npm run build` | types and production build, in `app/dist` |
| `npm run test` | unit tests |
| `npm run lint` | ESLint and Prettier |
| `python tests/app_e2e.py [scenario]` | uses the built app as a person would (needs Playwright and Chrome) |

## Where things are

| | |
|---|---|
| `app/` | the app |
| `tools/` | the factory: from a melody or an old edition to a finished piece |
| `docs/architecture.md` | how the app works, and the traps it avoids |
| `docs/catalogue.md` | how to add pieces, and where their music may come from |
| `docs/make-a-library.md` | how to publish your own pieces and add them to the app, step by step and without programming |
| `docs/design/` | research and proposals |
| `CLAUDE.md`, `.claude/` | instructions for the coding agents that help to build this |

The first version (2018, Ionic), when it was called BackingTrainer, is in the branch [`ionic-2018`](https://github.com/tutti-academy/tutti-academy.github.io/tree/ionic-2018), and still works: <https://tutti-academy.github.io/old/>.

## Contributing

Corrections of scores are as welcome as code: say which piece, which bar and, if you can, what the original edition says. Before sending a piece, read `docs/catalogue.md`: it has to be whole, worth playing, and free to publish. See also the [code of conduct](CODE_OF_CONDUCT.md).

## Licence

The code is under the [GPL-3.0](LICENSE). Each piece says where its score comes from and its own licence, and the app shows it. Sounds: Piano in 162 (Ivy Audio), Cams Flute (Campbell Barton) and VSCO 2 Community Edition (Versilian Studios, CC0). The rest of the credits are in the settings of the app.
