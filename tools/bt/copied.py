"""Scores copied by hand from old editions, in ABC notation (a file each in scores/abc), turned into MusicXML and into notes.
What is understood, which is what these editions use: X T C Q M L K V lines, notes with ^ = _ and octaves, lengths, rests z and Z, ties -, slurs ( ), triplets (3 (or (3:2:n for n unequal notes), sextuplets (6, groups of nine in the time of eight (9, grace {..} (crushed before the beat, and with a length, {f2}, leaning on it; {(fg} with a slur of their own to it, where another slur begins; {&fg} with none, where the slur that ends covers them; at the end of a bar, they finish its last note; {>ef} finishes the note before it anywhere, under a slur),
.staccato, and before a note: L accent, T trill, H fermata, M tenuto, !p! !f! !cresc! !<(! !<)! !>(! !>)! !prall! !mordent! !marcato! !wedge! (very short), !turn! (after the note), !^! !=! !_! the accidental over a trill or a prall and under a turn, "^words", and after a note !,! to breathe, bars | || |] |: :| [1 [2, and [K:..] [M:..] [L:..] in between, [M:13/8 free] for a cadenza whose metre is not printed; & where a slur ends and the next begins under the same beam, and after a rest that the beam passes over.
  python -m bt.copied FILE [OMR.mxl ...]      checks the bars and, against what a machine read in the same page, the notes"""

import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction as F
from pathlib import Path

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
    "Gb": -6,
}
MINOR = {"A": 0, "E": 1, "B": 2, "F#": 3, "C#": 4, "G#": 5, "D": -1, "G": -2, "C": -3, "F": -4, "Bb": -5}
PC = dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11)))
WORDS = {"^": 1, "^^": 2, "=": 0, "_": -1, "__": -2}
TOKEN = re.compile(
    r'(?P<deco>![^!]+!)|(?P<text>"[^"]*")|(?P<field>\[[KMLQ]:[^\]]*\])|(?P<end>\[[12])|(?P<bar>\|\]|:\|:?|\|\||\|:|\|)|(?P<tup>\((?:3(?::2:(?P<few>\d))?|6|9))|(?P<open>\()|(?P<close>\))|(?P<grace>\{[^}]*\})|(?P<mark>[.LTHM](?=[.LTHM^_=A-Ga-gz!"({]))|(?P<rest>[zZ])(?P<rl>\d*/*\d*)|(?P<acc>\^\^|\^|__|_|=)?(?P<name>[A-Ga-g])(?P<oct>[,\']*)(?P<nl>\d*/*\d*)(?P<tie>-)?|(?P<join>&)|(?P<skip>\s+|\\|`)'
)


@dataclass
class Note:
    q: F
    d: F
    name: str | None
    alter: int = 0
    octave: int = 0
    tie: bool = False
    tup: int = 0  # 3, 6 or 9: of what it is a part
    bracket: str = ""  # of a group of unequal notes: where it begins and ends
    opens: int = 0
    closes: int = 0
    marks: list = field(default_factory=list)
    words: list = field(default_factory=list)
    grace: list = field(default_factory=list)
    lean: F = F(0)  # the written length of small notes that lean on the beat; 0 if they are crushed before it
    joined: bool | None = (
        False  # whether they have a slur of their own, besides the one that begins on their note; None: not even where the slur ends
    )
    after: list = field(
        default_factory=list
    )  # the small notes that finish a trill, written before the bar line
    bound: bool = False  # and whether a slur joins them to their note
    apart: bool = True
    under: bool = False  # a rest that the beam of its neighbours passes over

    @property
    def midi(s):
        return PC[s.name] + s.alter + 12 * (s.octave + 1)


@dataclass
class Bar:
    q: F
    notes: list
    start: str = ""
    end: str = ""
    key: int | None = None
    meter: tuple | None = None
    ending: int = 0
    size: F = F(0)


def length(s):
    if not s:
        return F(1)
    if "/" not in s:
        return F(int(s))
    a, _, b = s.partition("/")
    return F(int(a or 1), int(b) if b.strip("/") else 2 ** (1 + b.count("/")))


def sharps(k):
    m = re.match(r"([A-G][#b]?)(m)?", k.strip())
    return (MINOR if m[2] else SHARPS)[m[1]]


def voice(text, meter, unit, key):
    lean, joined = F(0), False
    bars, cur, at, alters, begins, marks, words, grace, triple, start, ending = (
        [],
        [],
        F(0),
        {},
        0,
        [],
        [],
        [],
        0,
        "",
        0,
    )
    k, sig = key, meter
    newkey = newsig = None
    i = 0
    base = {}

    def fresh():
        return dict.fromkeys(("FCGDAEB" if k > 0 else "BEADGCF")[: abs(k)], 1 if k > 0 else -1)

    def pitch(acc, name, octs):
        o = (5 if name.islower() else 4) + octs.count("'") - octs.count(",")
        n = name.upper()
        if acc:
            alters[(n, o)] = WORDS[acc]
        return n, alters.get((n, o), base.get(n, 0)), o

    base = fresh()
    q = F(0)
    few = 3
    gap = True
    while i < len(text):
        m = TOKEN.match(text, i)
        assert m, f"what is this? ...{text[max(0, i - 30) : i]} >>> {text[i : i + 20]}"
        i = m.end()
        v = m.group
        if v("skip") or v("open") and text[m.start() - 1] == ")":
            gap = True
        if v("join") and cur and not cur[-1].name:
            cur[-1].under = True
        if v("skip") or v("join"):
            continue
        if v("deco") == "!,!":  # the comma of the print, after the note where the air is taken
            (cur or bars[-1].notes)[-1].marks.append("breath")
        elif v("deco"):
            (words if re.match(r"!([mpfsrz]+|cresc|dim|[<>][()])!", v("deco")) else marks).append(
                v("deco")[1:-1]
            )
        elif v("text"):
            words.append(v("text")[1:-1])
        elif v("field"):
            f, x = v("field")[1], v("field")[3:-1]
            if f == "K":
                k = newkey = sharps(x)
                base = fresh()
            elif f == "M":
                x, *free = x.split()  # [M:13/8 free]: a bar of cadenza; what it lasts is not printed
                sig = newsig = (*map(int, x.split("/")), *map(bool, free))
            elif f == "L":
                unit = F(x) * 4
        elif v("end"):
            ending = int(v("end")[1])
        elif v("tup"):
            six = v("tup")[1:] in ("6", "9")
            triple = few = int(v("tup")[1:]) if six else int(v("few") or 3)
        elif v("open"):
            begins += 1
        elif v("close"):
            if cur:
                cur[-1].closes += 1
            else:
                bars[-1].notes[-1].closes += 1
        elif v("grace") and v("grace")[1] == ">":
            last = cur[-1] if cur else bars[-1].notes[-1]
            last.bound = True
            last.after = [
                pitch(a, n, o) for a, n, o in re.findall(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)", v("grace"))
            ]
        elif v("grace"):
            long = re.search(r"\d", v("grace"))
            joined = {"(": True, "&": None}.get(v("grace")[1], False)
            lean = length(re.search(r"[\d/]+", v("grace"))[0]) * unit if long else F(0)
            grace = [
                pitch(a, n, o)
                for a, n, o, _ in re.findall(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)([\d/]*)", v("grace"))
            ]
        elif v("mark"):
            marks.append(
                {".": "staccato", "L": "accent", "T": "trill", "H": "fermata", "M": "tenuto"}[v("mark")]
            )
        elif v("rest") or v("name"):
            d = (
                F(sig[0] * 4, sig[1])
                if v("rest") == "Z"
                else length(v("rl") if v("rest") else v("nl"))
                * unit
                * (F(8, 9) if triple and few == 9 else F(2, 3) if triple else 1)
            )
            n = Note(
                q,
                d,
                None,
                tup=triple and (few if few in (6, 9) else 3),
                bracket=""
                if few == 3 or not triple
                else "start"
                if triple == few
                else "stop"
                if triple == 1
                else "in",
                apart=gap,
                opens=begins,
                marks=marks,
                words=words,
                grace=grace,
                lean=lean,
                joined=joined,
            )
            if v("name"):
                n.name, n.alter, n.octave = pitch(v("acc"), v("name"), v("oct"))
                n.tie = bool(v("tie"))
            cur.append(n)
            gap = False
            q += d
            triple = max(0, triple - 1)
            begins, marks, words, grace, lean, joined = 0, [], [], [], F(0), False
        elif v("bar"):
            b = v("bar")
            if cur and grace:
                cur[-1].after, grace = grace, []
            if cur:
                bars.append(
                    Bar(
                        at,
                        cur,
                        start,
                        "repeat"
                        if b.startswith(":|")
                        else "double"
                        if b == "||"
                        else "end"
                        if b == "|]"
                        else "",
                        newkey,
                        newsig,
                        ending,
                        F(sig[0] * 4, sig[1]),
                    )
                )
                newkey = newsig = None
                at = q
                cur = []
                ending = 0
                start = ""
            elif bars and b.startswith(":|"):
                bars[-1].end = "repeat"
            if b in ("|:", ":|:"):
                start = "repeat"
            alters.clear()
    if cur:
        bars.append(Bar(at, cur, start, "end", newkey, newsig, ending, F(sig[0] * 4, sig[1])))
    return bars


def read(path):
    """-> header, [bars of each voice]"""
    head, text = {}, {}
    now = 1
    for l in Path(path).read_text(encoding="utf-8").splitlines():
        l = l.split("%")[0].rstrip()
        if m := re.match(r"([A-Z]):\s*(.*)", l):
            if m[1] == "V":
                now = int(m[2])
            else:
                head[m[1]] = m[2]
        elif l.strip():
            text[now] = text.get(now, "") + " " + l
    sig = tuple(map(int, head["M"].split("/")))
    return head, [voice(t, sig, F(head["L"]) * 4, sharps(head["K"])) for _, t in sorted(text.items())]


def faults(voices):
    """Bars that do not add up: the first and the last may be short, if together they make one"""
    out = []
    for v, bars in enumerate(voices, 1):
        for i, b in enumerate(bars):
            have = sum(n.d for n in b.notes)
            if (
                have != b.size
                and not (i == 0 and have < b.size)
                and not (b.end and have < b.size)
                and not (i and (bars[i - 1].end or b.start) and have < b.size)
            ):
                out.append(f"voice {v} bar {i}: {have} quarters instead of {b.size}")
    if len({tuple(b.q for b in v) for v in voices}) > 1:
        out.append(f"the voices do not have the same bars: {[len(v) for v in voices]}")
    return out


def unfold(bars):
    """The bars in the order in which they are played"""
    out, back, i, again = [], 0, 0, False
    while i < len(bars):
        b = bars[i]
        if b.start == "repeat" and not again:
            back = i
        if b.ending == 1 and again:
            while bars[i].ending != 2:
                i += 1
            again = False
            back = i
            continue
        out.append(i)
        if b.end == "repeat" and not again:
            again = True
            i = back
            continue
        if b.end == "repeat":
            again = False
            back = i + 1
        i += 1
    return out


def trills(bars, k):
    """For each trill or prall, by id of its note: how many semitones above is the other note (for a mordent, below), and its alteration if the bar has changed it. `k`: sharps in the key. Where the music has gone to another key and the bar does not say it, !_tr! !=tr! or !^tr! before the T (or the !prall!) says which note is above"""
    out = {}
    for b in bars:
        k = k if b.key is None else b.key
        base = dict.fromkeys(("FCGDAEB" if k > 0 else "BEADGCF")[: abs(k)], 1 if k > 0 else -1)
        for i, n in enumerate(b.notes):
            if low := "mordent" in n.marks or {"trill", "prall"} & set(n.marks):
                name = ("BCDEFGA" if low is True else "DEFGABC")["CDEFGAB".index(n.name)]
                own = base.get(name, 0)
                said = next((WORDS[m] for m in n.marks if m in WORDS), None)
                a = next((x.alter for x in reversed(b.notes[:i]) if x.name == name), own)
                a = a if said is None else said
                up = (PC[name] + a - PC[n.name] - n.alter) * (-1 if low is True else 1) % 12
                out[id(n)] = (
                    min(2, max(1, up)),
                    a if (a != own or said is not None) and up in (1, 2) else None,
                )
    return out


def turns(bars, k):
    """For each turn, by id of its note: how many semitones above and below are its other two notes. A sign written before it is that of the note below, as it is printed under it"""
    out = {}
    for b in bars:
        k = k if b.key is None else b.key
        base = dict.fromkeys(("FCGDAEB" if k > 0 else "BEADGCF")[: abs(k)], 1 if k > 0 else -1)
        for i, n in enumerate(b.notes):
            if "turn" not in n.marks:
                continue
            said = next((WORDS[m] for m in n.marks if m in WORDS), None)
            gap = []
            for names, way in ("DEFGABC", 1), ("BCDEFGA", -1):
                name = names["CDEFGAB".index(n.name)]
                a = next((x.alter for x in reversed(b.notes[:i]) if x.name == name), base.get(name, 0))
                a = said if way < 0 and said is not None else a
                gap.append(min(2, max(1, (PC[name] + a - PC[n.name] - n.alter) * way % 12)))
            out[id(n)] = tuple(gap)
    return out


def signs(path, bars, over):
    """The alterations of the ornaments, instead of those of music21, which leaves some out and makes some up. `over`: what `trills` gives"""
    marks = ("trill", "prall", "mordent")
    todo = iter([over[id(n)][1] for b in bars for n in b.notes for w in n.marks if w in marks])

    def one(m):
        name = {-1: "flat", 0: "natural", 1: "sharp"}.get(next(todo))
        return m[1] + (f'<accidental-mark placement="above">{name}</accidental-mark>' if name else "")

    text = re.sub(
        r"(<(?:trill-mark|inverted-mordent|mordent)\b[^>]*/>)(?:\s*<accidental-mark[^>]*>[\w-]+</accidental-mark>)*",
        one,
        path.read_text(encoding="utf-8"),
    )
    assert next(todo, "none") == "none", "ornaments that are not in the score"
    path.write_text(text, encoding="utf-8", newline="\n")


def beams(row):
    """Joins short notes as they are joined in the text: a space, or a new slur right after another, parts them. `row`: note, how many beams, whether it is apart from the one before"""
    from music21 import beam

    for i, (y, n, apart) in enumerate(row):
        l = row[i - 1][1] if i and not apart else 0
        r = row[i + 1][1] if i + 1 < len(row) and not row[i + 1][2] else 0
        B = beam.Beams()
        if n and (l or r):
            for k in range(1, n + 1):
                a, z = l >= k, r >= k
                B.append(
                    "continue" if a and z else "stop" if a else "start" if z else "partial",
                    None if a or z else "left" if l else "right",
                )
        y.beams = B


def plain(m):
    """A triplet, or a sextuplet, with a beam of its own needs only its number: the beam already says which notes they are"""
    group = []
    for y in m.notesAndRests:
        if y.duration.isGrace or not y.duration.tuplets:
            continue
        group = [y] if y.duration.tuplets[0].type == "start" else [*group, y]
        if y.duration.tuplets[0].type == "stop":
            ways = [x.beams.beamsList[0].type if x.isNote and x.beams.beamsList else "" for x in group]
            if ways[0] == "start" and ways[-1] == "stop" and set(ways[1:-1]) <= {"continue"}:
                group[0].duration.tuplets[0].bracket = False


def small(names, lean=0):
    """The small notes of an ornament: crushed before the beat (with a slash) or leaning on it, with the length `lean`"""
    from music21 import duration, note

    out = [
        note.Note(
            f"{g[0]}{'#' * g[1] if g[1] > 0 else '-' * -g[1]}{g[2]}",
            type=duration.quarterLengthToClosestType(lean)[0]
            if lean
            else "16th"
            if len(names) > 1
            else "eighth",
        ).getGrace()
        for g in names
    ]
    for z in out:
        z.duration.slash = not lean
    if len(out) > 1:
        beams([(z, 2, False) for z in out])  # slashed even so: the others Verovio puts on the beat
    return out


def musicxml(head, bars, path, name="Flute", times=None):
    from music21 import articulations as A
    from music21 import (
        bar,
        clef,
        duration,
        dynamics,
        key,
        metadata,
        meter,
        note,
        pitch,
        spanner,
        stream,
        tie,
    )
    from music21 import expressions as E
    from music21.stream import makeNotation

    from . import tidy

    order = times or range(len(bars))
    over = trills(bars, sharps(head["K"]))
    part = stream.Part(id=name)
    part.partName = name
    slur, hair, odd = [], None, []
    left, now, time = 0, sharps(head["K"]), tuple(map(int, head["M"].split("/")))
    for n_, i in enumerate(order):
        b = bars[i]
        m = stream.Measure(number=n_ + (0 if sum(x.d for x in bars[0].notes) < bars[0].size else 1))
        seam = n_ > 0 and i != order[n_ - 1] + 1
        k = b.key if not seam else next((x.key for x in reversed(bars[: i + 1]) if x.key is not None), None)
        s = b.meter if not seam else next((x.meter for x in reversed(bars[: i + 1]) if x.meter), None)
        if n_ == 0:
            m.insert(0, clef.TrebleClef())
            m.insert(0, key.KeySignature(sharps(head["K"])))
            m.insert(0, meter.TimeSignature(head["M"]))
        elif k is not None and k != now:
            m.insert(0, key.KeySignature(k))
        now = now if k is None else k
        if s and n_ and tuple(s) != time:  # going back to a repeat says nothing that is not new
            z = meter.TimeSignature(f"{s[0]}/{s[1]}")
            z.style.hideObjectOnPrint = len(s) > 2
            m.insert(0, z)
        time = tuple(s or time)
        six = time[:2] in ((6, 8), (9, 8), (12, 8))
        t = F(0)
        row = []
        for x in b.notes:
            y = (
                note.Note(f"{x.name}{'#' * x.alter if x.alter > 0 else '-' * -x.alter}{x.octave}")
                if x.name
                else note.Rest()
            )
            y.duration = duration.Duration(x.d)
            if x.tup == 6:
                y.duration = duration.Duration(x.d * F(3, 2))
                y.duration.appendTuplet(duration.Tuplet(6, 4))
            elif x.tup == 9:
                y.duration = duration.Duration(x.d * F(9, 8))
                y.duration.appendTuplet(duration.Tuplet(9, 8, y.duration.type))
            elif x.tup and x.d * 3 in (F(3, 2), F(3, 4), F(3, 8)):  # dotted inside a triplet
                y.duration = duration.Duration(x.d * F(3, 2))
                y.duration.appendTuplet(duration.Tuplet(3, 2))
            if x.bracket:
                odd.append((y, x.bracket))
            tiny, last = small(x.grace, x.lean), small(x.after)
            for z in tiny:
                m.insert(t, z)
            for w in x.words:
                if re.fullmatch(r"[mpfszr]+", w):
                    m.insert(t, dynamics.Dynamic(w))
                elif w in ("cresc", "dim"):
                    z = E.TextExpression(w + ".")
                    z.style.fontStyle = "italic"
                    z.placement = "below"
                    m.insert(t, z)
                elif w in ("<(", ">("):
                    if hair is not None:  # it ends where the next one begins
                        hair.addSpannedElements(y)
                        part.insert(0, hair)
                    hair = (dynamics.Crescendo if w[0] == "<" else dynamics.Diminuendo)()
                    opened = x
                elif w[0] in "<>":
                    pass
                else:
                    z = E.TextExpression(w.lstrip("^_"))
                    z.style.fontStyle = "italic"
                    z.placement = "above" if w[0] == "^" else "below"
                    m.insert(t, z)
            for w in x.marks:
                if w == "fermata":
                    z = E.Fermata()
                    z.type = "upright"  # over the stave, as it is printed, also over a rest
                    y.expressions.append(z)
                elif w == "turn":  # after the note, on the way to the next
                    said = next((m for m in x.marks if m in WORDS), None)
                    y.expressions.append(
                        E.Turn(
                            delay=E.OrnamentDelay.DEFAULT_DELAY,
                            lowerAccidental=None if said is None else pitch.Accidental(WORDS[said]),
                        )
                    )
                elif w in ("trill", "prall", "mordent"):
                    z = {"trill": E.Trill, "prall": E.InvertedMordent, "mordent": E.Mordent}[w]()
                    if over[id(x)][1] is not None:
                        z.accidental = pitch.Accidental(over[id(x)][1])
                    y.expressions.append(z)
                    if w != "trill" and (said := {"^": "♯", "=": "♮", "_": "♭"}.keys() & set(x.marks)):
                        sign = E.TextExpression(
                            {"^": "♯", "=": "♮", "_": "♭"}[said.pop()]
                        )  # Verovio leaves out the accidental of a prall
                        sign.placement = "above"
                        m.insert(t, sign)
                elif w in ("staccato", "wedge", "accent", "marcato", "tenuto", "breath"):
                    y.articulations.append(
                        {
                            "staccato": A.Staccato,
                            "wedge": A.Staccatissimo,
                            "accent": A.Accent,
                            "marcato": A.StrongAccent,
                            "tenuto": A.Tenuto,
                            "breath": A.BreathMark,
                        }[w]()
                    )
            if x.name:
                y.tie = (
                    tie.Tie("continue" if left and x.tie else "start" if x.tie else "stop")
                    if left or x.tie
                    else None
                )
                left = x.tie
                old = len(slur)  # a slur may end where the next one begins
                for _ in range(x.opens):
                    z = spanner.Slur()
                    slur.append(z)
                    part.insert(0, z)
                for z in slur:
                    z.addSpannedElements(y)
                for _ in range(x.closes):
                    slur.pop(old - 1 if old else -1)
                    old = max(0, old - 1)
                if x.bound and not slur:
                    part.insert(0, spanner.Slur([y, *last]))
                if tiny and x.joined is not None and (x.joined or not slur):
                    z = spanner.Slur(tiny + [y])
                    part.insert(0, z)
                if hair is not None:
                    hair.addSpannedElements(y)
            ends = [w for w in x.words if w in ("<)", ">)")]
            if hair is not None and (len(ends) > 1 or ends and (opened is not x or x.words[-1] in ends)):
                part.insert(0, hair)
                hair = None
            m.insert(t, y)
            if not x.under:
                row.append(
                    (
                        y,
                        {"eighth": 1, "16th": 2, "32nd": 3, "64th": 4}.get(y.duration.type, 0)
                        if x.name
                        else 0,
                        x.apart or six and t % F(3, 2) == 0,
                    )
                )
            t += x.d
            for z in last:
                m.insert(t, z)
        beams(row)
        if t < b.size:
            m.paddingLeft = float(b.size - t) if n_ == 0 else 0
        if b.end == "double":
            m.rightBarline = bar.Barline("double")
        if n_ == len(order) - 1:
            m.rightBarline = bar.Barline("final")
        part.append(m)
    for m in part.getElementsByClass("Measure"):
        makeNotation.makeTupletBrackets(m, inPlace=True)
    for y, mark in odd:  # music21 would join a crotchet and a quaver with the next two
        y.duration.tuplets[0].type = None if mark == "in" else mark
    for m in part.getElementsByClass("Measure"):
        plain(m)
    part.makeAccidentals(inPlace=True, cautionaryNotImmediateRepeat=False)
    s = stream.Score()
    s.metadata = metadata.Metadata(title=head.get("T", ""), composer=head.get("C", ""))
    s.insert(0, part)
    s.write("musicxml", str(path), makeNotation=False)
    tidy.tidy(path, False)
    signs(Path(path), bars, over)


def omr(paths):
    """What a machine read: for each stave, bar after bar, its pitches"""
    import xml.etree.ElementTree as ET
    import zipfile

    out = {1: [], 2: []}
    for p in paths:
        z = zipfile.ZipFile(p)
        r = ET.fromstring(z.read(next(n for n in z.namelist() if n.endswith(".xml") and "META" not in n)))
        for part in r.findall("part")[:1]:
            for m in part.findall("measure"):
                got = {1: [], 2: []}
                pos = 0
                for e in m:
                    d = int(e.findtext("duration") or 0)
                    if e.tag == "backup":
                        pos -= d
                    elif e.tag == "forward":
                        pos += d
                    elif e.tag == "note":
                        x = e.find("pitch")
                        if x is not None and e.find("grace") is None:
                            got[int(e.findtext("staff") or 1)].append(
                                (
                                    pos if e.find("chord") is None else pos - 1,
                                    PC[x.findtext("step")]
                                    + int(x.findtext("alter") or 0)
                                    + 12 * (int(x.findtext("octave")) + 1),
                                )
                            )
                        if e.find("chord") is None:
                            pos += d
                for s in out:
                    out[s].append([n for _, n in sorted(got[s])])
    return out


def compare(voices, seen):
    """The bars that the machine has not read the same anywhere (most bars come back in the piece): those are to be looked at again"""
    for v, bars in enumerate(voices, 1):
        its = [b for b in seen[v] if b]
        left = {}
        for i, b in enumerate(bars):
            mine = [n.midi for n in b.notes if n.name]
            if mine and mine not in its:
                left.setdefault(tuple(mine), []).append(i)
        print(
            f"voice {v}: {len({tuple(n.midi for n in b.notes if n.name) for b in bars}) - len(left)} different bars read alike, {len(left)} not"
        )
        for m, where in left.items():
            near = min(
                its, key=lambda b: sum(x != y for x, y in zip(b, m)) + abs(len(b) - len(m)), default=[]
            )
            print(
                f"   bar {', '.join(map(str, where))}: {' '.join(map(names, m))}   closest: {' '.join(map(names, near))}"
            )


def names(m):
    return "C C# D Eb E F F# G G# A Bb B".split()[m % 12] + str(m // 12 - 1)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    h, vs = read(sys.argv[1])
    print(h.get("T"), [len(v) for v in vs], "bars", *faults(vs), sep="\n  ")
    if (
        len(vs) == 2
    ):  # how the two sound together on the beats: seconds and sevenths are where a slip would show
        for b, c in zip(*vs):
            for n in b.notes:
                o = next((x for x in c.notes if n.name and x.name and x.q == n.q), None)
                if o and (n.midi - o.midi) % 12 in (1, 11) and n.q.denominator == 1:
                    print(
                        f"   sharp clash in bar {vs[0].index(b)}, quarter {float(n.q - b.q)}: {names(n.midi)} against {names(o.midi)}"
                    )
    if sys.argv[2:]:
        compare(vs, omr(sys.argv[2:]))
