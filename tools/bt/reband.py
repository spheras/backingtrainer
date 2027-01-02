"""Another band for a piece that is already made: what was copied from a print (bt/recital.py) or brought from the first catalogue (bt/legacy.py), whose notes
came with an accompaniment for piano or harp that was written for an orchestra. The score, the time and the flute stay as they are; only the band is
recorded again, from scores/orchestra/ID.py, where `write(s, p)` finds in `p.notes_of(...)` what the accompaniment had.

    python -m bt.reband ID ...

`METER` in the file of the band counts its bars in another way: quarter by quarter, for a tune with a bar that is longer than the others."""

import json
import math
import sys
from functools import partial

import numpy as np

from . import build, orchestra, render, voice

FIRST = render.ROOT / "scores" / "first"


class Given:
    """A piece of the app, as far as a band needs to know"""

    def __init__(p, id):
        p.folder = build.OUT / id
        p.m = m = json.loads((p.folder / "piece.json").read_text(encoding="utf-8"))
        p.id, p.bpm, p.kids, p.collection = id, m["bpm"], m["kids"], m["collection"]
        p.meter = tuple(getattr(orchestra.load(id), "METER", m["meter"]))
        p.bar, p.end = p.meter[0] * 4 / p.meter[1], m["end"]
        p.bars = math.ceil(p.end / p.bar - 1e-6)
        # The notes of the first accompaniment are kept apart, since those of the new band take their place in the piece
        kept = FIRST / f"{id}.json"
        if not kept.exists():
            kept.write_text(
                "[\n" + ",\n".join(json.dumps(x) for x in m["band"]) + "\n]\n", encoding="utf-8", newline="\n"
            )
        p.first = json.loads(kept.read_text(encoding="utf-8"))

    def notes(p):
        return [x[:3] for x in p.m["solo"] if x[1] > 0]

    def notes_of(p, *names, a=0, b=10**6, tied=False):
        """What these instruments of the first accompaniment played from bar `a` to bar `b`. tied: in one line, with the bow or the breath that goes on"""
        out = [
            [q, d, n, ""]
            for k, q, d, n in p.first
            if (not names or k in names) and a * p.bar - 1e-3 <= q < b * p.bar - 1e-3
        ]
        out.sort(key=lambda n: (n[0], n[2]))
        if tied:
            for x, y in zip(out, out[1:]):
                if x[2] != y[2] and abs(x[0] + x[1] - y[0]) < 0.06:
                    x[3] += "t"
                    y[3] += "s"
        return out

    def clock(p):
        q, t = (np.array(p.m["map"][k], float) for k in "qt")
        last = (t[-1] - t[-2]) / (q[-1] - q[-2])
        return lambda x: float(np.interp(x, q, t)) + max(0.0, x - q[-1]) * last

    def guide(p, sec):
        """The flute, as the app plays it"""
        lines = p.m.get("played") or [p.m["solo"]]
        return voice.live([x for x in lines[0] if x[1] > 0], sec, sec(p.end) + 4)


def joined(s, *who, most=1e9):
    """The bows that hold go from one note to the next without a new attack, and a note that comes again is one that goes on, up to `most` quarters: no bow is endless"""
    for (k, _), line in s.parts.items():
        if k not in (who or ("violins", "violas", "cellos", "basses")):
            continue
        out, last = [], []  # of a chord, each voice goes to the nearest one of the next
        at = {}
        for n in sorted(line):
            n = [n[0], n[1], n[2] - 12 if k == "basses" and n[2] > 48 else n[2], *n[3:]]
            at.setdefault(n[0], []).append(n)
        for now in at.values():
            free = [x for x in last if 0 < now[0][0] - x[0] and abs(now[0][0] - x[0] - x[1]) < 0.21]
            last = [x for x in last if x[0] + x[1] > now[0][0] + 0.21]
            pairs = sorted((abs(x[2] - n[2]), i, j) for i, x in enumerate(free) for j, n in enumerate(now))
            went, came = {}, set()
            for _, i, j in pairs:
                if i not in came and j not in went and not set(".'") & set(free[i][3] + now[j][3]):
                    went[j] = free[i]
                    came.add(i)
            for j, n in enumerate(now):
                x = went.get(j)
                if x:
                    x[1] = n[0] - x[0]
                    if x[2] == n[2] and x[1] + n[1] <= most:
                        x[1] += n[1]
                        x[5] = n[5]
                        last.append(x)
                        continue
                    if x[2] != n[2]:
                        x[3], n[3] = x[3].replace("t", "") + "t", n[3] + "s"
                out.append(n)
                last.append(n)
        line[:] = [tuple(n) for n in out]


def texts():
    """What is said of them is in their recipes"""
    from . import adapted, legacy, recital
    from .firsts import WITH

    return {o["id"]: o for o in [*legacy.OLD, *recital.LIST, *WITH]} | adapted.cards()


def one(id, said):
    p = Given(id)
    sec = p.clock()
    fl = p.guide(sec)
    new, acc, around = orchestra.beside(p, sec, fl)
    on = np.abs(fl[: len(new)]) > np.abs(fl).max() * 0.1
    g = float(np.median(new[: len(fl)][on] / fl[: len(new)][on]))
    m = p.m
    for line in [m["solo"], *(m.get("played") or [])]:
        for n in line:
            if len(n) > 3:
                n[3] = round(n[3] * g, 3)
    band = orchestra.parts(orchestra.song(p, sec))
    m.pop("round", None)
    m |= dict(
        about=said["about"],
        rights=said.get("rights") or m["rights"],
        duration=round(len(new) / render.SR, 2),
        credits=build.sounds(id),
        parts=list({render.INST[k][6] if k in render.INST else k: 0 for k in band}),
        band=[[k, round(q, 3), round(x, 3), n] for k, v in band.items() for q, x, n in v],
        **({"round": around} if around else {}),
    )
    build.keep(p.folder / "backing.mp3", acc)
    build.sample(p.folder, new, acc[: len(new)], p.notes(), sec)
    (p.folder / "piece.json").write_text(
        json.dumps(m, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    return f"{id:20} {m['duration']:.0f}s, flute x{g:.2f}, {', '.join(m['parts'])}"


def written(ids):
    """Those of `ids` that have a band of their own: whoever makes the piece again calls this afterwards"""
    said = texts()
    for id in ids:
        if id in said and orchestra.source(id):
            print(one(id, said[id]), flush=True)


if __name__ == "__main__":
    sys.stdout = open(1, "w", encoding="utf-8", closefd=False)  # noqa: SIM115
    print = partial(print, flush=True)
    written(sys.argv[1:])
