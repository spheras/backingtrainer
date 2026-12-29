# Progress of one's own: what goes on beside the course

**Agreed with the owner on 2026-12-29.** Being built, in this order: the threads and the plan of the day; then the look back of each month.

The owner: "besides the official knowledge of the course, the tutor has to be something more: the person who guides you through what goes worst, who helps you get better day by day, who proposes works, who gives you the plan of each day to better your sound. Perhaps the course is on the fingering of B flat, but you still have to grow in sound, to go on practising scales, to go on working on the vibrato."

So there are two roads at once:

| The course | Progress of one's own |
|---|---|
| The same for everybody, in order | Different for each one |
| Something new: B flat, 6/8 | What is never finished: the sound, the scales, the vibrato, even fingers |
| One goes on when it is learnt | One goes up a step when that thing is ready, wherever the course is |

## Threads

A **thread** is something that is worked on for years, with steps of its own. It hangs from one of the strands of the class ([teaching.md](teaching.md)), and it is data of the teacher:

```json
"growth": [
  {
    "id": "long-sound", "strand": "sound", "title": "A steady sound",
    "why": "Everything that you play is made of it.",
    "sides": ["high", "low"],
    "steps": [
      {
        "id": "even-four", "title": "Four beats that do not move", "from": "three-notes",
        "aim": "A long note as loud at the end as at the beginning.",
        "sign": "Record it: with your eyes closed, you could not say where it is about to end.",
        "practice": ["x.hold.known.short", "x.long.G.major.5.tongued"]
      }
    ]
  }
]
```

- `from` is the unit of the course from which the step can be done: the one that teaches its notes. A step says nothing of being *finished* with that unit.
- `practice` has the same ids as the drawers of a unit: fixed, made to order, made on the day.
- `sign` is how one knows that it is there, in words that somebody alone at home can check.
- `sides` are the sides of playing that the app measures (`core/skills.ts`) and that this thread makes better. It may have none: nobody measures the vibrato here.

The student is on a step of each thread, and that is all that is kept (`tutorPrefs.growth`). The first time it is worked out from the unit one is in: the last step whose `from` came at least a unit before.

**A step is over** when it has been worked on during five different days, and the last two came out well; then the teacher asks, showing the `sign`: *is it there already?* One says yes, or *not yet* and stays; and at any moment one may go up or down by hand. The app never says that a sound is good: it cannot know.

## Goals

One or two threads are the **goals** of these weeks; the rest go on at their own pace, as the course brings them.

- The teacher proposes them, always with the reason: what the notebook says that resists ([memory.md](memory.md)), if a thread has that side; if nothing is known, the thread that has been left alone the longest, or that is furthest behind the course.
- They last four weeks, or until the step is over. Then she says how it went, and proposes others. They can be changed any day.
- Nothing is owed. A goal that has not been touched is not a failure: it is another one, or none.

## The plan of the day

The class goes on being what it was, and what changes is what is in it:

- The strand of a goal is in every class, although the week did not have it, with a little more time, and works on its step.
- The other strands do what the unit says, as before.
- **On a day without a class** there is a short plan: ten minutes, with the goals and an old friend. Nobody is reminded of it, and it does not count against anything.
- Among the works to choose from, those that ask for the goal come first, and say so: *it has long phrases: good for your sound*.

## The look back

Once a month the teacher asks for the same three things: a long note, a scale and eight bars of a work that one knows. They are recorded, stay on the device, and are heard beside those of the month before, one after the other. The first of all is kept for ever.

- What the microphone does know is said as a fact and not as a mark: how many seconds it lasted, whether it held its pitch, at which speed the scale went.
- The rest is asked: *which one do you like best? What has changed?* What one answers is kept beside the recording.
- It comes with a proposal for the goals of the next weeks.
- Until there have been three days of playing it is not offered; then, every four weeks. The things are the same as the last time, for they are heard side by side; the first time, what one has at hand.
- It is offered, and *not today* leaves it for the next class. Without a microphone it is not offered, and the goals are proposed without it.

## Limits

- Everything is optional: the goals, the plan of the days without class and the look back each have their switch, and without them all is as before.
- Children do not see goals. Their class has the exercises of the step, without saying it.
- A teacher without `growth` has none of this.
- No marks, no debts, no comparisons with anybody else.
- The recordings never leave the device: they are not in the copies either, where they would weigh more than all the rest. They go with the profile, and each month can be deleted.
- It never holds back the course, nor the course it.

## Where it is

The look back: `core/look.ts`, pure (when, what is kept, what the microphone can say, the bars of a score); `core/looks.ts`, the drawer (`look/<profile>/<teacher>` in `kv`) and which things; `ui/LookBack.vue`.

`core/growth.ts`, pure: which step, when it is over, which goals, and what goes into the class. `core/teacher.ts` puts it in the class. What the teacher writes is checked by `tools/bt/library.py`: a step whose notes have not been taught in its `from`, a thread of a strand that does not exist.
