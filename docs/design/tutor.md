# Tutti Academy: a tutor and statistics with life

Design of 2026-12-26. **Steps 1 and 2 of section 11 are built** (how, in `docs/architecture.md`); the rest is not. Sections 2 and 9 describe the app as it was before.

What came out different from what is written below:
- The figures of section 6 were kind: the sketch forgot the weak side when it worked out how many notes a student gets right. Counting it, the level ends 0.4 (in the harsh world 0.7) from the truth for Ana, 0.15 for Bruno and 0.25 for Dani. **Carla, who says Intermediate and plays Challenge, is 0.6 away, and 1.6 in the harsh world:** with a microphone that calls right notes wrong, only "too easy" gets her out of there.
- Three stars count as "not too hard" and not as "clean": otherwise the level of a child went up a whole step by finishing songs.
- The sides do not move the level until step 4 (`SIDES` in `core/coach.ts`). What the player lacks is said since 2026-12-27 by the memory of the teacher, which only compares the sides with one another: `memory.md`.
- Each place has its own works for "Another", so that asking in one does not move the others.
- `traits.json` is 39 KB (8 compressed), with names instead of arrays.
- Statistics are Summary, Works and History; Skills waits for step 4 and the Diary for step 5. A session can already have a note.
- Not done: "see as a list" in each chart (each one speaks its value to a screen reader, and History is the list), the text of a month for the teacher, and the best moment of the day.
The simulation behind the figures (`skills.mjs`, `tutor.mjs`, `tutor-sim.mjs`) was a sketch and is not kept here; section numbers and formulas below are what matters.

## 1. The recommendation

1. **Sessions are the only truth.** The student's level, what is learnt, what is due and every chart are recomputed from the list of sessions. That makes editing, deleting, importing and changing the formulas safe.
2. **One number for the level, and seven sides around it.** The level (1 to 5, the names the app already uses) can be estimated from the player's own rating. The sides (high notes, low notes, keys, fingers, rhythm, leaps, stamina) are stored as *how far from usual at that level*, and are only touched by the microphone.
3. **Without the microphone the tutor never names a weakness.** In the simulation it got that wrong about half the time, so the design forbids it.
4. **The tutor proposes three things, each with its reason:** go on with a work, a new one, an old friend. Everything can be swapped or ignored, and nothing is ever overdue.
5. **Step 1 is small:** replace `suggest()` with this, and start saving what the microphone already finds out and the app throws away today. That data cannot be recovered later.

**Condition:** the project notes say the ear sometimes calls a right note missing. Steps 1 to 3 do not depend on it. Step 4 (the weak sides) should not ship until that is repaired and one real flute has been recorded.

## 2. What the app does today (read in the code)

| Where | What happens | Consequence |
|---|---|---|
| `suggest()` in `practice.ts` | Uses the level declared in the profile, for ever. Finished works score worst | The level never moves; nothing learnt ever comes back |
| `next` in `Stand.vue` | First unfinished work of the same collection, whatever its level | A beginner may be sent to a hard one |
| `pause()` in `Stand.vue` | The verdict of a passage marks `heat`, then is lost | Most practice (loops, fragments) leaves no trace of quality |
| `finish()` | Keeps `accuracy` only for whole runs | No wrong bars, timing, tuning or kind of mistake |
| `judge()` | Measures cents for each held note, returns one median | Tuning by note is thrown away |
| `closeSession()` | One `rate` per session, the last one | A loop from 60 to 90 % is stored as 90 % |
| `heat` | Mixes laps, pauses and mistakes | Practising a passage makes it look harder (also noted in `features.md`) |
| Children's mode | Never asks how it went | Only stars and completion are known |
| `restore()` in `db.ts` | Merges sessions, but keeps the newest `PieceState` | Totals may disagree with the sessions after a restore |
| `Progress.vue` | 28 bars in one row | About 11 px each on a 360 px phone: too thin for a finger |

## 3. Skills, and how honestly each can be known

| Skill | With the microphone | Without it |
|---|---|---|
| **Level** (whole) | Share of right notes at that speed | The player's rating. Coarse but usable |
| **High notes, low notes** | Right notes among the highest or lowest of the work. *Low notes are soft and the judge often says "doubt": few data* | Not known. Only which registers were practised |
| **Keys** | Right notes among those outside the key or altered by the signature | Not known, only practised |
| **Fingers** | Right notes among the fastest tenth. *Under 0.14 s the judge abstains* | Highest speed rated clean, per work |
| **Rhythm** | Spread of `off` (seconds from the player's own usual). *Notes of 0.16 s or more, not repeated ones* | Not known |
| **Leaps** | Right notes after an interval over a fifth | Not known |
| **Stamina** | Right notes late in a long stretch without rests | Longest stretch the *app* played, not the player |
| **Tuning** | Cents by note, held notes of 0.2 s or more. Bins are about 14 cents wide at 700 Hz before interpolation: show steps of 5, and only with 8 or more of that note | Tuner only |
| **Ahead or behind** | `lean`, only if the speaker reaches the microphone. With headphones it cannot be told | Not known |
| **Reading at sight** | First time through a new work, against what was expected | The player's rating of that first time |
| **Articulation, tone, phrasing** | **Not measured.** The app must say so and never give a mark | The player's words in the diary |

A side is labelled in the app as *heard in 4 works*, *you told me* or *nothing yet*. Self-rating is weak evidence: school players' ratings did not correlate with experts' in most areas ([Hewitt 2002](https://doi.org/10.2307/3345799), 41 pupils).

## 4. What to extract from each score

One implementation in TypeScript, `core/skills.ts`, used by the app for imported scores and by a small Node script that writes `content/traits.json` (14 KB for the 296 pieces, measured). Today difficulty has two implementations, `level.py` and `grade.ts`, and they already differ: the second does not look at the key signature. **Store raw measures, not marks**, so the anchors can be corrected without touching the content.

| Trait | Raw measure | Levels 1 / 2 / 3 / 4 / 5 at |
|---|---|---|
| `whole` | `points` of `level.py` | 0 / 2 / 4 / 6 / 9 points, and 6 at 12 |
| `high` | 99th percentile of pitch | E5 / G5 / B5 / E6 / A6 |
| `low` | 1st percentile | F4 / D4 / between D4 and C4 / B3 / none |
| `keys` | signature + 12 × share of foreign notes | 0 / 1.7 / 3 / 4.5 / 7 |
| `fingers` | notes a second in the fastest tenth × speed | 1.5 / 3 / 4.5 / 7 / 10 |
| `rhythm` | 0.45 × (kinds of figure − 2) + 8 × share held over the beat | 0 / 1 / 2 / 3 / 4 |
| `leaps` | share of intervals over a fifth | 0 / 3 / 8 / 15 / 25 % |
| `stamina` | longest stretch without 2 s of rest ÷ speed | 20 / 45 / 90 / 150 / 240 s |

Between anchors, straight lines. **The anchors are my proposal**, checked only for a sensible order. Average per level in the real catalogue:

| Level | Works | high | low | keys | fingers | rhythm | leaps | stamina |
|---|---|---|---|---|---|---|---|---|
| 1 | 47 | 1.1 | 1.5 | 1.5 | 1.8 | 1.8 | 1.2 | 2.4 |
| 3 | 70 | 1.8 | 1.8 | 2.0 | 2.8 | 2.1 | 2.0 | 2.4 |
| 5 | 21 | 3.4 | 1.8 | 2.8 | 3.5 | 1.9 | 3.2 | 3.5 |

- `high`, `keys`, `fingers` and `leaps` separate the levels well. **`rhythm` and `low` hardly do**: rhythm needs a better formula, and only 5 works demand low notes. Until then neither may become the weekly focus.
- Slurs and staccatos exist in the MusicXML of only 29 and 18 works, so matching by articulation is not possible yet.
- **What the catalogue lacks for a tutor:** no study or work written for flute is within reach of a newcomer at levels 1 to 3. The seven at level 3 all go up to C6 or higher (as far as G6); most of that level stops at G5. The most useful additions are easy studies (Gariboldi op. 132 and similar).
- **No piece is removed from the catalogue** (decided on 2026-12-29). A list of 99 to remove was written before the courses, and 58 of them turned out to be used in lessons: look at the courses of every teacher before touching a piece. If simple songs crowd the catalogue, order it better.

## 5. The algorithm

### 5.1 Where a student starts (cold start)

The declared level sets everything: `whole` and the usual value of each side for that level (third quartile of the catalogue, **frozen as a constant table** so that changing the catalogue does not move people).

| Declared | whole | high | low | keys | fingers | rhythm | leaps | stamina |
|---|---|---|---|---|---|---|---|---|
| 1 First notes | 1.8 | 1.0 | 2.0 | 1.5 | 2.3 | 2.1 | 1.5 | 2.7 |
| 2 Easy | 2.7 | 2.0 | 2.0 | 1.7 | 3.0 | 2.4 | 2.1 | 2.7 |
| 3 Intermediate | 3.7 | 2.0 | 2.0 | 2.3 | 3.4 | 2.4 | 2.5 | 3.0 |
| 4 Advanced | 4.9 | 3.6 | 2.0 | 2.7 | 3.5 | 2.5 | 3.1 | 3.2 |
| 5 Challenge | 5.9 | 3.6 | 2.0 | 3.5 | 3.9 | 2.4 | 3.9 | 4.3 |

A side is `usual(whole) + d`, with `d = 0` at first and kept within ±1.5. Existing users do not start cold: their sessions are replayed in order.

### 5.2 How hard a work is for this student

```
gap_s = demand_s(work, speed) − skill_s            for the level and the seven sides
w_s   = exp(3 · gap_s)                             the hardest side rules
G     = Σ w_s·gap_s / Σ w_s − fam                  fam = min(0.9, 0.3·log2(1 + times played))
P     = 1 / (1 + exp(−(2.2 − 1.5·G)))              expected share of right notes
```

| G | −1 | −0.5 | 0 | +0.3 | +0.5 | +1 | +1.5 |
|---|---|---|---|---|---|---|---|
| P | 98 % | 95 % | 90 % | 85 % | 81 % | 67 % | 49 % |

### 5.3 What a time through teaches the tutor

```
K    = max(0.3, 1.6 / (1 + n/4)) / (1 + times/2)   n: evidence so far. The tenth time speaks of the work, not of the player
cap  = min(0.95, ·)                                on both sides: over 95 % nothing is proven
whole += K · (cap(right) − cap(P))                 with the microphone
whole += K · distance from P to the range said     without it: clean ≥ .95, some .75–.95, lost < .75. Inside the range, nothing moves
d_s   += K · min(1, notes/20) · (r_s − mean of all r)     microphone only; r_s = cap(right_s) − cap(P_s); 5 notes at least
```

- Rises stop when the level is one step above the work: easy works never prove much.
- **Learnt is a proof:** the level is never left more than half a step under a learnt work.
- **At first sight, full speed, 95 % or more, by microphone:** the level jumps to the work's + 0.4, at most + 0.5 at a time.
- Children: three stars count as *clean*, one or two as *some*. The level moves, the sides do not.
- After a month away the skill is *not* lowered; `n` is halved, so the tutor listens afresh. (Not in the simulation.)

### 5.4 Choosing a new work

```
score = 0.50·fit + 0.15·focus + 0.15·change + 0.10·taste + 0.05·written for flute + 0.05·turn of the day
fit    = exp(−((demand_whole − whole − 0.1)/0.5)²) · exp(−(max(0, hardest side gap − 0.6)/0.4)²)
focus  = 1 when the weak side is asked 0.3 above the student, 0 at 0.6 from there
change = 1 − how much composer, collection and key repeat those of the last five works
taste  = share of the student's own minutes, and favourites, in that collection
```

Out: finished, *not for me*, asked for *later* (14 days), carols out of season, longer than about half the time for the work, children's songs in the complete mode. The **weak side** is the lowest `d`, if under −0.25 and with evidence of 1.5 or more. If there is none, there is no focus, and the tutor says nothing.

### 5.5 The life of a work

`tried → working → learnt (old friend)`, with `resting` on the side.

- **Working** when it is accepted from the tutor or played whole outside a warm-up.
- **Learnt:** 95 % right (or "clean") at 95 % speed or more on **2 different days**, or 90 % on 3 days, so that a microphone that errs does not block anybody.
- **Old friend:** comes back after 3 days, then × 2.2 if it went well, × 1.3 with some mistakes, × 0.5 if lost (2 days at least, 120 at most). All well: 3, 7, 15, 32, 70, 120. **At most one a session**, the one that has waited longest for its interval, so a pile never forms.
- **Speed up:** 95 % or more, +10 points under 80 % speed, +5 above. **Stay:** 75–95 %. **Slow down:** under 75 %, −10. Never above 100 % unless the student went there. Start at the fastest speed with P ≥ 85 %; *if slowing down does not help (it is the high notes, or the key), say so instead of slowing down*.
- **Leave it to rest:** at least six different days, and the last three did not improve `right × speed` by 0.02. It sleeps 10 days and comes back by itself.
- **Step back:** lost twice in a row at 60 % or less. Offer a work of the same author or style that asks at least 0.5 less of the hardest side.

### 5.6 A session for the minutes there are

| Minutes | Warm-up | Work | Passage | Work again | Old friend |
|---|---|---|---|---|---|
| 10 | – | 10 | – | – | – |
| 20 | 4 | 12 | – | – | 4 |
| 30 | 5 | 8 | 6 | 6 | 5 |
| 45 | 7 | 12 | 9 | 10 | 7 |
| 60 | 8 | 16 | 13 | 14 | 9 |

The work comes twice with something in between on purpose (section 10). No friend due: its minutes go to the work. *Warm-up*: 2.6 notes a second or fewer, nothing over A5, easy for this student, not repeated within days. *Passage*: 2 to 4 bars where mistakes were heard, or else the bars asking most of the hardest side, 10 points slower. Generated scales (`features.md`, 3) would replace the warm-up later. Over 40 minutes, a pause is suggested once. Minutes are a guide: no clock runs and nothing is cut.

### 5.7 A worked example: *Greensleeves*, newcomer at Intermediate

Raw: top D6, one sharp and 18.5 % foreign notes, 5 notes a second, 90 s without rest, 7.1 points.

1. Demand: whole 4.37, high 3.6, keys 3.15. Student: 3.70, 2.0, 2.32. Gaps: +0.67, **+1.60**, +0.83.
2. The high notes weigh 84 %: G = 1.45, **P = 50 %**. Going down to 60 % speed leaves it at 51 %, because speed is not the problem. `fit` is under 0.001: not offered.
3. The student plays it anyway, at 80 %: 132 of 150 right, but 9 of 18 high notes. `whole` rises 1.6 × (0.88 − 0.50) to 4.31. High notes: 50 % was expected, so **nothing is concluded from one try**.
4. After four such times, `d_high` = −0.40, and high notes become the focus.

## 6. What the simulation shows

Four imaginary students, real catalogue, 90 days, 60 random variants of each. *Kind* world: difficulty works as the tutor believes. *Harsh*: difficulty weighs a third less, 3 % of right notes are called wrong, and days vary twice as much.

| Student | World | Error of the level: start → end | Weak side found, day 30 / 90 | Wrong side, day 90 | First try at 72–95 %: tutor / today |
|---|---|---|---|---|---|
| **Ana**: Easy, high notes one level behind, microphone, 20 min × 4 | kind | 0.10 → 0.18 | 90 / 97 % | 2 % | 91 / 71 % |
| | harsh | 0.10 → 0.50 | 87 / 92 % | 3 % | 93 / 82 % |
| **Bruno**: Intermediate, rates himself kindly, no microphone, six weeks away | kind | 0.30 → 0.10 | not attempted | – | 86 / 47 % |
| | harsh | 0.30 → 0.08 | not attempted | – | 92 / 59 % |
| **Carla**: says Intermediate, is Advanced, short stamina, 45 min × 5 | kind | 1.30 → 0.23 | 92 / 73 % | 3 % | 92 / 69 % |
| | harsh | 1.30 → 0.91 | 90 / 62 % | 33 % | 99 / 82 % |
| **Dani**: child, 10 min × 6, stars only | kind | 0.20 → 0.18 | not attempted | – | 95 / 82 % |
| | harsh | 0.20 → 0.17 | not attempted | – | 98 / 93 % |

*Today* is my reading of `suggest()`: one work at a time, changed when learnt or after five days.

**Real proposals**, percentages being what the imaginary student then played:
- **Ana, first day, 20 min:** *Santo Dios, te alabamos* to warm up (85 %), *Tengo que irme del pueblo* as the work (91 %). Also offered: *Escocia la valiente*. **Day 23**, focus on high notes: *El nogal* at 90 % speed.
- **Bruno, day 80, just back:** *Una sola nota*, then *Old Joe Clark* in two turns with a passage between, and *La chica que dejé atrás*, last played 56 days before (96 %). No reproach, and no pile of overdue works.
- **Carla:** *Cripple Creek* on day 2 is too easy. Day 23 *Rosin the Beau* (4), day 79 *Fantasía n.º 8* by Telemann (5) with *Concierto en Sol* as old friend. **Slow: after ten sessions the level is still one step short.** So step 1 also needs a visible "too easy / too hard" button that moves it by half a step.

**Mistakes the simulation found, already corrected above.** (1) Matching by the hardest side sent an advanced player to beginner songs with odd rhythms: the level must choose and the sides only veto. (2) Repeating easy works with a microphone that errs sank the level by up to three steps: hence the 95 % cap and the fading weight of repetitions. (3) Judging each side on its own collapsed them all when the declared level was wrong: hence `d`. (4) Guessing the weak side from self-ratings named the wrong one in 48 % of the cases. (5) Warm-ups became "works in progress".

**What it does not show.** That anybody learns more. The student obeys, learns at a rate I invented, and in the kind world follows the tutor's own formula. The numbers prove that the algorithm is stable, not that it is right.

## 7. The voice of the tutor

Rules: two short sentences at most. The reason always comes from data that can be shown (a tap on *why?* opens it). Facts, not adjectives. It never speaks while there is music, never uses notifications, never mentions days missed, and never compares with others. If ignored three times running, it folds into one line until opened. It can be switched off in Settings.

| Moment | Text (English / Spanish) |
|---|---|
| New work | "A touch above what you play. The high notes will be the work." / «Un pelín por encima de lo que tocas. El trabajo estará en los agudos.» |
| Old friend | "You learnt it in March. Shall we see how it is?" / «Te la aprendiste en marzo. ¿Vemos cómo sigue?» |
| Speed up | "96 % right at 80. Try 85." / «96 % de aciertos al 80. Prueba al 85.» |
| Rest | "It has stayed the same for three days. Let it sleep: I will bring it back on the 12th." / «Lleva tres días igual. Déjala dormir: te la traigo el día 12.» |
| Slowing will not help | "Slower would not help here: it is the key. Two bars at a time." / «Más despacio no ayuda: es la tonalidad. De dos en dos compases.» |
| Back after a while | "Good to hear you. Something you know, to begin with." / «Qué bien oírte. Empezamos con algo que ya sabes.» |
| Not heard yet | "I have not heard you yet, so I go by what you tell me." / «Aún no te he oído: me guío por lo que me cuentas.» |

Buttons on every proposal: **Play**, **Another**, and in a small menu *Later*, *Not for me*, *Too easy*, *Too hard*. All 48 px.

**Children's mode.** The character of the song speaks in one line ("The donkey wants to sing with you"). Three covers to choose from: one known, two new. The minutes are never asked, nothing is measured in words, and there is no weak side. A finished song puts its character in a meadow that only grows. Grown-ups see the same statistics after switching mode, with no barrier.

## 8. Statistics

### 8.1 Questions and the chart for each

| The student wonders | Shown as | A tap gives |
|---|---|---|
| Am I playing enough, for me? | **The month as music**: one note a day, fuller with more minutes, and a *rest sign* on days without playing | The sessions of that day |
| How does it go by week, month, year? | Bars: 7 days, 5 weeks or 12 months. Never more than 12, so each is at least 24 px wide with a full-height target | Minutes, works, best moment |
| Is this work getting better? | **Speed trail**: a dot per day, height = speed, full dot = clean. One line at 100 % | That session |
| Where does it resist? | The work as a strip of bars, darker where mistakes were *heard* (not where one repeated) | Opens the stand in that loop |
| What is my level and why? | A step line over months, with the works learnt that moved it | The works |
| What am I good at? | Seven rows on a five-step track: dot = me, tick = usual at my level, text = *heard in 4 works* | The passages heard, and works for it |
| Am I in tune? Do I rush? | **Tuning on a stave**: the notes from C4 up, each one leaning up or down, in steps of 5 cents. One centred bar for ahead or behind | How many times, and drone in the tuner |
| What do I play, and what do I know? | Bars by composer, key, style, collection or level; the repertoire learnt, with dates | The list filtered by it; the work |

No radar chart: seven axes at 360 px cannot be read, and the area lies. No single "score". No comparison with others.

### 8.2 Screens at 360 px

`Progress.vue` becomes four sections in a segmented control (4 × 82 px): **Summary · Works · Skills · Diary**.

```
┌──────────────────────────────┐   ┌──────────────────────────────┐
│ Your progress                │   │ Skills            Level 3 ▸  │
│ Summary · Works · Skills · Diary │ High notes   ●────┆───────   │
│ ‹  December 2026  ›          │   │              heard in 4 works │
│  M   T   W   T   F   S   S   │   │ Keys         ─────┆─●─────   │
│  ♩   𝄽   𝅗𝅥   ♩   𝄽   𝅝   𝄽   │   │              heard in 6 works │
│  ♩   𝅗𝅥   𝄽 …      (44 px each) │   │ Leaps        ─────┆───────   │
│ Tue 8 · 24 min · 2 works  ▸  │   │              nothing yet      │
│ 7 days | Weeks | Months      │   │ Tuning                       │
│ ▂ ▆ ▁ ▅ ▇ ▃ ▄                │   │  E5 ↑10   C♯5 ↑15   D4 ↓10   │
│ This week 1 h 12 min         │   │  from 43, 21 and 12 notes    │
│ Goal: 4 days · 3 so far      │   │ Tone and phrasing: your ears │
└──────────────────────────────┘   │ and your teacher's.          │
                                   └──────────────────────────────┘
```

Seven columns of 44 px fit in 360 px with 26 px margins. **No tooltips:** the chosen element is explained in a fixed line below the chart. Dragging a finger along a chart moves the choice; dragging vertically still scrolls (`touch-action: pan-y`). Each chart has a text label and a "see as a list" button. Clean and not clean differ by shape as well as colour.

### 8.3 Diary, goals and managing the data

- **Diary:** a list by day, written by itself from the sessions. To each session or day one may add how it felt (three signs, one tap) and a note, with a mark "for my teacher". `features.md` rightly says nobody writes with a flute in their hands: so it is never asked for, only allowed, on Results and here.
- **Edit a session:** date, minutes, rating, note, and "do not count this for the tutor" (somebody else was playing). What was heard cannot be edited. **Delete:** at once, with *Undo* in the existing toast; everything is recomputed. **Add by hand:** "I played 30 minutes without the app".
- **Goals:** three at most. Minutes a week (already there), days a week, or "learn this work" with an optional date. A goal not reached disappears in silence on Monday; a reached one stays in the diary. No streaks.
- **Export:** the whole backup (JSON, as today), sessions as CSV for a spreadsheet, and a month to share as text with a teacher. **Import:** the JSON only, merged. A summary first: "214 sessions, 12 new, 1 changed". Lists are filtered with the catalogue's chips.

## 9. Data

```ts
// core/skills.ts
export type Skill = 'high' | 'low' | 'keys' | 'fingers' | 'rhythm' | 'leaps' | 'stamina'
export interface Traits { hi: number; lo: number; sig: number; foreign: number; nps: number; kinds: number
  sync: number; leap: number; span: number; notes: number; points: number }
// core/types.ts: everything new is optional, so old sessions and old copies stay valid
export interface Heard {                                   // about 200 bytes, no audio
  ok: number; wrong: number; missing: number; doubt: number
  by?: Partial<Record<Skill, [ok: number, judged: number]>>
  bad?: Record<number, number>                             // bar -> mistakes heard
  lean?: number | null; spread?: number | null             // seconds
  cents?: Record<number, [median: number, n: number]>      // by midi
}
export interface Take { rate: number; from: number; to: number; whole: boolean; at: number; heard?: Heard }
export interface Session { /* as today, and */
  uid?: string; takes?: Take[]; slot?: 'warm' | 'work' | 'passage' | 'friend'
  first?: boolean; note?: string; feel?: 1 | 2 | 3; teacher?: boolean
  manual?: boolean; skip?: boolean; edited?: number }
// core/tutor.ts: derived, never stored
export interface Student { whole: { v: number; n: number }; side: Record<Skill, { d: number; n: number }> }
export interface Life { now: 'tried' | 'working' | 'learnt' | 'resting'; times: number; last: number
  rate: number; every: number; until?: number }
export type Why = { k: 'reach' | 'focus' | 'change' | 'go-on' | 'back-to' | 'since' | 'passage' | 'calm'; skill?: Skill; days?: number }
export interface Item { slot: 'warm' | 'work' | 'passage' | 'friend'; piece: string; minutes: number; rate: number; bars?: [number, number]; why: Why }
export const replay = (s: Session[], t: Record<string, Traits>, level: number, nudges: Nudge[]): { student: Student; lives: Record<string, Life> }
// kv `tutor/<profile>`: what the student chose
export interface TutorPrefs { off: boolean; minutes: number; no: string[]; later: Record<string, number>; nudges: Nudge[] }
export interface Nudge { at: number; by: number }          // "too easy" +0.5, "too hard" −0.5
```

**Migration**
1. **Steps 1 to 4 do not raise the database version.** New fields are optional and preferences go in `kv`. This matters: if an old tab or an old service worker opens a database with a newer version, `openDB` fails and `db()` silently falls back to memory. The student would see an empty app.
2. Old sessions are replayed as they are: `completed`, `rate`, `rating` and `accuracy` are enough for the level and the old friends. `heat` cannot be rebuilt, so it stays, and is no longer called difficulty once `bad` has data.
3. `uid` is `profile/at/piece`, given on reading if missing. Merging compares `uid` and keeps the one with the latest `edited`. Without it, changing a date would duplicate the session on the next import.
4. A deleted session leaves its `uid` in `kv gone/<profile>`, and that list travels in the copy. Otherwise an old copy would bring it back.
5. After every edit, deletion or import, rebuild `plays`, `seconds`, `best`, `clean`, `stars`, `completed` and `acc` of the affected works with `applySession`. Keep `heat`, `rate`, `loop`, `fav` and `part`.
6. Step 5 raises the version to 2 (stores `days` and `goals`), **in the same release as the annotations and recorded takes**, so it is raised once. First, make `db()` tell "newer version: reload the app" from "no database". Backups of version 1 are still accepted.
7. A work that leaves the catalogue keeps its sessions. The title is already in each; copy composer, key and traits to `kv` before publishing the new catalogue, or the statistics by composer and the level lose them.

Cost: ten years of daily practice are about 15,000 sessions. The replay is a single pass; keep it out of start-up by calculating it the first time it is asked for, and again only from the edited session on.

## 10. Evidence

I read these through search summaries and abstracts, not in full.

- **Practice counts, with limits.** 21 % of the differences in music ([Macnamara et al. 2014](https://pubmed.ncbi.nlm.nih.gov/24986855/)). A music-only analysis found a correlation of 0.61 ([Platz et al. 2014](https://doi.org/10.3389/fpsyg.2014.00646)). *So: minutes are shown, never made the goal.*
- **How beats how much.** 17 pianists, one hard passage: practice behaviour, not time, went with quality the next day ([Duke, Simmons and Cash 2009](https://doi.org/10.1177/0022429408328851)). *So: speed rises only after a clean time.*
- **Alternate.** 41 beginner clarinettists were faster a day later after mixed practice, though not at the end of the practice itself ([Stambaugh 2011](https://digitalcommons.georgiasouthern.edu/music-facpubs/2)). Ten advanced ones: some advantage, raters disagreed ([Carter and Grahn 2016](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4989027/)). *So: the work comes in two turns.*
- **Spacing.** Strong for words, with gaps that grow with how long one wants to remember: from 20–40 % of a week to 5–10 % of a year ([Cepeda et al. 2008](https://pubmed.ncbi.nlm.nih.gov/19076480/)). **For the piano, a study with gaps up to 15 minutes found nothing** ([Wiseheart et al. 2017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5553926/)). *So: growing intervals are reasonable, not proven for a flute. The app should not promise them.*
- **Slightly above.** The famous 85 % is a mathematical result about yes/no classification ([Wilson et al. 2019](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6831579/)). I use it as a sensible number, not as a law of music.
- **Choosing matters.** One young clarinettist practised with more advanced strategies and more perseverance on the piece she had chosen ([Renwick and McPherson 2002](https://www.cambridge.org/core/journals/british-journal-of-music-education/article/abs/interest-and-choice-studentselected-repertoire-and-its-effect-on-practising-behaviour/0B9C564E2BF0075D2D70CCC5C7E9ABFF)). Children alone mostly play pieces once or twice through ([McPherson and Renwick 2001](https://doi.org/10.1080/14613800120089232)). *So: always more than one option, and help with what to do inside the piece.*
- **Broken streaks** lower engagement in seven studies, with short streaks ([Silverman and Barasch 2023](https://doi.org/10.1093/jcr/ucac029)). *So: none.*
- **Estimating by surprises** is the Elo rating idea, already used in teaching systems ([Pelánek 2016](https://www.fi.muni.cz/~xpelanek/publications/CAE-elo.pdf)). A later paper questions its bias ([review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12784335)).

**What similar apps do badly.** They call right notes wrong: the top complaint (28 %) in one count of bad reviews, made by a company that sells review analysis ([unstar.app](https://unstar.app/blog/yousician-simply-piano-flowkey-fender-play-music-learning-apps-ranked-2026)); teachers say the same of [SmartMusic](https://www.commonsense.org/education/reviews/smartmusic/teacher-reviews/3980916), and an academic comparison found its marks unreliable ([thesis](https://core.ac.uk/download/211329054.pdf)). They mark only pitch and rhythm and present it as playing well ([NPR](https://www.npr.org/transcripts/15567251)). I did not test any of them myself.

## 11. Steps

| Step | What the student gets | Files |
|---|---|---|
| **1. Three proposals** | On the first page: go on, something new, an old friend, each with why, *Another* and the menu. The level moves by itself. In silence, takes and `heard` start being saved | New `core/skills.ts`, `core/tutor.ts`, `ui/Proposal.vue`, `app/scripts/traits.mjs` (called by `dev` and `build`). Change `Library.vue` (`hero`, `ideas`), `next` in `Stand.vue`, `assess`/`closeSession`, `judge.ts` (also return cents by note), `content.ts`, `state.ts`, `types.ts`, `en.ts`, `tools/publish.py` (leave private works out of `traits.json`). Remove `suggest()` |
| **2. Statistics** | Summary and Works; edit, delete, add by hand; CSV | New `core/stats.ts`, `core/history.ts` (edit, rebuild, `uid`, `gone`), `ui/charts/*.vue`, `ui/SessionSheet.vue`. Change `Progress.vue` (split in four), `db.ts` (merge), `Settings.vue` |
| **3. Today's session** | "How long have you got?", the plan, passages, rest and speed rules | `tutor.ts` (`plan`), `ui/Today.vue`, `nav.ts` (a list, as `suite` does), `Results.vue`, `Stand.vue` |
| **4. Sides** | Skills, tuning on the stave, weekly focus | `ui/charts/`, `tutor.ts`. **Only after the ear is repaired and a real flute recorded** |
| **5. Diary, goals, meadow** | Notes, goals, the children's meadow | `db.ts` version 2, `ui/Diary.vue`, `ui/Meadow.vue` |
| **6. Later** | Warm-ups made on the device, reading at sight, better rhythm and articulation traits | `core/drills.ts`, `skills.ts` |

**Tests**
- `skills.test.ts`: each trait on a hand-made score; every piece of the index has traits; the average demand of `whole`, `high`, `fingers` and `leaps` rises with the level.
- `tutor.test.ts`: the *Greensleeves* example to two decimals; no session gives the declared level; replaying is repeatable; deleting everything goes back to the start; never a private, dismissed or missing work; at most one friend; a reason always present; no side is named without the microphone.
- `tutor.sim.test.ts`: the simulation with 10 variants of each student, and limits: level error under 0.7 for Ana, Bruno and Dani, first try at 72–95 % in 75 % or more of the works. It is the net for whoever changes a constant.
- `stats.test.ts`: change of hour, week and year boundaries, empty months, works that no longer exist. `history.test.ts`: edit, delete, import an old copy, nothing doubled and nothing brought back.
- `app_e2e.py`: scenarios `tutor` (three proposals, *Another*, the reason, children's mode) and `stats` at 360 × 740 by touch: nothing overflows, targets of 40 px; `private` and `english` as always.

**Risks**

| Risk | Answer |
|---|---|
| The ear is wrong and the tutor builds on it | 95 % cap, sides compared among themselves, step 4 waits, everything has a "do not count" |
| Few works at each level | Say "you have nearly finished what I have at this level", never repeat in silence; add easy studies |
| Kind self-ratings push the level up; the constants are guesses | Ranges, not points; "too hard" button; all constants in one object `C`, with the simulation as a test |

## 12. Rejected, in a line each

- **Bayesian model per skill (BKT, IRT, Glicko):** more parameters than one student's data can fill, for the same proposals.
- **Demand marks in `index.json` from Python:** a third copy of the same rules, and new anchors would mean regenerating content.
- **Sides guessed from self-ratings:** tried, wrong half of the time.
- **SM-2 or FSRS for old friends:** made for hundreds of cards, not for thirty works.
- **Streaks, points, leagues, notifications:** reward time and punish holidays.
- **Chart library:** ten small SVG charts weigh less and speak the app's language.
