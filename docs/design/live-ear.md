# BackingTrainer: marks while you play

Asked by the owner on 2026-12-26: what the ear writes after stopping is what impresses most; could it be written, optionally, while playing? What works today must not get worse.

## Why it is judged afterwards today

Not because of the cost. A recording of 52 seconds is judged in 2 to 3.5 seconds on a computer that is busy with other things, so there is room to spare. It is because of **certainty**:

- The delay of the loudspeaker and the microphone is measured from the whole recording, and so are the tuning of the player and whether they tend to come early or late. At the third bar there is hardly anything to measure.
- A note is better judged knowing what came next: a late note looks like a missing one until it arrives.
- A wrong mark while playing does more harm than one afterwards: it distracts and it cannot be argued with.

## The proposal

Two judges, not one. **The final verdict stays as it is**, untouched, and has the last word. In front of it, an optional live one that only says what it is sure of:

1. **It lights up what goes right.** A note turns green a moment after being played (about a third of a second: sound has to arrive and be recognised). It is the reward, and it comes from a real check, not from the cursor.
2. **It says nothing of the rest.** A note that is not confirmed keeps its colour. No red while playing: a doubt is not a mistake.
3. **On stopping**, the usual verdict arrives and fills in the mistakes with their explanation, as now. It may correct a green one.

Later, if the numbers allow it: a small tuning needle on long notes, and a mark on the bar that has clearly gone wrong, at the end of the bar.

## How

- `ear.worker.ts` already receives the microphone and what is sounding, with the same clock. A second, light path looks at the last fraction of a second and asks one question: is the written note there, and is it not merely the loudspeaker?
- The delay is taken from the last verdict on this device and the current one is refined every few seconds.
- With the guide flute on and without headphones the loudspeaker plays the same note: there the live judge stays quiet, and says why.
- The cursor and the sound go first: if a device cannot keep up, the live marks stop by themselves.
- Off by default, in the panel of the ear.

## When it is good enough

Measured with `bt.earcases` and with real recordings of a flute: of the notes lit, 99 % right; nothing lit when nobody plays; at least 80 % of the good notes lit with headphones; no frame lost in `smooth`. If it does not get there, it is not published.

## Order

After the repair of the ear that is under way, because it stands on the same measurements.
