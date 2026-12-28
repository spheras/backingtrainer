"""A work written for the piano (or for others) turned into a first draft for flute and piano: the tune to the flute, and all the rest, as the composer wrote it, to the piano.

  python -m bt.adapt SOURCE --look                 what is in it, and in which keys the tune fits the flute
  python -m bt.adapt SOURCE NAME [options]         writes scores/abc/NAME.abc (flute) and NAME.band (piano), to be corrected by hand and played by bt.adapted

SOURCE is a MusicXML, or a .json of PDMX (no staves nor voices there: they are guessed). Options:
  --up N          semitones for the flute; the piano goes to the same key by the shortest way (--piano 1: an octave higher than that). The key is chosen with the fewest accidentals (--fifths N to choose: -3 is three flats)
  --bars A-B      only those bars of the source (numbers as --look shows them, from 1)
  --pick "1-8:s1v1 9-12:s2v5 13:top 14-15:none"    whose the tune is: a voice of a stave, a whole stave (s3: its highest), the highest note of all that sounds, or nobody; all:s3 for every bar. Without it, the first voice of the upper stave (in a .json, the highest)
  --floor N       below this MIDI note, before moving anything, it is not tune
  --oct "9-16:1 20:-1"    octaves for the flute alone, in those bars
  --double "1-8"  the piano keeps the tune too in those bars
  --to FOLDER     somewhere else than scores/abc
  --split N       in a .json, from which MIDI note upwards is the right hand (60)

It is a draft, and never more: what a flautist does with it (breaths, slurs, octaves, where the piano sings instead) is decided by whoever reads it. What it could not write it says at the end."""

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass, field
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "scores" / "abc"
LETTERS = "FCGDAEB"
PC = dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11)))
MAJORS = dict(
    zip(range(-7, 8), "Cb Gb Db Ab Eb Bb F C G D A E B F# C#".split())
)  # those of copied.SHARPS go from -6 to 6
SIZES = [F(x) for x in "8 6 4 3 2 3/2 1 3/4 1/2 3/8 1/4 3/16 1/8 3/32 1/16 1/32".split()]
LOUD = {"ppp", "pp", "p", "mp", "mf", "f", "ff", "fff", "sf", "sfz", "fz", "fp"}


@dataclass
class Ev:
    q: F  # from the start of its bar
    d: F
    keys: list  # [[letter, alteration, octave, tied to the next]]
    staff: int = 1
    voice: str = "1"
    marks: list = field(default_factory=list)
    grace: list = field(default_factory=list)
    opens: int = 0
    closes: int = 0


@dataclass
class Bar:
    size: F
    meter: tuple
    fifths: int
    evs: list = field(default_factory=list)
    dirs: list = field(default_factory=list)  # [(quarter, kind, value)]
    start: str = ""
    end: str = ""
    ending: int = 0


def midi(k):
    return PC[k[0]] + k[1] + 12 * (k[2] + 1)


# ------------------------------------------------------------------ reading


def from_xml(path):
    if zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        name = next(n for n in z.namelist() if n.endswith((".xml", ".musicxml")) and "META" not in n)
        root = ET.fromstring(z.read(name))
    else:
        root = ET.parse(path).getroot()
    assert root.tag == "score-partwise", root.tag
    parts = root.findall("part")
    out, below = [], 0
    for p in parts:
        div, meter, fifths, staves = 1, (4, 4), 0, 1
        for i, m in enumerate(p.findall("measure")):
            if i == len(out):
                out.append(Bar(F(0), meter, fifths))
            b, at, last, small = out[i], F(0), None, defaultdict(list)
            for e in m:
                if e.tag == "attributes":
                    div = int(e.findtext("divisions") or div)
                    staves = int(e.findtext("staves") or staves)
                    if e.find("key/fifths") is not None:
                        fifths = int(e.findtext("key/fifths"))
                    if e.find("time/beats") is not None:
                        meter = (int(e.findtext("time/beats")), int(e.findtext("time/beat-type")))
                    if not at:
                        b.meter, b.fifths = meter, fifths
                    elif e.find("key") is not None:
                        b.dirs.append((at, "warning", f"the key changes inside the bar: {fifths}"))
                elif e.tag in ("backup", "forward"):
                    at += F(int(e.findtext("duration")), div) * (1 if e.tag == "forward" else -1)
                    b.size = max(b.size, at)
                elif e.tag == "note":
                    v, s = e.findtext("voice") or "1", below + int(e.findtext("staff") or 1)
                    d = F(int(e.findtext("duration") or 0), div)
                    k = None
                    if e.find("pitch") is not None:
                        k = [
                            e.findtext("pitch/step"),
                            int(float(e.findtext("pitch/alter") or 0)),
                            int(e.findtext("pitch/octave")),
                            any(t.get("type") == "start" for t in e.findall("tie")),
                        ]
                    if e.find("grace") is not None:
                        if k:
                            small[v].append(k)
                        continue
                    if e.find("chord") is not None and last:
                        if k:
                            last.keys.append(k)
                    else:
                        last = Ev(at, d, [k] if k else [], s, v, grace=small.pop(v, []))
                        if e.get("print-object") != "no" or k:
                            b.evs.append(last)
                        at += d
                        b.size = max(b.size, at)
                    for n in e.findall("notations"):
                        for x in n.iter():
                            t = {
                                "staccato": ".",
                                "staccatissimo": ".",
                                "accent": "L",
                                "strong-accent": "L",
                                "tenuto": "M",
                                "detached-legato": "M",
                                "fermata": "H",
                                "arpeggiate": "R",
                                "trill-mark": "T",
                                "inverted-mordent": "!prall!",
                                "mordent": "!mordent!",
                                "turn": "!turn!",
                                "inverted-turn": "!turn!",
                                "tremolo": "tremolo",
                            }.get(x.tag)
                            if t and t not in last.marks:
                                last.marks.append(t)
                            if x.tag == "slur" and x.get("type") == "start":
                                last.opens += 1
                            if x.tag == "slur" and x.get("type") == "stop":
                                last.closes += 1
                elif e.tag == "direction":
                    q = at + F(int(e.findtext("offset") or 0), div)
                    for x in e.iter():
                        if x.tag == "dynamics":
                            b.dirs += [(q, "loud", y.tag) for y in x if y.tag in LOUD]
                        elif x.tag == "wedge":
                            b.dirs.append((q, "wedge", x.get("type")))
                        elif x.tag == "words" and (x.text or "").strip():
                            b.dirs.append((q, "words", " ".join(x.text.split())))
                        elif x.tag == "pedal":
                            b.dirs.append((q, "pedal", x.get("type")))
                        elif x.tag == "sound" and x.get("tempo"):
                            b.dirs.append((q, "tempo", float(x.get("tempo"))))
                        elif x.tag in ("segno", "coda"):
                            b.dirs.append((q, "warning", x.tag))
                elif e.tag == "barline":
                    r = e.find("repeat")
                    if r is not None:
                        if r.get("direction") == "forward":
                            b.start = "repeat"
                        else:
                            b.end = "repeat"
                    elif e.findtext("bar-style") in ("light-light",):
                        b.end = b.end or "double"
                    x = e.find("ending")
                    if x is not None and x.get("type") == "start":
                        b.ending = int(re.match(r"\d", x.get("number") or "1")[0])
            for g in small.values():
                b.dirs.append((at, "warning", f"small notes at the end of the bar: {' '.join(map(say, g))}"))
        below += staves
    return out


def from_json(path, split=60):
    """The notes of PDMX: only when, how long and which, with the repeats already played"""
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    r = d["resolution"]

    def when(t):
        for k in (1, 2, 4, 8, 16, 32, 3, 6, 12, 24, 5, 10, 20, 7, 14, 28, 9, 18, 11, 13, 22, 48):
            x = F(round(F(t, r) * k), k)
            if abs(x * r - t) <= F(6, 10):
                return x
        return F(t, r).limit_denominator(96)

    heads = sorted({when(b["time"]) for b in d["barlines"]})
    end = max(when(n["time"] + n["duration"]) for t in d["tracks"] for n in t["notes"])
    heads = [h for h in heads if h < end]
    if not heads or heads[0]:
        heads.insert(0, F(0))
    out = []
    for a, b in zip(heads, [*heads[1:], None]):
        ts = [x for x in d["time_signatures"] if when(x["time"]) <= a] or d["time_signatures"][:1]
        ks = [x for x in d["key_signatures"] if when(x["time"]) <= a and x["fifths"] is not None]
        mt = (ts[-1]["numerator"], ts[-1]["denominator"]) if ts else (4, 4)
        size = b - a if b is not None else max(F(4 * mt[0], mt[1]), end - a)
        out.append(Bar(size, mt, ks[-1]["fifths"] if ks else 0))

    def place(q):
        i = bisect_right(heads, q) - 1
        return i, q - heads[i]

    kinds = {"staccato": ".", "accent": "L", "sforzato": "L", "tenuto": "M", "fermata": "H"}
    notes = defaultdict(list)
    keyed = [
        t["program"] < 8 or t["program"] == 46 for t in d["tracks"]
    ]  # the piano, the harpsichord and the harp have two staves
    if len(keyed) > 1:
        print(
            "staves of each track:",
            *(f"{t['name'] or t['program']} s{1 + n + sum(keyed[:n])}" for n, t in enumerate(d["tracks"])),
        )
    for n0, t in enumerate(d["tracks"]):
        first = 1 + n0 + sum(keyed[:n0])
        small = []
        for n in sorted(t["notes"], key=lambda n: (n["time"], not n["is_grace"], n["pitch"])):
            m = re.match(r"([A-G])([#b]*)", n["pitch_str"] or "")
            if m:
                a = m[2].count("#") - m[2].count("b")
                k = [m[1], a, (n["pitch"] - PC[m[1]] - a) // 12 - 1, False]
                if midi(k) != n["pitch"]:
                    k = spell(n["pitch"], 0)
            else:
                k = spell(n["pitch"], 0)
            if n["is_grace"]:
                small.append(k)
                continue
            q, x = when(n["time"]), when(n["duration"])
            staff = first + (keyed[n0] and n["pitch"] < split)
            while x > 0:
                i, at = place(q)
                here = min(x, out[i].size - at)
                notes[i, at, here, staff].append([k[:3] + [x > here], small])
                small, q, x = [], q + here, x - here
    for (i, at, here, staff), L in sorted(notes.items(), key=lambda x: x[0][:2]):
        out[i].evs.append(Ev(at, here, [k for k, _ in L], staff, "", grace=[g for _, s in L for g in s]))
    for b in out:  # voices: whoever does not overlap follows the one before
        for staff in {e.staff for e in b.evs}:
            free = []
            for e in sorted(
                (e for e in b.evs if e.staff == staff), key=lambda e: (e.q, -max(map(midi, e.keys)))
            ):
                n = next((n for n, q in enumerate(free) if q <= e.q), None)
                if n is None:
                    n = len(free)
                    free.append(F(0))
                free[n], e.voice = e.q + e.d, str(n + 1)
    for x in [*d.get("annotations", []), *(a for t in d["tracks"] for a in t.get("annotations", []))]:
        a = x["annotation"]
        i, q = place(min(when(x["time"]), end - F(1, 16)))
        if a["name"] == "Dynamic" and a.get("subtype") in LOUD:
            out[i].dirs.append((q, "loud", a["subtype"]))
        elif a["name"] == "Articulation" and a.get("subtype") in kinds:
            for e in out[i].evs:
                if e.q == q and kinds[a["subtype"]] not in e.marks:
                    e.marks.append(kinds[a["subtype"]])
        elif a["name"] == "Text" and a.get("text"):
            out[i].dirs.append((q, "words", re.sub(r"<[^>]*>", "", a["text"]).strip()))
    seen = None
    for x in d.get("tempos", []):
        i, q = place(min(when(x["time"]), end - F(1, 16)))
        if x["qpm"] != seen:
            out[i].dirs.append((q, "tempo", x["qpm"]))
            seen = x["qpm"]
        t = re.sub(r"<[^>]*>", "", x.get("text") or "").strip()
        if t:
            out[i].dirs.append((q, "words", t))
    return out


def load(path, split=60):
    bars = from_json(path, split) if str(path).endswith(".json") else from_xml(path)
    for b in bars:  # the number of the metronome is already in `tempo`
        b.dirs = [x for x in b.dirs if x[1] != "words" or not re.search(r"unicode|^\W*=|= ?\d+", x[2])]
    return bars


# ------------------------------------------------------------------ moving


def spell(m, fifths):
    """A name for a MIDI note, near the key"""
    best = min(
        (
            (i + 7 * a, LETTERS[i], a)
            for a in (-1, 0, 1)
            for i in range(7)
            if (PC[LETTERS[i]] + a - m) % 12 == 0
        ),
        key=lambda x: abs(x[0] - fifths - 2),
    )
    return [best[1], best[2], (m - PC[best[1]] - best[2]) // 12 - 1, False]


def moved(k, up, df):
    """The same note `up` semitones higher, in a key with `df` fifths more"""
    p = LETTERS.index(k[0]) + 7 * k[1] + df
    a, n = divmod(p, 7)
    m = midi(k) + up
    if abs(a) > 2:
        return spell(m, 0)[:3] + k[3:]
    return [LETTERS[n], a, (m - PC[LETTERS[n]] - a) // 12 - 1, *k[3:]]


def fifths_of(up, was):
    """The key with fewest signs that is `up` semitones from the one with `was` fifths"""
    return min((f for f in range(-6, 7) if (f - was) * 7 % 12 == up % 12), key=abs)


def near_key(f, df):
    """How many fifths to add in a bar whose key has `f`: `df`, or its enharmonic if that key would have more than six signs"""
    return df - 12 if f + df > 6 else df + 12 if f + df < -6 else df


def ranges(text):
    """ "1-8:s1v1 9:x", "all:s3" -> {bar: what}, with the bars from 0"""
    out = {}
    for x in (text or "").split():
        a, _, w = x.partition(":")
        a = a.replace("all", "1-9999")
        a, _, b = a.partition("-")
        out |= dict.fromkeys(range(int(a) - 1, int(b or a)), w)
    return out


def tune(bars, pick, floor, voices):
    """-> for each bar, the notes of the flute: [(event, key)]"""
    out = []
    for i, b in enumerate(bars):
        w = pick.get(
            i, "s1v" + min((e.voice for e in b.evs if e.staff == 1), default="1") if voices else "top"
        )
        mine = []
        if w == "top" or re.fullmatch(r"s\d", w):
            s = int(w[1:]) if w != "top" else 0
            L = sorted(
                ((e, max(e.keys, key=midi)) for e in b.evs if e.keys and s in (0, e.staff)),
                key=lambda x: (x[0].q, -midi(x[1]), -x[0].d),
            )
            for e, k in L:
                if midi(k) < floor or mine and mine[-1][0].q == e.q:
                    continue
                if mine and mine[-1][0].q + mine[-1][0].d > e.q and midi(mine[-1][1]) > midi(k):
                    continue
                mine.append((e, k))
        elif w != "none":
            s, v = re.fullmatch(r"s(\d+)v(\w+)", w).groups()
            mine = [
                (e, max(e.keys, key=midi))
                for e in sorted(b.evs, key=lambda e: e.q)
                if e.staff == int(s) and e.voice == v and e.keys
            ]
            mine = [x for x in mine if midi(x[1]) >= floor]
        out.append(mine)
    return out


# ------------------------------------------------------------------ writing


def say(k):
    a = {0: "", 1: "#", -1: "b", 2: "##", -2: "bb"}[k[1]]
    return f"{k[0]}{a}{k[2]}"


def number(x):
    return (
        ""
        if x == 1
        else str(x.numerator)
        if x.denominator == 1
        else f"{x.numerator if x.numerator > 1 else ''}/{x.denominator}"
    )


class Pen:
    """The names of the notes in one bar: an accidental is written when the bar has not said it"""

    def __init__(s, fifths, always=False):
        order = LETTERS if fifths > 0 else LETTERS[::-1]
        s.own = dict.fromkeys(order[: abs(fifths)], 1 if fifths > 0 else -1)
        s.said = {}

    def __call__(s, k):
        n, a, o = k[:3]
        t = (
            ""
            if s.said.get((n, o), s.own.get(n, 0)) == a
            else {0: "=", 1: "^", -1: "_", 2: "^^", -2: "__"}[a]
        )
        s.said[n, o] = a
        return t + (n + "," * (4 - o) if o <= 4 else n.lower() + "'" * (o - 5))


def cut(d):
    """A length in those that can be written, the longest first"""
    out = []
    while d > 0:
        x = next((s for s in SIZES if s <= d), None)
        if x is None:
            return [*out, d]
        out.append(x)
        d -= x
    return out


def groups(L):
    """[(q, d, …)] -> how many notes from each one make a triplet or something of the kind, and what cannot be written"""
    out, odd, i = {}, [], 0
    while i < len(L):
        q, d = L[i][:2]
        if d.denominator % 3 == 0:
            j, t = i, F(0)
            while j < len(L) and (not t or (q + t).denominator % 3 == 0):
                t += L[j][1]
                j += 1
            out[i] = (j - i, len({x[1] for x in L[i:j]}) == 1)
            i = j
        else:
            if d.denominator & (d.denominator - 1):
                odd.append(q)
            i += 1
    return out, odd


def slurs(bars, own):
    """One slur at a time, that begins and ends inside what is played in a row: {event: (opens, closes)}"""
    out, first, last = {}, None, None

    def shut():
        nonlocal first
        if first is not None and last is not first:
            out[id(first)] = (1, out.get(id(first), (0, 0))[1])
            out[id(last)] = (out.get(id(last), (0, 0))[0], 1)
        first = None

    for b, mine in zip(bars, own):
        if b.start or b.ending:
            shut()
        for e, _ in mine:
            if first is not None and e.closes:
                last = e
                shut()
            if first is None and e.opens:
                first = e
            last = e
        if b.end:
            shut()
    shut()
    return out


def flute(bars, own, unit, octs, up, plain, notes):
    """The text of the flute"""
    bows = slurs(bars, own)
    lines, was, meter = [], None, None
    begins = [b.start == "repeat" for b in bars[1:]] + [False]
    for i, (b, mine) in enumerate(zip(bars, own)):
        df = near_key(b.fifths, plain)
        f = b.fifths + df
        L, q = [], F(0)
        for n, (e, k) in enumerate(mine):
            d = e.d
            if n + 1 < len(mine):
                d = min(d, mine[n + 1][0].q - e.q)
            if e.q > q:
                L.append([q, e.q - q, None, None])
            L.append([e.q, d, e, moved([*k[:2], k[2] + int(octs.get(i, 0)), k[3] and d == e.d], up, df)])
            q = e.q + d
        if q < b.size:
            L.append([q, b.size - q, None, None])
        whole = []  # what can be written with one head
        for q, d, e, k in L:
            x = [d] if d.denominator % 3 == 0 or d.denominator % 5 == 0 or d.denominator % 7 == 0 else cut(d)
            for j, y in enumerate(x):
                whole.append(
                    [q, y, e, k and [*k[:3], k[3] if j == len(x) - 1 else True], j == 0, j == len(x) - 1]
                )
                q += y
        tups, odd = groups(whole)
        if odd:
            notes.append(
                f"flute, bar {i + 1}: lengths that are not written like this, at {', '.join(map(str, odd))}"
            )
        pen, text, left = Pen(f), "", 0
        head = ("|: " if b.start == "repeat" and not i else "") + (f"[{b.ending} " if b.ending else "")
        if was is not None and f != was:
            head += f"[K:{MAJORS[f]}]"
        if meter and b.meter != meter:
            head += f"[M:{b.meter[0]}/{b.meter[1]}]"
        was, meter = f, b.meter
        dirs = sorted((x for x in b.dirs if x[1] in ("loud", "wedge", "words")), key=lambda x: x[0])
        open_ = ""
        for j, (q, d, e, k, first, last) in enumerate(whole):
            if j in tups:
                n, same = tups[j]
                text += "(3" if n == 3 and same else "(6" if n == 6 and same else f"(3:2:{n}"
                left = n
            while dirs and dirs[0][0] < q + d:
                _, w, x = dirs.pop(0)
                if w == "loud":
                    text += f"!{x}!"
                elif w == "words":
                    x = x.replace('"', "")
                    text += f'"^{x}"'
                elif x in ("crescendo", "diminuendo"):
                    open_ = "<" if x == "crescendo" else ">"
                    text += f"!{open_}(!"
                elif x == "stop":
                    text += f"!{open_ or '<'})!"
            size = number(d * (F(3, 2) if left else 1) / unit)
            left = max(0, left - 1)
            if not e:
                text += f"z{size}"
            else:
                if first:
                    if e.grace:
                        text += (
                            "{"
                            + "".join(
                                pen(moved([*g[:2], g[2] + int(octs.get(i, 0)), False], up, df))
                                for g in e.grace
                            )
                            + "}"
                        )
                    text += "(" * bows.get(id(e), (0, 0))[0]
                    text += "".join(m for m in e.marks if m not in ("R", "tremolo"))
                    if "tremolo" in e.marks:
                        notes.append(f"flute, bar {i + 1}: a tremolo")
                text += pen(k) + size + ("-" if k[3] else "")
                if last:
                    text += ")" * bows.get(id(e), (0, 0))[1]
            if (q + d).denominator == 1 and not left and j < len(whole) - 1:
                text += " "
        close = {"repeat": ":|", "double": "||"}.get(b.end, "|")
        if begins[i]:
            close = ":|:" if close == ":|" else "|:"
        lines.append(head + text + " " + ("|]" if i == len(bars) - 1 and close == "|" else close))
    return lines


def piano(bars, gone, unit, up, plain, notes):
    """The text of each stave: gone, the keys that the flute has taken"""
    staves = sorted({e.staff for b in bars for e in b.evs})
    out, lows = {}, {}
    was = {}
    for s in staves:
        lines, meter, f0 = [], None, None
        lows[s] = sorted(midi(k) for b in bars for e in b.evs if e.staff == s for k in e.keys)
        for i, b in enumerate(bars):
            df = near_key(b.fifths, plain)
            f = b.fifths + df
            text = ""
            if f0 is not None and f != f0:
                text += f"[K:{MAJORS[f]}]"
            if meter and b.meter != meter:
                text += f"[M:{b.meter[0]}/{b.meter[1]}]"
            f0, meter = f, b.meter
            layers = []
            for v in sorted({e.voice for e in b.evs if e.staff == s}):
                L = []
                for e in sorted((e for e in b.evs if e.staff == s and e.voice == v), key=lambda e: e.q):
                    ks = [k for k in e.keys if id(k) not in gone]
                    if ks:
                        L.append((e, ks))
                if L:
                    layers.append(L)
            if not layers:
                layers = [[]]
            dirs = (
                sorted((x for x in b.dirs if x[1] not in ("warning",)), key=lambda x: x[0])
                if s == staves[0]
                else []
            )
            said = []
            for n, L in enumerate(layers):
                pen, q, t = Pen(f), F(0), ""
                for e, ks in [*L, (None, [])]:
                    at = e.q if e else b.size
                    if at < q:
                        notes.append(f"piano, bar {i + 1}: a voice that overlaps itself at {at}")
                        at = q
                    stops = [q, *(x[0] for x in dirs if not n and q < x[0] < at), at]
                    for a, z in zip(stops, stops[1:]):
                        t += words(dirs, a, b, was) if not n else ""
                        if z > a:
                            t += f"{'x' if layers != [[]] else 'z'}{number((z - a) / unit)} "
                    if not e:
                        break
                    if not n:
                        t += words(dirs, at, b, was)
                    if e.grace and not any(id(k) in gone for k in e.keys):
                        t += "{" + "".join(pen(moved(g, up, df)) for g in e.grace) + "}"
                    t += "".join(m for m in e.marks if m in (".", "L", "M", "H", "R"))
                    if "tremolo" in e.marks:
                        notes.append(f"piano, bar {i + 1}: a tremolo, that has to be written out")
                    if any(m in e.marks for m in ("T", "!prall!", "!mordent!", "!turn!")):
                        notes.append(f"piano, bar {i + 1}: an ornament, that has to be written out")
                    ks = sorted((moved(k, up, df) for k in ks), key=midi)
                    size = number(e.d / unit)
                    if len(ks) == 1:
                        t += pen(ks[0]) + size + ("-" if ks[0][3] else "")
                    else:
                        every = all(k[3] for k in ks)
                        t += (
                            "["
                            + "".join(pen(k) + ("-" if k[3] and not every else "") for k in ks)
                            + "]"
                            + size
                        )
                        t += "-" if every else ""
                    t += " "
                    q = at + e.d
                if not n:
                    t += words(dirs, b.size, b, was)
                said.append(t.strip())
            lines.append(text + " & ".join(said) + " |")
        out[s] = lines
    return out, lows


def words(dirs, upto, b, was):
    """The marks of the piano that come up to here"""
    t = ""
    while dirs and dirs[0][0] <= upto:
        q, w, x = dirs.pop(0)
        if w == "loud":
            t += f"!{x}!"
        elif w == "wedge":
            if x == "stop":
                t += f"!{was.get('wedge', '<')})!"
            elif x in ("crescendo", "diminuendo"):
                was["wedge"] = "<" if x == "crescendo" else ">"
                t += f"!{was['wedge']}(!"
        elif w == "tempo":
            t += f"!t:{x:g}!"
        elif w == "pedal":
            t += {"start": "!P!", "change": "!P!", "stop": "!*!"}.get(x, "")
        elif w == "words":
            y = x.lower()
            if re.match(r"(poco |molto |un poco )?(rit|rall|allarg|slent|c[eé]dez)", y):
                t += "!to:.8!"
            elif re.search(r"a tempo|tempo i\b|tempo primo|au mouv", y):
                t += "!at!"
            elif re.match(r"(poco |molto )?cresc", y):
                t += "!cresc!"
            elif re.match(r"(poco |molto )?(dim|decresc|smorz|morendo|calando)", y):
                t += "!dim!"
    return t


# ------------------------------------------------------------------


def look(path, split, pick, floor):
    bars = load(path, split)
    print(
        f"{len(bars)} bars, {sum(len(b.evs) for b in bars)} chords and notes, staves {sorted({e.staff for b in bars for e in b.evs})}"
    )
    was = None
    for i, b in enumerate(bars, 1):
        now = (b.meter, b.fifths, b.size)
        x = []
        if was is None or now[:2] != was[:2]:
            x.append(f"{b.meter[0]}/{b.meter[1]}, {b.fifths} fifths")
        if b.size != F(4 * b.meter[0], b.meter[1]):
            x.append(f"lasts {b.size} quarters")
        x += ["|: " if b.start else "", f":| {b.end}" if b.end else "", f"[{b.ending}" if b.ending else ""]
        x += [
            f"{w} {v}" if w != "words" else f"“{v}”"
            for _, w, v in b.dirs
            if w in ("words", "warning", "tempo")
        ]
        x = [y for y in x if y.strip()]
        if x:
            print(f"  bar {i}: {'; '.join(x)}")
        was = now
    voices = defaultdict(list)
    for b in bars:
        for e in b.evs:
            voices[e.staff, e.voice] += [max(map(midi, e.keys))] if e.keys else []
    for (s, v), L in sorted(voices.items()):
        if L:
            print(
                f"  s{s}v{v}: {len(L)} notes, the highest of each chord from {say(spell(min(L), 0))} to {say(spell(max(L), 0))}"
            )
    own = tune(bars, pick, floor, not str(path).endswith(".json"))
    ms = [midi(k) for x in own for _, k in x]
    f = bars[0].fifths
    print(
        "the tune as it would be taken (also with --pick and --floor), moved: semitones, key signature, from, to, notes under C4, notes over A6"
    )
    for up in range(-12, 20):
        lo, hi = min(ms) + up, max(ms) + up
        if sum(m + up < 60 or m + up > 93 for m in ms) < len(ms) * 0.06:
            t = fifths_of(up, f)
            print(
                f"  --up {up:3}  {MAJORS[t]:2} ({t:+d})  {say(spell(lo, t)):4} {say(spell(hi, t)):4} {sum(m + up < 60 for m in ms):4} {sum(m + up > 93 for m in ms):4}"
            )


def options(a):
    out, i = {}, 0
    rest = []
    while i < len(a):
        if a[i] == "--look":
            out["look"] = True
        elif a[i][:2] == "--":
            out[a[i][2:]] = a[i + 1]
            i += 1
        else:
            rest.append(a[i])
        i += 1
    return rest, out


def main(a):
    rest, o = options(a)
    split = int(o.get("split", 60))
    if o.get("look"):
        return look(rest[0], split, ranges(o.get("pick")), int(o.get("floor", 0)))
    path, name = rest
    bars = load(path, split)
    if "bars" in o:
        x, y = map(int, o["bars"].split("-"))
        bars = bars[x - 1 : y]
    up = int(o.get("up", 0))
    f = bars[0].fifths
    df = (int(o["fifths"]) if "fifths" in o else fifths_of(up, f)) - f
    df = near_key(f, df)
    assert df * 7 % 12 == up % 12, f"{up} semitones do not lead to that key signature"
    pick, octs, double = ranges(o.get("pick")), ranges(o.get("oct")), ranges(o.get("double"))
    own = tune(bars, pick, int(o.get("floor", 0)), not str(path).endswith(".json"))
    gone = {id(k) for i, x in enumerate(own) if i not in double for _, k in x}
    notes = [f"bar {i}: {v}" for i, b in enumerate(bars, 1) for _, w, v in b.dirs if w == "warning"]
    unit = F(1, 2)
    top = flute(bars, own, unit, octs, up, df, notes)
    near = (up + 6) % 12 - 6 + 12 * int(o.get("piano", 0))
    below, lows = piano(bars, gone, unit, near, df, notes)
    head = f"M:{bars[0].meter[0]}/{bars[0].meter[1]}\nL:1/8\nK:{MAJORS[f + df]}\n"

    def rows(L):
        return "\n".join(" ".join(L[k : k + 4]) + f" % {k + 1}" for k in range(0, len(L), 4)) + "\n"

    home = Path(o.get("to", HERE))
    for x in ("abc", "band"):
        assert o.get("force") or not (home / f"{name}.{x}").exists(), (
            f"{name}.{x} is there: --force yes to write over it"
        )
    (home / f"{name}.abc").write_text(f"X:1\nT:{name}\n{head}V:1\n" + rows(top), encoding="utf-8")
    text = head
    for n, (s, L) in enumerate(below.items()):
        low = lows[s] and lows[s][len(lows[s]) // 2] + near < 58
        who = ("lh" if low else "rh") + (str(n + 1) if len(below) > 2 or n and not low else "")
        text += f"V:{who} piano{' clef=bass' if low else ''}\n" + rows(L)
    (home / f"{name}.band").write_text(text, encoding="utf-8")
    ms = [(i, midi(k) + up + 12 * int(octs.get(i, 0))) for i, x in enumerate(own) for _, k in x]
    print(
        f"{home / name}.abc and .band: {len(bars)} bars, {len(ms)} notes for the flute, from {say(spell(min(m for _, m in ms), 0))} to {say(spell(max(m for _, m in ms), 0))}"
    )
    for what, bad in (
        ("under C4", {i + 1 for i, m in ms if m < 60}),
        ("over A6", {i + 1 for i, m in ms if m > 93}),
    ):
        if bad:
            print(f"  {what}, in bars {', '.join(map(str, sorted(bad)))}")
    print(*(f"  {x}" for x in notes), sep="\n")
    from . import copied, recital

    try:
        _, v = copied.read(home / f"{name}.abc")
        _, st = recital.read(home / f"{name}.band")
        print(
            *[f"  {x}" for x in copied.faults(v) + recital.faults(v[0], st)[0]] or ["  every bar adds up"],
            sep="\n",
        )
    except AssertionError as e:
        print("  it cannot be read back:", e)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
