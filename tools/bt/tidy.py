"""Leaves a finished score as an engraver would, without touching what sounds: every pulse can be seen, the rests are cut where the beats are, each altered note says so.
python -m bt.tidy [id ...]     for pieces already made, without recording them again. The builders call `tidy` themselves."""

import copy
import json
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction as F

from .check import FLAT, OUT, SHARP, cuts, groups, load, ours, pulse

KINDS = [
    (F(b) * k, n, d)
    for b, n in (
        (8, "breve"),
        (4, "whole"),
        (2, "half"),
        (1, "quarter"),
        (F(1, 2), "eighth"),
        (F(1, 4), "16th"),
        (F(1, 8), "32nd"),
        (F(1, 16), "64th"),
    )
    for k, d in ((F(3, 2), 1), (F(1), 0))
]
SIZES = [k for k, *_ in KINDS]
SIGN = {0: "natural", 1: "sharp", -1: "flat", 2: "double-sharp", -2: "flat-flat"}


def rests(t, d, meter):
    """How a silence is written: never over the beginning of a pulse that it does not fill"""
    p, out = pulse(meter), []
    six = p == F(3, 2)
    while d > 0:
        o = t % p
        if six:
            x = (
                3
                if meter[0] == 12 and t % 3 == 0 and d >= 3
                else p
                if o == 0 and d >= p
                else 1
                if o == 0 and d >= 1
                else None
            )
        else:
            x = (
                2
                if meter in ((4, 4), (2, 2), (3, 2), (4, 2)) and t % 2 == 0 and d >= 2
                else 1
                if t % 1 == 0 and d >= 1
                else None
            )
        x = x or next((b for b in (F(1, 2), F(1, 4), F(1, 8), F(1, 16)) if t % b == 0 and d >= b), None)
        if x is None:
            return None
        out.append(F(x))
        t += x
        d -= x
    return out


def lengths(t, d, meter):
    """How a long note is cut in tied ones, so that the pulses can be seen"""
    p, out = pulse(meter), []
    six = p == F(3, 2)
    mid = 2 if meter in ((4, 4), (2, 2)) else None
    one = p if six else F(1)
    while d > 0:
        o = t % one
        room = one - o
        if o and (d <= room or not six and o == F(1, 2) and d == 1 and t + room != mid):
            most = d
        elif o:
            most = room
        elif six:
            most = (
                d
                if d < p
                else max(k * p for k in (1, 2, 4) if k * p <= d and (k == 1 or meter[0] != 12 or t % 3 == 0))
            )
        else:
            most = mid - t if mid and 0 < t < mid < t + d and d not in (2, 3) else d
        x = next((k for k in SIZES if k <= most and (k % one == 0 or six or k < d or k == d)), None)
        if x is None:
            return None
        out.append(x)
        t += x
        d -= x
    return out


def draw(e, d, div):
    """Gives a note or a rest its length"""
    e.find("duration").text = str(int(d * div))
    for k in ("type", "dot"):
        for x in e.findall(k):
            e.remove(x)
    name, dots = next((n, k) for s, n, k in KINDS if s == d)
    at = (
        max(
            i
            for i, x in enumerate(e)
            if x.tag in ("duration", "tie", "instrument", "voice", "footnote", "level")
        )
        + 1
    )
    for x in [ET.Element("type")] + [ET.Element("dot") for _ in range(dots)]:
        if x.tag == "type":
            x.text = name
        e.insert(at, x)
        at += 1


def tie(e, start, stop):
    for x in e.findall("tie"):
        e.remove(x)
    no = e.find("notations")
    if no is not None:
        for x in no.findall("tied"):
            no.remove(x)
    if not start and not stop:
        if no is not None and not len(no):
            e.remove(no)
        return
    if no is None:
        no = ET.Element("notations")
        at = next((i for i, x in enumerate(e) if x.tag in ("lyric", "play")), len(e))
        e.insert(at, no)
    at = list(e).index(e.find("duration")) + 1
    for k in [k for k, on in (("stop", stop), ("start", start)) if on][::-1]:
        e.insert(at, ET.Element("tie", type=k))
        no.insert(0, ET.Element("tied", type=k))


def beam(L, meter):
    """Quavers joined pulse by pulse"""
    p = pulse(meter)
    p = p if p == F(3, 2) else F(1)
    runs, run = [], []
    for t, e in L:
        k = (
            {"eighth": 1, "16th": 2, "32nd": 3, "64th": 4}.get(e.findtext("type"), 0)
            if e.find("rest") is None
            else 0
        )
        for x in e.findall("beam"):
            e.remove(x)
        if run and (not k or t // p != run[0][0] // p):
            runs.append(run)
            run = []
        if k:
            run.append((t, e, k))
    for r in runs + [run]:
        if len(r) < 2:
            continue
        for i, (_, e, k) in enumerate(r):
            l, n = r[i - 1][2] if i else 0, r[i + 1][2] if i + 1 < len(r) else 0
            at = (
                max(
                    j
                    for j, x in enumerate(e)
                    if x.tag
                    in ("type", "dot", "accidental", "time-modification", "stem", "notehead", "staff")
                )
                + 1
            )
            for b in range(1, k + 1):
                x = ET.Element("beam", number=str(b))
                x.text = (
                    "continue"
                    if l >= b and n >= b
                    else "end"
                    if l >= b
                    else "begin"
                    if n >= b
                    else "backward hook"
                    if l
                    else "forward hook"
                )
                e.insert(at, x)
                at += 1


def sung(notes):
    """What sounds, with the tied notes joined"""
    out, bars = [], {}
    at = F(0)
    for n in notes:
        bars.setdefault(id(n.measure), []).append(n)
    for L in bars.values():
        for n in L:
            if n.midi and not n.grace:
                if "stop" in n.tie and any(x[1] == n.midi and x[2] == at + n.t for x in out[-8:]):
                    x = next(x for x in out[-8:] if x[1] == n.midi and x[2] == at + n.t)
                    x[2] += n.d
                else:
                    out.append([at + n.t, n.midi, at + n.t + n.d])
        at += L[0].size
    return out


def tidy(path, notes=True):
    """`notes`: also the long notes and the beams (not in what is copied from an edition, which keeps them as they were). -> how many things have changed"""
    root, all_, bars = load(path)
    part = root.find("part")
    before = sung(all_)
    n_ = 0
    for e in (root.find("part-list/score-part"), part):  # music21 makes up another name each time
        if e.get("id") != "P1":
            e.set("id", "P1")
            n_ += 1
    div = 1
    divs = {}
    for m in part.findall("measure"):
        div = int(m.findtext("attributes/divisions") or div)
        divs[id(m)] = div
    for m in part.findall("measure"):  # a mark that some program did not understand, and wrote as this word
        for x in m.findall("direction"):
            if (
                x.find(".//other-dynamics") is not None
                and (x.findtext(".//other-dynamics") or "other-dynamics").strip() in ("", "other-dynamics")
                and not any(x.find(".//" + k) is not None for k in ("words", "wedge", "metronome"))
            ):
                m.remove(x)
                n_ += 1
    if any(d % 16 for d in divs.values()):  # room for the shortest rests
        for e in part.iter():
            if e.tag in ("divisions", "duration") and e.text:
                e.text = str(int(e.text) * 16)
        divs = {k: d * 16 for k, d in divs.items()}
    by = {}
    for n in all_:
        by.setdefault(id(n.measure), []).append(n)
    for g in groups(all_) if notes else []:  # a bracket for each pulse
        for n in cuts(g):
            a = g[g.index(n) - 1].el
            n_ += 1
            for e, kind in ((a, "stop"), (n.el, "start")):
                x = e.find("notations")
                if x is None:
                    x = ET.Element("notations")
                    at = max(i for i, y in enumerate(e) if y.tag not in ("lyric", "play", "listen")) + 1
                    e.insert(at, x)
                ET.SubElement(x, "tuplet", type=kind, **({"bracket": "yes"} if kind == "start" else {}))
    for L in by.values():
        m = L[0].measure
        div = divs[id(m)]
        meter = L[0].meter
        plain = (
            len({n.voice for n in L}) == 1
            and not any(n.chord for n in L)
            and len(L) == len(m.findall("note"))
        )
        touched = False
        if not plain:
            continue
        row = []
        i = 0
        while i < len(L):  # what goes together: a silence, a note with those tied to it
            n = L[i]
            j = i + 1

            def simple(x):
                return not x.grace and x.num is None and x.type is not None or x.whole

            if n.rest and simple(n) and n.el.find("notations") is None:
                while (
                    j < len(L)
                    and L[j].rest
                    and simple(L[j])
                    and L[j].el.find("notations") is None
                    and L[j].measure is m
                    and list(m).index(L[j].el) == list(m).index(L[j - 1].el) + 1
                ):
                    j += 1
                row.append(("rest", L[i:j]))
            elif notes and n.midi and simple(n):
                while (
                    j < len(L)
                    and "start" in L[j - 1].tie
                    and "stop" in L[j].tie
                    and simple(L[j])
                    and L[j].midi == n.midi
                ):
                    j += 1
                row.append(("note", L[i:j]))
            else:
                row.append(("as it is", L[i:j]))
            i = j
        for kind, G in row:
            if kind == "as it is":
                continue
            t, d = G[0].t, sum(n.d for n in G)
            if kind == "rest":
                if d == G[0].size:
                    want = [d]
                else:
                    want = rests(t, d, meter)
                if want is None or [n.d for n in G] == want:
                    continue
            else:
                want = lengths(t, d, meter)
                if want is None or [n.d for n in G] == want:
                    continue
            at = list(m).index(G[0].el)
            touched = True
            n_ += 1
            new = []
            ends = "start" in G[-1].tie
            begins = "stop" in G[0].tie
            for k, x in enumerate(want):
                e = copy.deepcopy(G[0].el)
                if kind == "rest" and d == G[0].size:
                    e.find("duration").text = str(int(d * div))
                    e.find("rest").set("measure", "yes")
                    for q in ("type", "dot"):
                        for y in e.findall(q):
                            e.remove(y)
                else:
                    draw(e, x, div)
                if kind == "note":
                    if k:
                        for q in ("accidental",):
                            for y in e.findall(q):
                                e.remove(y)
                    tie(e, k < len(want) - 1 or ends, k > 0 or begins)
                new.append(e)
            for n in G:
                m.remove(n.el)
            for k, e in enumerate(new):
                m.insert(at + k, e)
        loose = notes and any(
            a.midi
            and b.midi
            and a.type in ("eighth", "16th")
            and b.type in ("eighth", "16th")
            and not a.beams
            and not b.beams
            and a.t % pulse(meter) == 0
            and b.t // pulse(meter) == a.t // pulse(meter)
            for a, b in zip(L, L[1:])
        )
        if notes and (touched or loose) and not any(n.num or n.grace for n in L):
            t = L[0].t
            T = []
            for e in m.findall("note"):
                T.append((t, e))
                t += F(int(e.findtext("duration")), div)
            old = [[(x.get("number"), x.text) for x in e.findall("beam")] for _, e in T]
            beam(T, meter)
            n_ += loose and old != [[(x.get("number"), x.text) for x in e.findall("beam")] for _, e in T]
    ET.ElementTree(root).write(path, encoding="UTF-8", xml_declaration=True)
    root, all_, bars = load(path)
    sharps = 0
    m = None
    state = {}
    for n in all_:  # a note that would be read otherwise says what it is
        if n.name is None:
            continue
        if n.measure is not m:
            m = n.measure
            k = m.find("attributes/key")
            state = {}
            for q in root.find("part").findall("measure"):
                if q.find("attributes/key") is not None:
                    sharps = int(q.findtext("attributes/key/fifths"))
                if q is m:
                    break
            sig = dict.fromkeys(SHARP[: max(0, sharps)], 1) | dict.fromkeys(FLAT[: max(0, -sharps)], -1)
        l, alt, o = n.name
        if (
            notes
            and n.acc is not None
            and state.get((l, o)) == n.acc == alt
            and not n.el.find("accidental").attrib
        ):
            n.el.remove(n.el.find("accidental"))
            n_ += 1  # already said in this bar
        elif n.acc is not None:
            state[l, o] = n.acc
        elif "stop" not in n.tie and state.get((l, o), sig.get(l, 0)) != alt:
            x = ET.Element("accidental")
            x.text = SIGN[alt]
            at = (
                max(i for i, y in enumerate(n.el) if y.tag in ("type", "dot", "duration", "tie", "voice")) + 1
            )
            n.el.insert(at, x)
            state[l, o] = alt
            n_ += 1
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="UTF-8", xml_declaration=True)
    after = sung(load(path)[1])
    assert before == after, (
        f"{path}: tidying changed the music: {[x for x in zip(before, after) if x[0] != x[1]][:3]}"
    )
    return int(n_)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for f in sorted(OUT.glob("*/piece.json")):
        if sys.argv[1:] and f.parent.name not in sys.argv[1:]:
            continue
        m = json.loads(f.read_text(encoding="utf-8"))
        for s in sorted(f.parent.glob("score*.musicxml")):
            k = tidy(s, ours(m))
            if k:
                print(f.parent.name, k, flush=True)
