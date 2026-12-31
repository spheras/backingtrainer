"""Guests: instruments that no free sound gives (a choir), played by a plugin that is installed in the computer of whoever records. What is published is
the music with them already mixed; their sounds never go in the project, and neither does what they play alone.

    python -m bt.guest look NAME      opens the plugin: choose the instrument, wait until it has loaded, and close the window
    python -m bt.guest play ID [...]  records what the guests of a piece play, in samples/guests/ID (not in git); then, bt.orchestra try ID

What they play is written in the file of the piece, `scores/orchestra/ID.py`:

    GUESTS = {"choir": dict(at=14, under=2, swell=[(14, 0.3), (24, 1)], lines=[(-0.35, "S…"), (0.35, "A…")])}

`at`: the bar where the lines begin. `under`: dB below the rest of the band while they play. `swell`: how loud, bar by bar. `lines`: where each voice sits,
from -1 (left) to 1, and what it plays, in the notation of bt/band.py. Which plugin it is, only this computer knows: samples/guests/NAME.json, with
`plugin` and `state`. Before using one, read its licence: it has to allow publishing music made with it."""

import json
import os
import sys
import time
from typing import NamedTuple

import numpy as np
import soundfile as sf

from . import render
from .band import read

SR = render.SR
HERE = render.ROOT / "samples" / "guests"


class Guest(NamedTuple):
    called: str  # how the app calls it
    credit: str
    lo: int  # where it sounds well, in MIDI notes
    hi: int
    lead: float  # seconds that it takes to be heard
    over: float  # seconds that a note reaches into the next one


GUESTS = {
    "choir": Guest("Choir", "Jacob Collier Audience Choir (Native Instruments)", 36, 78, 0.09, 0.06),
}


def score(of, name, p):
    """-> [(where it sits, [[quarter, quarters, note]])], with the notes that are repeated joined in one"""
    out = []
    for pan, text in of["lines"]:
        line = []
        for q, d, n, *_ in read(text, p.bar, of["at"] * p.bar, 0.6)[0]:
            if not GUESTS[name].lo <= n <= GUESTS[name].hi:
                raise SystemExit(f"{p.id}: {name} does not sing {n}")
            if line and line[-1][2] == n and abs(line[-1][0] + line[-1][1] - q) < 1e-6:
                line[-1][1] += d
            else:
                line.append([q, d, n])
        out.append((pan, line))
    return out


def plugin(name):
    import pedalboard

    of = json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))
    return pedalboard.load_plugin(of["plugin"]), HERE / of["state"]


def sing(x, name, notes, sec, long):
    """One voice alone. It is good when two takes in a row are the same: the first one may still be reading the disk"""
    from mido import Message

    g, before, ev = GUESTS[name], 1.0, []
    for i, (q, d, n) in enumerate(notes):
        then = notes[i + 1] if i + 1 < len(notes) else None
        tied = then and abs(q + d - then[0]) < 1e-6
        end = sec(q + d) + g.over if tied else sec(q + d)
        if then and not tied:
            end = min(end, sec(then[0]) - g.lead - 0.03)
        ev += [
            Message("note_on", note=n, velocity=80, time=max(0, sec(q) - g.lead) + before),
            Message("note_off", note=n, time=end + before),
        ]
    ev.sort(key=lambda e: (e.time, e.type == "note_on"))
    old = None
    for _ in range(8):
        y = x(ev, duration=long + before, sample_rate=SR, buffer_size=2048, reset=True).T[int(before * SR) :][
            : int(long * SR)
        ]
        if old is not None and np.abs(y - old).max() < 0.02:
            return y
        old = y
    raise RuntimeError(f"{name}: no two takes are alike")


def record(p, m):
    """What the guests play, in two pieces: what is in every round, and what is only in the last one"""
    sec, long = render.clock(p), render.clock(p)(p.end) + 4
    cut = (m.ROUND[0] if hasattr(m, "ROUND") else p.bars) * p.bar
    folder = HERE / p.id
    folder.mkdir(parents=True, exist_ok=True)
    for name, of in m.GUESTS.items():
        x, state = plugin(name)
        x.raw_state = state.read_bytes()
        time.sleep(6)
        t = np.arange(int(long * SR)) / SR
        swell = np.interp(t, [sec(b * p.bar) for b, _ in of["swell"]], [v for _, v in of["swell"]])[:, None]
        for part, when in (("round", lambda q: q < cut), ("end", lambda q: q >= cut)):
            y = np.zeros((len(t), 2), "f4")
            for pan, line in score(of, name, p):
                line = [n for n in line if when(n[0])]
                if not line:
                    continue
                z = sing(x, name, line, sec, long)
                mid = z.mean(1, keepdims=True)
                y += mid * np.array([[1 - pan / 2, 1 + pan / 2]], "f4") + (z - mid) * 0.6
            sf.write(folder / f"{name}.{part}.wav", y * swell.astype("f4"), SR, subtype="FLOAT")
            print(p.id, name, part, f"peak {np.abs(y).max():.2f}", flush=True)


def loud(x):
    return 10 * np.log10((x**2).mean() + 1e-12)


def beside(p, m, band, sec):
    """-> what they play in every round and only in the last one, at their level beside the band; None without guests"""
    if not hasattr(m, "GUESTS"):
        return None
    out = [np.zeros((0, 2), "f4")] * 2
    for name, of in m.GUESTS.items():
        files = [HERE / p.id / f"{name}.{part}.wav" for part in ("round", "end")]
        if not all(f.exists() for f in files):
            raise SystemExit(
                f"{p.id} has a guest, {name}, that is not recorded here: python -m bt.guest play {p.id}"
            )
        a, b = (sf.read(f, dtype="float32")[0] for f in files)
        line = [n for _, l in score(of, name, p) for n in l]
        i, j = (int(sec(q) * SR) for q in (of.get("full", of["at"]) * p.bar, max(q + d for q, d, _ in line)))
        g = 10 ** ((loud(band[i:j]) - of["under"] - loud((a + b)[i:j])) / 20)
        out = [add(o, x * g) for o, x in zip(out, (a, b))]
    return out


def add(x, y, at=0):
    """y over x, from the second `at`"""
    i = int(at * SR)
    out = np.zeros((max(len(x), i + len(y)), 2), "f4")
    out[: len(x)] = x
    out[i : i + len(y)] += y
    return out


def parts(p, m):
    return {
        GUESTS[name].called: sorted(n for _, l in score(of, name, p) for n in l)
        for name, of in getattr(m, "GUESTS", {}).items()
    }


def credits(m):
    return [GUESTS[name].credit for name in getattr(m, "GUESTS", {})]


def main():
    from . import orchestra

    what, *names = sys.argv[1:] or [""]
    if what == "look":
        x, state = plugin(names[0])
        if state.exists():
            x.raw_state = state.read_bytes()
        x.show_editor()
        state.write_bytes(x.raw_state)
        print("kept:", state)
    elif what == "play":
        known = orchestra.known()
        for i in names:
            record(known[i], orchestra.load(i))
    else:
        print(__doc__)
    sys.stdout.flush()
    os._exit(0)  # some plugins never finish closing


if __name__ == "__main__":
    main()
