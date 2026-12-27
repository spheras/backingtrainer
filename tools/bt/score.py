"""Writes the solo part as MusicXML and proves that Verovio, which draws it in the app, reads exactly the same notes."""

import re

import verovio
from music21 import clef, duration, interval, metadata, meter, note, stream, tie
from music21 import key as mkey
from music21 import pitch as mpitch
from music21.common import opFrac


def keyname(k):
    k = mkey.Key(k)
    a = {-1: "♭", 0: "", 1: "♯"}[int(k.tonic.alter)]
    return f"{k.tonic.step}{a} {k.mode}"


def pieces(t, d, beat=1.0):
    """A note with thirds of a beat in it is written beat by beat, tied: a triplet that swallows a half note cannot be read"""

    def odd(x):
        return abs(x * 16 - round(x * 16)) > 1e-3

    out = []
    if not odd(t) and not odd(d):
        return [d]
    while d > 1e-4:
        step = min(
            d, beat - t % beat if t % beat > 1e-4 and beat - t % beat > 1e-4 else max(beat, d // beat * beat)
        )
        out.append(step)
        t += step
        d -= step
    return out


def spell(p, line):
    """The notes that lead to another one, written as what they are: the semitone below, between two equal notes (F sharp, E sharp, F sharp),
    and the third of a chord (A sharp over F#7)"""
    steps = "CDEFGAB"

    def name(n, step):
        for x in (n.pitch.octave - 1, n.pitch.octave, n.pitch.octave + 1):
            for sign in ("", "#", "-"):
                y = mpitch.Pitch(f"{step}{sign}{x}")
                if y.midi == n.pitch.midi:
                    n.pitch = y

    for a, b, c in zip(line, line[1:], line[2:]):
        if (
            a.pitch.midi == c.pitch.midi == b.pitch.midi + 1
            and b.pitch.step == a.pitch.step
            and a.pitch.alter >= 0
        ):
            name(b, steps[steps.index(a.pitch.step) - 1])
    bars = [x.split() for x in p.chords.split("|")]
    for n in line if not p.shift else ():
        q = float(n.getOffsetInHierarchy(n.activeSite)) if n.activeSite else float(n.offset)
        i = min(int(q // p.bar), len(bars) - 1)
        sym = bars[i][min(int((q - i * p.bar) / p.bar * len(bars[i])), len(bars[i]) - 1)]
        root, kind = re.match(r"([A-G][#b]?)(.*)", sym).groups()
        third = steps[(steps.index(root[0]) + 2) % 7]
        pc = (dict(zip(steps, (0, 2, 4, 5, 7, 9, 11)))[root[0]] + root.count("#") - root.count("b") + 4) % 12
        if (
            n.pitch.alter
            and n.pitch.midi % 12 == pc
            and n.pitch.step != third
            and kind[:1] not in ("m", "d", "s")
        ):
            name(n, third)


def write(p, path):
    part = stream.Part(id="P1")
    part.partName = "Flute"
    k = mkey.Key(p.key)
    part.insert(0, clef.TrebleClef())
    part.insert(0, k)
    part.insert(0, meter.TimeSignature(f"{p.meter[0]}/{p.meter[1]}"))
    move = None
    if p.shift:
        a = mpitch.Pitch(mkey.Key(p.wkey).tonic.name + "4")
        b = mpitch.Pitch(k.tonic.name + "4")
        while b.midi - a.midi < p.shift:
            b.octave += 1
        while b.midi - a.midi > p.shift:
            b.octave -= 1
        assert b.midi - a.midi == p.shift, f"{p.id}: shift {p.shift} does not go from {p.wkey} to {p.key}"
        move = interval.Interval(a, b)
    t = 0
    d = 1.0
    for tok in p.melody.replace("|", " ").split():
        nm, _, dur = tok.partition(":")
        d = float(dur) if dur else d
        cut = pieces(t, d) if p.meter[1] == 4 else [d]
        for i, k in enumerate(cut):
            x = note.Rest() if nm == "R" else note.Note(nm[0] + nm[1:-1].replace("b", "-") + nm[-1])
            if nm != "R" and move:
                x.pitch = x.pitch.transpose(move)
            if nm != "R" and len(cut) > 1:
                x.tie = tie.Tie("start" if i == 0 else "stop" if i == len(cut) - 1 else "continue")
            x.duration = duration.Duration(opFrac(k))
            part.insert(opFrac(t), x)
            t = float(opFrac(t + k))
    spell(p, [n for n in part.flatten().notes if not n.tie or n.tie.type == "start"])
    q = part.makeNotation()
    s = stream.Score()
    s.metadata = metadata.Metadata(title=p.title, composer=p.composer)
    s.insert(0, q)
    s.write("musicxml", str(path))
    x = path.read_text(encoding="utf-8").replace(' print-object="no" print-spacing="yes"', "")
    x = re.sub(r"<accidental>natural</accidental>\s*(?=<)", lambda m: m.group(0), x)
    path.write_text(x, encoding="utf-8")


def verify(path, expected=None):
    """-> [[q, dur, midi], ...], end, bars   as the app will see them"""
    v = verovio.toolkit()
    v.setOptions({"breaks": "none", "header": "none", "footer": "none"})
    assert v.loadFile(str(path)), f"{path}: Verovio cannot read it"
    v.renderToMIDI()
    tm = v.renderToTimemap({"includeMeasures": True, "includeRests": True})
    on, out, bars = {}, [], []
    for e in tm:
        q = e["qstamp"]
        for i in e.get("off", []):
            if i in on:
                a, m = on.pop(i)
                out.append([round(a, 4), round(q - a, 4), m])
        if "measureOn" in e:
            bars.append(round(q, 4))
        for i in e.get("on", []):
            m = v.getMIDIValuesForElement(i)
            on[i] = (q, m["pitch"])
    out.sort()
    end = tm[-1]["qstamp"]
    if expected is not None:
        want = sorted([round(q, 4), m] for q, d, m in expected)
        # Verovio reports each tied piece of a note; only the first one has to match an onset
        got = {(q, m) for q, d, m in out}
        miss = [w for w in want if tuple(w) not in got]
        starts = {q for q, m in want}
        extra = [
            x
            for x in out
            if x[0] not in starts and not any(q < x[0] < q + d + 1e-3 and m == x[2] for q, d, m in expected)
        ]
        assert not miss and not extra, (
            f"{path}: score and performance differ. missing {miss[:5]} extra {extra[:5]}"
        )
    return out, end, bars
