"""python tests/notation_test.py     the reviewer sees each fault when it is put there on purpose, and the engraver leaves none"""

import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bt import check, copied, recital, score, tidy


def faults(path):
    out = []
    check.notation(path, lambda kind, rule, bar, what: kind != "REMARK" and out.append((rule, bar)))
    return out


class Rest:
    grace = whole = False
    rest = True

    def __init__(s, t, d, meter):
        s.t, s.d, s.meter, s.size = t, d, meter, F(meter[0] * 4, meter[1])


# Every silence and every note that can happen in a bar, on a grid of semiquavers
for meter in ((2, 4), (3, 4), (4, 4), (2, 2), (3, 8), (6, 8), (9, 8), (12, 8)):
    size = F(meter[0] * 4, meter[1])
    k = 0
    for i in range(int(size * 4)):
        for j in range(1, int(size * 4) - i + 1):
            t, d = F(i, 4), F(j, 4)
            for kind, f in (("rest", tidy.rests), ("note", tidy.lengths)):
                cut = f(t, d, meter)
                assert cut and sum(cut) == d and all(x in tidy.SIZES for x in cut), (kind, meter, t, d, cut)
                a = t
                for x in cut:
                    n = Rest(a, x, meter)
                    n.rest = kind == "rest"
                    if d != size:
                        assert not check.hides(n), (
                            kind,
                            meter,
                            float(t),
                            float(d),
                            [float(y) for y in cut],
                            float(a),
                        )
                    a += x
                    k += 1
    print(meter, k, "pieces, no pulse hidden")
assert (
    tidy.rests(F(0), F(5, 2), (6, 8)) == [F(3, 2), 1]
    and tidy.rests(F(1), F(1), (6, 8)) == [F(1, 2), F(1, 2)]
    and tidy.lengths(F(0), F(5, 2), (6, 8)) == [F(3, 2), 1]
    and tidy.lengths(F(1, 2), F(1), (4, 4)) == [1]
)

XML = """<?xml version="1.0"?><score-partwise version="4.0"><part-list><score-part id="P1"><part-name>F</part-name></score-part></part-list><part id="P1"><measure number="1"><attributes><divisions>12</divisions><key><fifths>1</fifths></key><time><beats>6</beats><beat-type>8</beat-type></time></attributes>%s</measure><measure number="2"><note><rest measure="yes"/><duration>36</duration></note></measure></part></score-partwise>"""


def N(step, d, type, extra="", alter=""):
    return f"<note><pitch><step>{step}</step>{alter and f'<alter>{alter}</alter>'}<octave>5</octave></pitch><duration>{d}</duration><type>{type}</type>{extra}</note>"


def R(d, type):
    return f"<note><rest/><duration>{d}</duration><type>{type}</type></note>"


def T(step, b, mark=""):
    return N(
        step,
        4,
        "eighth",
        '<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification><beam number="1">'
        + b
        + "</beam>"
        + (mark and f'<notations><tuplet type="{mark}"/></notations>'),
    )


three = [
    N("G", 6, "eighth", '<beam number="1">begin</beam>'),
    N("A", 6, "eighth", '<beam number="1">continue</beam>'),
    N("B", 6, "eighth", '<beam number="1">end</beam>'),
]
cases = {
    "nothing wrong": (three + [N("G", 18, "quarter", "<dot/>")], None),
    "rest-hides-beat": ([R(24, "half"), R(6, "eighth"), N("G", 6, "eighth")], "rest-hides-beat"),
    "note-hides-beat": ([N("G", 24, "half"), N("G", 12, "quarter")], "note-hides-beat"),
    "a sharp that is read and is not": (three + [N("F", 18, "quarter", "<dot/>")], "accidental"),
    "a bar too short": (three, None),
    "a length that lies": (three + [N("G", 18, "quarter")], "length"),
    "a beam that never ends": (three[:2] + [N("B", 6, "eighth"), N("G", 18, "quarter", "<dot/>")], "beam"),
    "a tie to another note": (
        [
            N("G", 18, "quarter", "<dot/>").replace("</duration>", '</duration><tie type="start"/>'),
            N("A", 18, "quarter", "<dot/>"),
        ],
        "tie",
    ),
    "a slur left open": (
        [
            N("G", 18, "quarter", '<dot/><notations><slur type="start" number="1"/></notations>'),
            N("A", 18, "quarter", "<dot/>"),
        ],
        "slur-open",
    ),
    "a sharp said twice": (
        [N("C", 18, "quarter", "<dot/><accidental>sharp</accidental>", 1)] * 2,
        "said-twice",
    ),
    "one bracket for two triplets": (
        [
            T("G", "begin", "start"),
            T("A", "continue"),
            T("B", "end"),
            T("G", "begin"),
            T("A", "continue"),
            T("B", "end", "stop"),
        ]
        + [N("G", 12, "quarter")],
        "tuplet-wide",
    ),
    "quavers apart": (
        [N("G", 6, "eighth"), N("A", 6, "eighth"), N("B", 6, "eighth"), N("G", 18, "quarter", "<dot/>")],
        "unbeamed",
    ),
}
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.musicxml"
    for name, (notes, want) in cases.items():
        f.write_text(
            (XML.replace(">6<", ">3<").replace(">8<", ">4<") if want == "tuplet-wide" else XML)
            % "".join(notes),
            encoding="utf-8",
        )
        got = {r for r, _ in faults(f)}
        assert (want in got) if want else not got, (name, got)
        if want in (
            "rest-hides-beat",
            "note-hides-beat",
            "accidental",
            "said-twice",
            "unbeamed",
            "tuplet-wide",
        ):
            assert tidy.tidy(f) and not faults(f), (name, faults(f))
            assert not tidy.tidy(f), f"{name}: tidying twice is not the same as once"
        print("ok  ", name)

# What is tied is played once
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.musicxml"
    half = N("G", 18, "quarter", "<dot/>")
    tied = [half.replace("</duration>", f'</duration><tie type="{k}"/>') for k in ("start", "stop")]
    f.write_text(XML % "".join(tied), encoding="utf-8")
    read = check.read(f)
    twice = [[0.0, 1.5, 79, 0.5], [1.5, 1.5, 79, 0.4]]
    assert check.struck(twice, *read) == {1: 0}
    assert check.joined(twice, *read) == [[0.0, 3.0, 79, 0.5]] and not check.struck([[0.0, 3.0, 79]], *read)
    f.write_text(XML % (half * 2), encoding="utf-8")
    assert not check.struck(twice, *check.read(f))
    print("ok   a tied note is played once, and a repeated one twice")


# The small notes at the ends of a bar: those that finish a trill belong to its last note, and those that open a bar do not move the note after them
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.abc"
    f.write_text("X:1\nM:3/4\nL:1/8\nK:G\nG2 B2 Tc2 {Bc} | {ef}d4 z2 |]\n", encoding="utf-8")
    head, voices = copied.read(f)
    one, two = voices[0]
    assert len(one.notes[-1].after) == 2 and not two.notes[0].after and len(two.notes[0].grace) == 2
    copied.musicxml(head, voices[0], f.with_suffix(".musicxml"))
    assert not faults(f.with_suffix(".musicxml"))
    seen = score.verify(f.with_suffix(".musicxml"))[0]
    want = [[float(n.q), float(n.d), n.midi] for b in voices[0] for n in b.notes if n.name]
    drawn = {(round(q, 2), p) for q, _, p in check.on_time(seen, want)}
    assert {(q, p) for q, _, p in want} <= drawn, (want, seen)
    assert {(q, p) for q, _, p in want} - {(round(q, 2), p) for q, _, p in seen}, (
        "on_time is no longer needed"
    )
    print("ok   small notes at the ends of a bar")


# A trill over tied notes with a flat of its own: the flat is drawn, the trill goes up to it, it lasts for all of them and the small notes end it
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.abc"
    f.write_text("X:1\nM:3/4\nL:1/8\nK:C\n=B2 !_tr!TA4- | A4 {^GA}f2 |]\n", encoding="utf-8")
    head, voices = copied.read(f)
    x = f.with_suffix(".musicxml")
    copied.musicxml(head, voices[0], x)
    recital.signs(x, voices[0], 0)
    assert x.read_text(encoding="utf-8").count(">flat</accidental-mark>") == 1
    solo, sung = recital.sing(voices[0], lambda q: q, 1, 0, 6.0)
    assert [n[:3] for n in solo] == [[0, 1, 71], [1, 4, 69], [5, 1, 77]], solo
    trill = [n[2] for n in sung if 1 <= n[0] < 4.7]
    assert set(trill) == {69, 70} and len(trill) > 30, trill
    assert [n[2] for n in sung][-3:] == [68, 69, 77], sung
    print("ok   a trill over tied notes")
