"""Reads the tunes of the Nottingham Music Database (ABC): melody and chords with every repeat written out."""

import re
from fractions import Fraction as F

STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
SHARPS = {
    "C": 0,
    "G": 1,
    "D": 2,
    "A": 3,
    "E": 4,
    "B": 5,
    "F#": 6,
    "F": -1,
    "Bb": -2,
    "Eb": -3,
    "Ab": -4,
    "Db": -5,
}
MODES = {
    "": 0,
    "maj": 0,
    "m": -3,
    "min": -3,
    "dor": -2,
    "mix": -1,
    "phr": -4,
    "lyd": 1,
    "loc": -5,
    "aeo": -3,
    "ion": 0,
}
TOKEN = re.compile(
    r'"([^"]*)"|\{[^}]*\}|(\[[12])|(\|:|:\||::|\|\||\|\]|\[\||\|)|(\(\d(?::\d*)*)|([\^_=]*)([A-Ga-gzx])([,\']*)(\d*(?:/+\d*)*)|(\[[^\]12][^\]]*\])(\d*(?:/+\d*)*)|([<>]+)|(-)|(.)',
    re.S,
)
CHORD = re.compile(r"^([A-G][#b]?)(.*?)(?:/([A-Ga-g][#b+]?).*)?$")


def tunes(path):
    """title -> [fields, ...] (some titles come more than once)"""
    out, raw = {}, path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:  # the old collections
        text = raw.decode("latin-1")
    for block in re.split(r"\n(?=X:)", text.replace("\r", "")):
        h, parts, part = {}, {}, ""
        for l in block.split("\n"):
            l = re.sub(r"(?<!\\)%.*", "", l).rstrip()
            m = re.match(r"^([A-Za-z]):\s*(.*)$", l)
            if m and not l.startswith(("|:",)):
                k, v = m.groups()
                if k == "P":
                    part = v.strip()
                elif "K" in h and k in "MKL":
                    parts[part] = parts.get(part, "") + f" ![{k}:{v}]! "
                else:
                    h.setdefault(k, v.strip())
            elif "K" in h and l.strip():
                parts[part] = parts.get(part, "") + l.rstrip("\\") + " "
        if "T" in h:
            out.setdefault(h["T"], []).append({**h, "parts": parts})
    return out


def length(s):
    if not s:
        return F(1)
    n, *d = s.split("/")
    x = F(int(n or 1))
    for k in d:
        x /= int(k or 2)
    return x


def qual(sym):
    m = CHORD.match(sym.strip())
    if not m:
        return None
    r, q, b = m.groups()
    q = q.strip().replace("min", "m").replace("maj", "M")
    q = {
        "d": "dim",
        "a": "aug",
        "+": "aug",
        "o": "dim",
        "M7": "maj7",
        "m6": "m6",
        "9": "7",
        "m9": "m7",
        "d7": "dim7",
        "7a": "7",
        "sus": "sus4",
    }.get(q, q)
    if q not in ("", "m", "7", "m7", "maj7", "dim", "dim7", "sus4", "6", "m6", "aug"):
        q = "m" if q.startswith("m") else "7" if "7" in q else ""
    return r + q + (f"/{b[0].upper()}{b[1:].replace('+', '#')}" if b else "")


def read(t):
    """-> notes [[q, dur, midi]], chords [[q, symbol]], quarters in total, meter, (tonic, minor?), pickup in quarters, share of bar lines in their place"""
    num, den = (4, 4) if t["M"].startswith("C") else map(int, re.match(r"(\d+)/(\d+)", t["M"]).groups())
    unit = F(*map(int, t["L"].split("/"))) * 4 if t.get("L") else (F(1, 2) if num / den >= 0.75 else F(1, 4))
    unit = F(unit)
    tonic, mode, sig = signature(t["K"])
    order = list(re.sub(r"(\w)(\d)", lambda m: m[1] * int(m[2]), t.get("Y", "")).replace(" ", "")) or list(
        t["parts"]
    )
    order = [x for x in order if x in t["parts"]] or list(t["parts"])
    scanned = {}
    for name, text in t[
        "parts"
    ].items():  # as they are written: a change of key lasts until the next one, whatever is played after
        scanned[name], sig = scan(text, unit, sig)
    items = []  # ('n', dur, midi or None), ('c', symbol), ('|',)
    for name in order:
        items += expand(scanned[name])
    notes, chords, q, tie = [], [], F(0), False
    for x in items:
        if x[0] == "n":
            if x[2] is not None:
                if tie and notes and notes[-1][2] == x[2] and notes[-1][0] + notes[-1][1] == q:
                    notes[-1][1] += x[1]
                else:
                    notes.append([q, x[1], x[2]])
            q += x[1]
            tie = False
        elif x[0] == "-":
            tie = True
        elif x[0] == "c" and x[1]:
            if chords and chords[-1][0] == q:
                chords.pop()
            chords.append([q, x[1]])
    at, marks = F(0), []
    for x in items:
        if x[0] == "|":
            marks.append(at)
        if x[0] == "n":
            at += x[1]
    first = F(0)
    for x in items:
        if x[0] == "|" and first:
            break
        if x[0] == "n":
            first += x[1]
    bar = F(num * 4, den)
    u = first % bar
    square = sum((m - u) % bar == 0 for m in marks if 0 < m < q) / max(1, sum(0 < m < q for m in marks))
    return notes, chords, q, (num, den), (tonic, MODES.get(mode, 0) in (-3, -2)), u, square


def signature(k):
    """-> tonic, mode, {step: 1 or -1}"""
    m = re.match(r"([A-G][#b]?)\s*(\w*)", k)
    mode = m[2].lower()[:3]
    mode = "m" if mode == "min" else mode
    n = SHARPS[m[1]] + MODES.get(mode, 0)
    return (
        m[1],
        mode,
        {**dict.fromkeys("FCGDAEB"[: max(0, n)], 1), **dict.fromkeys("BEADGCF"[: max(0, -n)], -1)},
    )


def scan(text, unit, sig):
    """-> what there is in it, and the key signature at the end"""
    out = []
    for i, x in enumerate(re.split(r"!\[(.*?)\]!", text)):
        if not i % 2:
            out += run(x, unit, sig)
        elif x.startswith("K:"):
            sig = signature(x[2:])[2]
        elif out:
            raise ValueError(f"a change that is not read yet: {x}")
    return out, sig


def run(text, unit, sig):
    out, acc, trip, k = [], {}, [0, F(1)], None

    def put(d, p):
        nonlocal k
        if trip[0]:
            d *= trip[1]
            trip[0] -= 1
        if k:
            d *= k
            k = None
        out.append(["n", d, p])

    def note(a, n, o):
        s = n.upper()
        m = 60 + STEP[s] + (12 if n.islower() else 0) + 12 * o.count("'") - 12 * o.count(",")
        key = (s, m)
        if a:
            acc[key] = a.count("^") - a.count("_")
        return m + acc.get(key, sig.get(s, 0))

    for m in TOKEN.finditer(text):
        ch, end, bar, tr, a, n, o, d, many, md, br, ty, _ = m.groups()
        if ch is not None:
            out.append(["c", qual(ch)])
        elif end:
            out.append([end])
        elif bar:
            acc = {}
            out.append([bar])
        elif tr:
            c = int(tr[1])
            trip = [c, F({2: 3, 3: 2, 4: 3, 6: 2}.get(c, 2), c)]
        elif n:
            put(length(d) * unit, None if n in "zx" else note(a, n, o))
        elif many:
            ns = [note(x[0], x[1], x[2]) for x in re.findall(r"([\^_=]*)([A-Ga-g])([,']*)", many)]
            put(length(md) * unit, max(ns))
        elif br:
            x = F(1, 2) ** len(br)
            last = next(z for z in reversed(out) if z[0] == "n")
            up, dn = 2 - x, x
            last[1] *= up if br[0] == ">" else dn
            k = dn if br[0] == ">" else up
        elif ty:
            out.append(["-"])
    return out


def expand(items):
    """Plays the repeats, with their first and second endings"""
    out, start, i, n, jump = [], 0, 0, 1, set()
    while i < len(items):
        k = items[i][0]
        if k == "|:":
            start, n = i + 1, 1
        elif k in (":|", "::"):
            if i not in jump and n == 1:
                jump.add(i)
                n = 2
                i = start
                continue
            start, n = i + 1, 1
        elif k == "[1" and n == 2:  # straight to the second ending
            while i < len(items) and items[i][0] not in (":|", "::"):
                i += 1
            i += 1
            start, n = i, 1
            continue
        elif k == "[2":
            n = 1
        if k in ("n", "c", "-"):
            out.append(items[i])
        elif k in ("|", "||"):
            out.append(["|"])
        i += 1
    return out
