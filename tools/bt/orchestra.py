"""Accompaniments written by hand for the orchestra of bt/band.py, one file each in `scores/orchestra`: they take the place of what bt/arrange.py works
out from the chords, and nothing else of the piece moves: neither its score nor its time.

    python -m bt.orchestra                 what is written, and what comes next
    python -m bt.orchestra try ID [...]    build/orchestra/ID.mp3 with the flute of the guide, ID.band.mp3 without it, and how it came out
    python -m bt.build ID                  puts it in the catalogue
    python -m bt.orchestra rounds          which pieces can be played round and round, which must not and why, and which nobody has decided yet

A file has `write(s, p)`: s is the Song, p the piece. `HALL`: seconds that it rings. `LOUDNESS`: lower than -19 if its blows are pressed down. `ROUND = (36, 4)`: it can be played round and round: when bar 36
(the first is 0) is about to begin, instead of going to the end it goes back to bar 0, and from bar 4 on it is as it was the first time.
Beside it, `WHY` it goes back there, and whose is what comes after: `CODA = "ours"`, of our arrangement, or `"work"`, of the work itself.
And, if it is needed, `back(s, at)`: what sounds only when one comes back, over the first bars, that begin now at bar `at`: how the last phrase lands."""

import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

from . import guest, render
from .band import Song, lufs, name_of
from .players import RUNS, SOUNDS, called

SR = render.SR
HERE = render.ROOT / "scores" / "orchestra"
LEAD = 0.12  # seconds that Song leaves before its first beat
OVER = 0.7  # LU of the band over the flute, on the whole


def source(id):
    f = HERE / f"{id}.py"
    return f if f.exists() else None


def load(id):
    spec = importlib.util.spec_from_file_location("orchestra_" + re.sub(r"\W", "_", id), source(id))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def never():
    """Those that are not played round and round, and why: `id|why`, or `collection: name|why` for all of one"""
    f = render.ROOT / "texts" / "no-rounds.txt"
    return dict(x.split("|") for x in f.read_text(encoding="utf-8").splitlines() if x)


def rounds(m, no=None):
    """Of a piece as the app has it (piece.json) -> yes, no or pending, and why"""
    no = never() if no is None else no
    if m.get("round"):
        return "yes", load(m["id"]).WHY if source(m["id"]) else ""
    why = no.get(m["id"]) or no.get("collection: " + m["collection"])
    if not why and (m.get("alone") or m.get("duo")):
        why = "It has no band to bring the player back."
    return ("no", why) if why else ("pending", "")


def song(p, sec):
    m = load(p.id)
    s = Song(
        p.id,
        p.bpm,
        p.meter,
        p.bars,
        loop=False,
        hall=getattr(m, "HALL", 2.2),
        loudness=getattr(m, "LOUDNESS", -19),
        clock=lambda q: sec(q) - LEAD,
    )
    m.write(s, p)
    return s


def recorded(s, stems=False):
    """-> what sounds, the report, and each layer"""
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as say:
        s.render(d, stems=stems, wav=True)
        layers = {f.name.split(".")[1]: sf.read(f, dtype="float32")[0] for f in Path(d).glob("*.*.wav")}
        return sf.read(f"{d}/{s.id}.wav", dtype="float32")[0], say.getvalue(), layers


def clean(s):
    """What sounds, for the catalogue: nobody listens to every piece, so what a program is sure of does not go in"""
    x, say, _ = recorded(s)
    if bad := [
        l.strip() for l in say.splitlines() if "with a pop" in l
    ]:  # at the beginning of a note, or anywhere else (`leaps`)
        raise SystemExit(f"{s.id} is not put in the catalogue:\n" + "\n".join(bad))
    return x


def parts(s):
    """{name in the app: [[quarter, quarters, note]]}"""
    out = {}
    for (k, _), v in s.parts.items():
        out.setdefault(called(k), []).extend([q, d, m] for q, d, m, *_ in v)
    return {k: sorted(v) for k, v in out.items()}


def together(fl, acc):
    """The band at its place beside the flute -> the same as render.perform"""
    n = max(len(fl), len(acc))
    fl, acc = np.pad(fl, (0, n - len(fl))), np.pad(acc, ((0, n - len(acc)), (0, 0)))
    acc = acc * 10 ** ((lufs(np.stack([fl, fl], 1)) + OVER - lufs(acc)) / 20)
    return render.master(fl.astype("f4"), acc.astype("f4"))


def twice(p, sec):
    """Two rounds, one after the other, as they are played: what still rings of the first is under the second"""
    s = song(p, sec)
    z = load(p.id).ROUND[0] * p.bar
    turn = sec(z) - sec(0)
    s.clock = lambda q: (sec(q) if q < z else sec(q - z) + turn) - LEAD
    for k, v in s.parts.items():
        s.parts[k] = [n for n in v if n[0] < z - 1e-6] + [(n[0] + z, *n[1:]) for n in v]
    s.curve = [(q, g) for q, g in s.curve if q < z] + [(q + z, g) for q, g in s.curve]
    s.pedals = [x for x in s.pedals if x[0] < z - 1e-6] + [(x[0] + z, *x[1:]) for x in s.pedals]
    s.bars += load(p.id).ROUND[0]
    s.end += z
    if hasattr(load(p.id), "back"):
        load(p.id).back(s, load(p.id).ROUND[0])
    return s, turn


BEFORE = 0.2  # seconds before a bar where one thing goes on as another: the notes of a bow begin a little before their beat
GAP = 2.0  # of silence between the piece and its link


def linked(p, sec):
    """The band once through, and after it the link: the end of a round with the beginning of the next one -> all of it, how long the piece is, and
    where the app finds the link (`at`: the second of the file that is the second 0 of the piece)"""
    s, turn = twice(p, sec)
    x = clean(s)
    if sung := guest.beside(p, load(p.id), x, sec):
        x = guest.add(guest.add(guest.add(x, sung[0]), sung[0], turn), sung[1], turn)
    to, until = (b * p.bar for b in load(p.id).ROUND)
    cut, n = int((sec(until) - BEFORE) * SR), int(0.06 * SR)
    # Until the seam, the first round, that comes from the silence; then the second one, that goes to the end
    once = x[int(turn * SR) :].copy()
    up = np.linspace(0, 1, n, dtype="f4")[:, None]
    once[:cut] = x[:cut]
    once[cut : cut + n] = x[cut : cut + n] * (1 - up) + once[cut : cut + n] * up
    a = int((sec(to) - 2) * SR)
    link = x[a : int((turn + sec(until) + 2) * SR)].copy()
    link[:n] *= up
    link[-SR // 2 :] *= np.linspace(1, 0, SR // 2, dtype="f4")[:, None]
    whole = np.concatenate([once, np.zeros((int(GAP * SR), 2), "f4"), link, np.zeros((2 * SR, 2), "f4")])
    at = (len(once) + int(GAP * SR) - a + int(turn * SR)) / SR
    return whole, len(once), {"to": to, "until": until, "at": round(at, 4), "coda": load(p.id).CODA}


def beside(p, sec, fl):
    """The band beside a flute that is already played -> flute, band, and how it goes round"""
    if hasattr(load(p.id), "ROUND"):
        band, n, around = linked(p, sec)
        fl, acc = together(fl[:n], band)
        return fl[: max(n, int((sec(p.end) + 1.2) * SR))], acc, around
    band = clean(song(p, sec))
    for y in guest.beside(p, load(p.id), band, sec) or ():
        band = guest.add(band, y)
    return *together(fl, band), None


def perform(p, sec, solo):
    """-> flute, band, dry flute, who plays, and how it goes round"""
    fl, _, dry = render.perform(p, {}, sec, solo, p.id)
    fl, acc, around = beside(p, sec, fl)
    return fl, acc, dry, parts(song(p, sec)) | guest.parts(p, load(p.id)), around


# ── Before anybody hears it ──────────────────────────────────────────────────
def entrances(s, sec, layers):
    """How suddenly every held note begins: dB that it rises in its own line, and dB over all the others -> the ones that would startle somebody"""

    def loud(x):
        return 20 * np.log10(np.sqrt(uniform_filter1d((x**2).mean(1), SR // 20).clip(0)) + 1e-6)

    rows, whole = [], sum(layers.values())
    for (k, _), v in s.parts.items():
        if k[0] == "*" or not SOUNDS[k].held:
            continue
        mine, rest = loud(layers[k]), loud(whole - layers[k])
        for q in sorted({n[0] for n in v}):
            i, w = int(sec(q) * SR), int(0.35 * SR)
            top = mine[i : i + w].max()
            rise, over = (
                top - max(mine[max(0, i - int(0.25 * SR)) : i + 1].max(), -60),
                top - rest[i : i + w].mean(),
            )
            if rise > 20 and over > -3 or rise > 9 and over > 2:
                names = "/".join(name_of(n[2]) for n in v if n[0] == q)
                rows.append(
                    f"  {sec(q):6.1f} s, bar {int(q // s.bar)}: {k} {names} rises {rise:.0f} dB, {over:+.0f} over the others"
                )
    return rows


def hurried(s, sec):
    """Notes that a bow or a breath cannot say in time, one after the other: they are for what is struck or plucked"""
    out = []
    for (k, _), v in s.parts.items():
        if k[0] == "*" or not SOUNDS[k].held or k in RUNS:
            continue
        fast = sorted(
            {n[0] for n in v if ("s" in n[3] or "t" in n[3]) and sec(n[0] + n[1]) - sec(n[0]) < 0.26}
        )
        if len(fast) > 5:
            out.append(f"  {k}: {len(fast)} notes, from {sec(fast[0]):.1f} s")
    return out


def rubs(s, solo):
    """Notes a semitone from the flute that stay"""
    out = []
    for (k, _), v in s.parts.items():
        for q, d, m, *_ in v if k[0] != "*" else ():
            for q2, d2, m2 in solo:
                both = min(q + d, q2 + d2) - max(q, q2)
                if (both >= 0.5 and (m2 - m) % 12 in (1, 11)) or (both >= 0.25 and abs(m2 - m) == 1):
                    a = max(q, q2)
                    out.append(
                        (
                            a,
                            f"  bar {int(a // s.bar)} at {a % s.bar:g}: flute {name_of(m2)} with {name_of(m)} ({k}), {both:g}",
                        )
                    )
    return [x for _, x in sorted(set(out))]


def rehearse(p):
    out = render.BUILD / "orchestra"
    out.mkdir(parents=True, exist_ok=True)
    given = hasattr(p, "guide")  # the piece is made, and only its band is new (bt/reband.py)
    sec, solo = p.clock() if given else render.clock(p), p.notes()
    s = song(p, sec)
    apart = song(p, sec)
    apart.parts = type(apart.parts)(list, {(k, k.lstrip("*")): v for (k, _), v in apart.parts.items()})
    band, _, layers = recorded(apart, stems=True)
    for y in guest.beside(p, load(p.id), band, sec) or ():
        band = guest.add(band, y)
    fl = p.guide(sec) if given else render.perform(p, {}, sec, solo, p.id)[0]
    fl, acc = together(fl, band)
    render.save(out / f"{p.id}.mp3", acc + fl[:, None])
    render.save(out / f"{p.id}.band.mp3", acc)
    print(recorded(s)[1].split("files:")[0])
    db = lambda x: 20 * np.log10(np.sqrt((x**2).mean()) + 1e-9)  # noqa: E731
    print("bars    flute  band")
    for b in range(0, p.bars, 4):
        a, z = (int(sec(x * p.bar) * SR) for x in (b, min(b + 4, p.bars)))
        print(f"{b:3} {sec(b * p.bar):4.0f}s {db(fl[a:z]):6.1f}{db(acc[a:z]):6.1f}")
    print("entrances that startle:", *(entrances(s, sec, layers) or ["none"]), sep="\n")
    print("too fast for who plays them:", *(hurried(s, sec) or ["none"]), sep="\n")
    print("rubs with the flute:", *(rubs(s, solo) or ["none"]), sep="\n")


def known():
    from . import folk, lied, pieces, school, world

    songs = [p for p in lied.pieces() if source(p.id)]  # the others keep the piano of their composer
    return {p.id: p for p in pieces.ALL + folk.pieces() + world.pieces() + school.pieces() + songs}


def main():
    all_ours = known()
    if sys.argv[1:2] == ["try"]:
        from .reband import Given

        for i in sys.argv[2:]:
            rehearse(all_ours.get(i) or Given(i))
        return
    if sys.argv[1:2] == ["rounds"]:
        all, no = {}, never()
        for f in sorted((render.ROOT.parent / "app/public/content").glob("*/piece.json")):
            m = json.loads(f.read_text(encoding="utf-8"))
            how, why = rounds(m, no)
            all.setdefault((how, why if how == "no" else ""), []).append(
                m["id"] + (f": {why}" if how == "yes" else "")
            )
        for (how, why), l in sorted(all.items(), reverse=True):
            print(f"{how}, {len(l)}{': ' + why if why else ''}", *l, sep="\n    " if how == "yes" else " ")
        return
    done = {f.stem for f in HERE.glob("*.py")}
    print("written:", *sorted(done))
    print("worked out from the chords:", *(i for i, p in all_ours.items() if i not in done and not p.kids))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
