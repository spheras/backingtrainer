"""python tests/notation_test.py     the reviewer sees each fault when it is put there on purpose, and the engraver leaves none"""

import re
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np

from bt import (
    abc,
    band,
    check,
    continuo,
    copied,
    duos,
    ly,
    orchestra,
    patterns,
    players,
    recital,
    score,
    tidy,
)
from bt import small as nursery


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
    f.write_text("X:1\nM:3/4\nL:1/8\nK:C\n=B2 !_!TA4- | A4 {^GA}f2 |]\n", encoding="utf-8")
    head, voices = copied.read(f)
    x = f.with_suffix(".musicxml")
    copied.musicxml(head, voices[0], x)
    assert x.read_text(encoding="utf-8").count(">flat</accidental-mark>") == 1
    solo, sung = recital.sing(voices[0], lambda q: q, 1, 0, 6.0)
    assert [n[:3] for n in solo] == [[0, 1, 71], [1, 4, 69], [5, 1, 77]], solo
    trill = [n[2] for n in sung if 1 <= n[0] < 4.7]
    assert set(trill) == {69, 70} and len(trill) > 30, trill
    assert [n[2] for n in sung][-3:] == [68, 69, 77], sung
    print("ok   a trill over tied notes")


# The keyboard of a sonata is silent where its bass rests, and on every strong beat elsewhere
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x"
    f.with_suffix(".abc").write_text(
        "X:1\nM:2/2\nL:1/4\nK:F\nV:1\nz A d2 | d4 |]\nV:2\nz2 z D | A,2 z2 |]\n", encoding="utf-8"
    )
    f.with_suffix(".chords").write_text("1\n- . . Dm | A . - .\n", encoding="utf-8")
    rows, step = continuo.read(f.with_suffix(".chords"))
    hand = continuo.realize(rows, step, *copied.read(f.with_suffix(".abc"))[1], F(2))["piano"]
    assert sorted({q for q, _, _ in hand}) == [3, 4], hand
    assert {m % 12 for q, _, m in hand if q == 3} == {2, 5, 9}, hand
    assert {m % 12 for q, _, m in hand if q == 4} == {9, 1, 4}, hand
    print("ok   a keyboard that rests with its bass")


# The hand of a sonata never leaves its chord, and it moves as it should
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.abc"

    def hand(tune, bass, key="C"):
        """The two voices, bar by bar, and what the hand has to play"""
        f.write_text(f"X:1\nM:4/4\nL:1/4\nK:{key}\nV:1\n{tune} |]\nV:2\n{bass} |]\n", encoding="utf-8")
        return copied.read(f)[1]

    def played(rows, two, light=False):
        """The right hand alone: {quarter: [midi]}"""
        parts = continuo.realize(rows, F(1), *two, F(1), light)
        assert not continuo.astray(parts["piano"], rows, F(1), *two, F(1)), parts
        out, left = {}, [(q, m) for q, _, m in parts["vc"]]
        for q, _, m in parts["piano"]:
            if (q, m) in left:
                left.remove((q, m))
            else:
                out.setdefault(q, []).append(m)
        return parts, out

    # Under a low flute, and over a high bass, there is little room: two notes, or notes over the flute, but of its chord
    two = hand("D C B, C | D E D C", "G, A, G, F, | B, C B, C")
    rows = [["G", "Am", "G", "F"], ["G7", "Am", "G", "C"]]
    parts, _ = played(rows, two)
    # The hand on the chord before, with a note too many, or silent; and one that sounds in a silence
    for c in ("F", "Dm", "D7"):
        lost = continuo.astray(parts["piano"], [["G", c, "G", "F"], rows[1]], F(1), *two, F(1))
        assert [(q, x) for q, x, _ in lost] == [(1, c)], lost
    assert continuo.astray([n for n in parts["piano"] if n[0] != 2], rows, F(1), *two, F(1)) == [(2, "G", [])]
    rest = [["G", "Am", "-", "F"], rows[1]]
    assert [x[:2] for x in continuo.astray(parts["piano"], rest, F(1), *two, F(1))] == [(2, "-")]

    # A bass that climbs by step invites fifths and octaves in a row; and a third in the bass is not doubled if it leads
    for tune, bass, rows, leads in (
        ("g a b c' | b a g g", "C D E F | G F E C", [["C", "Dm", "Em", "F"], ["G", "F", "C", "C"]], {}),
        ("g a g a | g f e2", "G, F, G, F, | B, B, C2", [["G", "D7", "G", "D7"], ["G7", "G7", "C", "C"]], {}),
        (
            "d d d d | d d d2",
            "F, G, F, G, | F, F, G,2",
            [["D7", "G", "D7", "G"], ["D7", "D7", "G", "G"]],
            {0: 6, 2: 6},
        ),
    ):
        two = hand(tune, bass, "G" if leads else "C")
        _, v = played(rows, two)
        low = {float(n.q): n.midi for b in two[1] for n in b.notes}
        for a, b in zip(sorted(v), sorted(v)[1:]):
            if low.get(a) and low.get(b):
                for y, x in continuo.pairs(v[a], v[b]):
                    assert continuo.parallel(low[a], low[b], y, x) != 2, (a, low[a], v[a], low[b], v[b])
        for q, m in leads.items():
            assert low[q] % 12 == m and m not in {x % 12 for x in v[q]}, (q, low[q], v[q])
    print("ok   a hand that keeps to its chords, without fifths in a row or a leading note twice")


# LilyPond as the engravers of French baroque music write it
with tempfile.TemporaryDirectory() as tmp:
    f, plan, voice = (Path(tmp) / x for x in ("x.abc", "global.ily", "voix1.ily"))

    def french(p, *voices):
        """The events of each voice, with the bars, keys and repeats that the plan keeps apart"""
        plan.write_text(p, encoding="utf-8")
        out = []
        for v in voices:
            voice.write_text(v, encoding="utf-8")
            out.append(ly.planned(ly.events(plan, None), ly.events(voice, None)))
        return out

    def written(voices, **more):
        ly.write(f, "x", voices, **more)
        t = f.read_text(encoding="utf-8")
        return [" ".join(v.split()) for v in t.split("V:")[1:]], t

    def heard(line, above=True, quarter=1.0):
        """What sounds in a voice, with nothing written about the length of each quarter but its seconds"""
        f.write_text(line, encoding="utf-8")
        head, voices = copied.read(f)
        assert not copied.faults(voices), copied.faults(voices)
        copied.musicxml(head, voices[0], f.with_suffix(".musicxml"))
        assert not faults(f.with_suffix(".musicxml")), faults(f.with_suffix(".musicxml"))
        return duos.performed(voices[0], lambda q: q * quarter, 1, copied.sharps(head["K"]), above)[1]

    # do re mi, a cross and a wave, a small note that leans, and the bars in another file
    one = french(
        r'\key sol \major \time 3/4 \tempo "Gravement" \midiTempo #60 \partial 4 s4 s2.*2 \bar ":..:" s2. \bar "|."',
        r"re''4 | si'2\trill \appoggiatura la'8 sol'4 | fad'4\prall mib''4. re''8 | sol'2. |",
    )
    lines, _ = written(one)
    assert lines == ['1 "^Gravement"d4 |: TB8 {A2}G4 | !prall!F4 _e6d2 :|: G12 |]'], lines
    head, voices = copied.read(f)
    small = next(n for b in voices[0] for n in b.notes if n.grace)
    assert small.lean and "prall" in voices[0][2].notes[0].marks
    print("ok   do re mi, the French marks and a plan apart")

    # German names and no signature, as in the print: the key is given by hand. A small note after another, and a 4/8 joined by crotchets
    voice.write_text(
        r"\relative c'' { \time 4/8 \afterGrace d4( { \skau a8)} b8 r | \grace{ \skad e8^\( ^(} \sn d16) cis h c d c b8\) | fis8.\tr e16 d4 \bar "
        '"|." }',
        encoding="utf-8",
    )
    lines, _ = written([ly.events(voice, True, True)], key=-1)
    assert lines == ["1 d4{>A} B2z2 | ({e2}d^c=B=c dc_B2) | T^F3E D4 |]"], lines
    print("ok   German names, no signature and a small note after another")

    # a score with its staves in one \\relative, each counted from the end of the one before; a note over the bar line; a small note that belongs to the next; and D.C. al Fine
    voice.write_text(
        r"""\score { \relative c'' {} \layout {} }
        \score { \new ChoirStaff \relative c'' <<
          \override Score.BarNumber #'padding = #2.3
          \new Staff { \time 2/2 \key a \minor \partial 4*2 a4 h | c g 4 e'4. a,8 |
            a2 \once \override Score.RehearsalMark #'padding = #1.5
            \mark \markup {\small \italic \vcenter "Fine." } \bar "||" \afterGrace c4\tr {d8(} | e4) | g2 g4. a4. h4
            \mark \markup {\small "D.C. al Fine"} \bar "|." }
          \new Staff { \time 2/2 \key a \minor \partial 4*2 r2 | c,1 | a2 c | h1 | r2 }
        >> \layout { } }""",
        encoding="utf-8",
    )
    voices = []
    for x in ly.events(voice, True, True, 2):
        voices.append([]) if x[0] == "staff" else voices[-1].append(x)
    lines, _ = written([ly.again(v, F(8)) for v in voices])
    assert lines == [
        "1 A4 B4 | c4 G4 e6A2 | A8 || Tc4{>d} e4 | g8 g6a2- | a4 b4 || A4 B4 | c4 G4 e6A2 | A8 |]",
        "2 z8 | c16 | A8 c8 | B16 | z8 || z8 | c16 | A8 |]",
    ], lines
    print("ok   several staves in one relative, a note over the bar line and D.C. al Fine")

    # two endings of different length, and a short bar after the second
    one = french(
        r'\key do \major \time 2/2 \partial 8 s8 s1 \alternatives s1 { \time 3/8 s4. } \bar ".|:" s4.*2 \bar ":|."',
        r"sol''8 | do''1 | re''2.. sol''8 | re''4 sol''8 | mi'' fa'' sol'' | do''4. |",
    )
    lines, t = written(one)
    assert "[1" in t and "[2" in t and "[M:3/8]" in t and not copied.faults(copied.read(f)[1]), t
    up = r"\key do \major \time 2/4 \partial 8 s8 s2 \alternatives s2 { s4. } \bar "
    lines, t = written(
        french(up + '".|:" s8 s4. \\bar ":|."', "sol'8 | do''2 | mi''4. sol'8 | mi''4. re''8 | do''4.")
    )
    played = [n.midi for b in continuo.laid(copied.read(f)[1][0]) for n in b.notes if n.name]
    assert played == [67, 72, 76, 67, 72, 76, 74, 72, 74, 72], (lines, played)
    print("ok   two endings with a change of time in the second, or with the upbeat in the first")

    # the dashed bar where an editor proposes to repeat from is not a repeat of the print
    one = french(r'\key do \major \time 2/4 s2*2 \bar ";:" s2 \bar ":|."', "do''4 re'' mi'' fa'' sol''2")
    assert written(one)[0] == ["1 c4 d4 | e4 f4 | g8 :|"], written(one)[0]
    print("ok   what only the editor repeats is left out")

    # a dance, its double and the dance again: repeats once, keys back, and room for an upbeat after a whole bar
    major, minor = (
        r'\key do \major \time 3/8 \partial 8 s8 s4.*2 \bar "|."',
        r'\key do \minor \time 3/8 \partial 8 s8 s4. s4 \bar ":|."',
    )
    A, B = french(major, "sol''8 | do''4 re''8 | do''4."), french(minor, "sol''8 | mib''4 re''8 | do''4")
    lines, t = written([ly.dacapo(A[0], B[0], ("Rondeau I", "Rondeau II"))])
    want = '1 "^Rondeau I"g2 | c4d2 | c4 |] [K:Eb][M:3/8] |: "^Rondeau II"g2 | e4d2 | c4 :| [M:3/8][K:C]"^Rondeau I"g2 | c4d2 | c6 |]'
    assert lines == [want], lines
    assert not copied.faults(copied.read(f)[1])
    played = [n.midi for b in continuo.laid(copied.read(f)[1][0]) for n in b.notes if n.name]
    assert played == [79, 72, 74, 72] + [79, 75, 74, 72] * 2 + [79, 72, 74, 72], played
    print("ok   a dance, its double and the dance again")

    # a refrain is known when it comes back, also a little changed, and a Da Capo writes it out
    tune = "do''4 re'' mi'' fa'' sol'' fa'' mi'' re''"
    voices = french(
        r'\key do \major \time 2/4 s2*4 \bar ":|." s2*2 s2*4 \bar "|."',
        f"{tune} si'4 si' si' si' do''4 re''8 do'' mi''4 fa'' sol'' fa'' mi''8 fa'' re''4",
    )
    assert list(ly.rondeau(voices, F(8))[1].values()) == ["Refrain", "Couplet 1", "Refrain"]
    voices = french(
        r'\key do \major \time 2/4 s2*4 \bar ":|." s2*2 \bar "|."', f"{tune}\\fermata si'4 si' si' si'"
    )
    marks = ly.rondeau([ly.again(voices[0])], F(8))
    assert marks[1] == {F(0): "Refrain", F(8): "Couplet 1", F(12): "Refrain"}, marks[1]
    lines, t = written(marks[0])
    assert t.count("c4 d4") == 2 and t.count("H") == 1 and "Hd4 |]" in t, t
    print("ok   the refrain of a rondeau, varied or Da Capo")

    # how they sound: a trill from the note above, a bite of one, a mordent down, and a small note that takes half
    H = "X:1\nM:3/4\nL:1/8\nK:G\n"
    trill = heard(H + "TB4 A2 |]\n")
    assert [m for *_, m, _ in trill[:4]] == [72, 71, 72, 71] and trill[-2][2] == 71
    assert [m for *_, m, _ in heard(H + "TB4 A2 |]\n", above=False)[:3]] == [71, 72, 71]
    assert [m for *_, m, _ in heard(H + "!prall!B2 A4 |]\n")] == [72, 71, 72, 71, 69]
    assert [m for *_, m, _ in heard(H + "!^!!prall!B2 A4 |]\n")] == [73, 71, 73, 71, 69]
    assert [m for *_, m, _ in heard(H + "!^!!turn!d2 A4 |]\n")] == [74, 76, 74, 73, 74, 69]
    assert [m for *_, m, _ in heard(H + "!^!!turn!d2 d4 |]\n")] == [74, 76, 74, 73, 74]
    assert [m for *_, m, _ in heard(H + "!mordent!B2 A4 |]\n")] == [71, 69, 71, 69]
    lean = heard(H + "{c2}B4 A2 |]\n")
    assert [m for *_, m, _ in lean] == [72, 71, 69] and abs(lean[1][0] - 1) < 0.02, lean
    after = heard(H + "TB4 {>AB} c2 |]\n")
    assert [m for *_, m, _ in after[-3:]] == [69, 71, 72], after
    print("ok   how the French marks sound")

# the sign over an ornament: what the bar has changed, what the music around asks for, and nothing that music21 thinks of
lines = "=c2d2 TB2 | A4 T^A2 | !=!TE4 !prall!E2 | c4- !prall!c2 |]"
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.abc"
    f.write_text(f"X:1\nM:3/4\nL:1/8\nK:D\n{lines}\n", encoding="utf-8")
    head, voices = copied.read(f)
    x = f.with_suffix(".musicxml")
    copied.musicxml(head, voices[0], x)
    seen = [
        [a.text for a in o.iter("accidental-mark")] for o in check.ET.parse(x).getroot().iter("ornaments")
    ]
assert seen == [["natural"], [], ["natural"], [], []], seen
print("ok   the signs over the ornaments")

# a swell that ends on the note where a fading begins: both are drawn. A sextuplet is one six, and a breath is a comma
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.abc"
    f.write_text(
        "X:1\nM:3/4\nL:1/8\nK:C\n!<(!c2 !<)!!>(!d2 !>)!e2 | (6c/d/e/f/g/a/ !,!c4 |]\n", encoding="utf-8"
    )
    head, voices = copied.read(f)
    assert not copied.faults(voices)
    x = f.with_suffix(".musicxml")
    copied.musicxml(head, voices[0], x)
    assert not faults(x), faults(x)
    seen = x.read_text(encoding="utf-8")
assert [seen.count(f'type="{k}"') for k in ("crescendo", "diminuendo")] == [1, 1], seen
assert seen.count("<actual-notes>6<") == 6 and seen.count("<breath-mark") == 1, seen
assert seen.count("<tuplet ") == 2, seen
assert 'bracket="no"' in seen, "its beam says enough"
print("ok   two hairpins in a row, a sextuplet and a breath")

# quavers without a rest: the only air is where the comma says
row = [[i / 2, 0.5, 72] for i in range(41)]
assert check.airless(row, [], lambda q: q) == (20, 0)
assert check.airless(row, [12.0], lambda q: q) == (12 - 0.5, 0)
print("ok   a comma to breathe is air")

# a card with an ambience that the app does not know would be left out of any library
said = []
for mood in ("petals", "waves"):
    m = dict.fromkeys(("title", "composer", "collection", "about", "rights"), "x")
    m |= dict(id=mood, palette=("#000000", "#111111", "#222222"), ambience=mood)
    check.card(m, Path("none"), {"petals", "waves"}, lambda *x, mood=mood: said.append((mood, x[1])))
assert [x for x in said if x[1] == "card"] == [("waves", "card")], said
print("ok   an ambience that does not exist")

# a tune of the database whose second part is in another key: its signature lasts until the next one, and is that of the part wherever it is played
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "x.abc"
    f.write_text(
        "X:1\nT:x\nY:BA\nM:4/4\nL:1/4\nK:D\nP:A\ncfcf|cfcf|\nK:G\nP:B\ncfcf|cf=fc|\n", encoding="latin-1"
    )
    notes = abc.read(abc.tunes(f)["x"][0])[0]
seen = [m % 12 for *_, m in notes]
assert seen == [0, 6, 0, 6, 0, 6, 5, 0] + [1, 6] * 4, seen
print("ok   a change of key in the middle of a tune")

# the pulse of an arrangement of ours: still, and only the last bars close it. Of a work with the time of its composer, nothing is said
for name, breath, recipe, want in (
    ("still", 0, "0v", []),
    ("gives way in each phrase", 0.04, "0v", ["4", "8"]),
    ("of its composer", 0.04, "0r", []),
):
    said, t = [], [0.6]
    for b in range(16):
        t.append(t[-1] + 2 * (1 + (breath if b % 4 == 3 else 0) + (0.3 if b > 13 else 0)))
    m = {"meter": [4, 4], "recipe": recipe, "map": {"q": [4 * i for i in range(17)], "t": t}}
    check.steady(m, lambda kind, rule, bar, what, said=said: said.append(bar))
    assert said[:2] == want, (name, said)
print("ok   a pulse that moves before the end")

# a note that begins in the middle of its wave is a pop, and one that is plucked is not; and no sound file keeps the option that made them
t = np.arange(int(0.5 * band.SR)) / band.SR
wave = 0.2 * np.sin(2 * np.pi * 220 * t + 1.2) * np.exp(-4 * t)
for name, x, want in (("cut", wave, 1), ("plucked", wave * np.minimum(1, t / 0.004), 0)):
    x = np.concatenate([np.zeros(int((1 + band.PRE) * band.SR)), x])
    assert len(band.pops(np.stack([x, x], 1), [(1, 1.4, 57, 80)])) == want, name
with tempfile.TemporaryDirectory() as tmp:
    (Path(tmp) / "a.sfz").write_text("<global>\nampeg_dynamic=1\n<region>\nsample=a.wav\n", encoding="utf-8")
    for held in (True, False):
        S = players.Sound("a.sfz", 0, 0, 0, held, 0, 127)
        assert "ampeg_dynamic" not in band.lined(Path(tmp), S).read_text(encoding="utf-8")
print("ok   a note that begins with a pop")

# the sampler writes 16 bits: a soft note that is not raised before is made of a few steps, and hisses when the mix brings it up
for name, peak, want in (("soft", 0.0002, True), ("raised", 0.0002 * 10 ** (band.LIFT / 20), False)):
    x = np.round(wave / 0.2 * peak * 32768) / 32768
    assert band.coarse(x) == want, name
    lift = band.room_above(x)
    assert 0.3 < np.abs(x).max() * 10 ** (band.LIFT * lift / 127 / 20) < 0.95 or lift == 127, name
assert not band.coarse(np.zeros(9)) and band.room_above(np.zeros(9)) == 0
print("ok   a soft note without a hiss")

# sfizz repeats one sample in each note, and stops dead at the last message: both are heard as pops
a = 1.0
n = (round((a + band.PRE) * 1000) * band.SR // 1000 // band.BLOCK + 2) * band.BLOCK
x = 0.2 * np.sin(2 * np.pi * 440 * np.arange(3 * band.SR) / band.SR).astype("f4")
x = np.stack([x, x], 1)
bad = x.copy()
bad[n] = bad[n - 1]
assert np.abs(bad - x).max() > 1e-3 > 100 * np.abs(band.whole(bad, [(a, 2, 69, 80)]) - x).max()
assert band.severed(x) and not band.severed(x * np.linspace(1, 0, len(x))[:, None] ** 2)
assert not band.severed(np.zeros((9000, 2)))
print("ok   a sample said twice, and an instrument that is cut dead")

# an instrument is gone over from end to end: a cut in the middle of what it holds is a leap, and the beginning of a note is not
t = np.arange(6 * band.SR) / band.SR
x = 0.1 * np.sin(2 * np.pi * 330 * t) + 0.02 * np.sin(2 * np.pi * 1900 * t)
x[: band.SR] = 0
assert not band.leaps(np.stack([x, x], 1), [1.0])
x[int(4.3008 * band.SR) :] *= 0.06
got = band.leaps(np.stack([x, x], 1), [1.0])
assert len(got) == 1 and abs(got[0][0] - 4.3) < 0.01, got
# and who comes in again after a breath does not cut what still rings
t = np.arange(5 * band.SR) / band.SR
x = 0.1 * np.sin(2 * np.pi * 330 * t)
ev = [band.Struck([0.2, 2.0, 64, 80]), band.Struck([2.3, 3.6, 64, 80])]
assert not band.leaps(band.gentle(np.stack([x, x], 1), ev), [e[0] + band.PRE for e in ev])
t = "<region>\nsample=a_v1_.wav\nlokey=1\nlovel=0\nhivel=60\n<region>\nsample=a_v2_.wav\nlokey=1\nlovel=61\nhivel=127\n"
assert (
    band.without_crackle(t, "_v1_").split() == "<region> sample=a_v2_.wav lokey=1 lovel=0 hivel=127".split()
)
print("ok   an instrument that is cut in the middle of what it holds")

# the first note of a phrase of bows is started long before, because it opens slowly: it still has to reach the next one
song = band.Song("joined", bpm=120, meter=(4, 4), bars=2)
song.play("violins", "(c5:2 d5 | e5:2 f5)", 0)
slow = {"late": dict.fromkeys(range(40, 100), 0.17), "late slurred": dict.fromkeys(range(40, 100), 0.02)}
ev = song._hands("violins", song.parts["violins", "all"], lambda q: q / 2, slow, True)
assert len(ev) == 4 and all(b[0] < a[1] for a, b in zip(ev, ev[1:])), ev
print("ok   a phrase without a hole after its first note")

# the patterns that the bands share fill the bar in every metre, and no low note goes under the double basses
for metre, bar in (
    ((2, 4), 2),
    ((3, 4), 3),
    ((4, 4), 4),
    ((2, 2), 4),
    ((6, 8), 3),
    ((3, 8), 1.5),
    ((3, 2), 6),
):
    said = []
    fake = SimpleNamespace(play=lambda inst, text, a, level=None, said=said: said.append((inst, text)))
    piece = SimpleNamespace(bar=bar, meter=metre, chords="G | Em | G Em | G | Em")
    V = {"G": ("g2", "d3", "[g3 b3 d4]"), "Em": ("e3", "b2", "[g3 b3 e4]")}
    *_, feet, off, wave, hold = patterns.patterns(fake, piece, V)
    feet("basses_pizz", 0, 5, 0.4)
    off("guitar", 0, 5, 0.4)
    wave("harp", 0, 5, 0.4)
    hold("cellos", 0, "g2 | e3 | g2 e3 | g2 | e3")
    for inst, text in said:
        song = band.Song("patterns", bpm=100, meter=metre, bars=5)
        song.play(inst, text, 0)
        for line in text.split("|"):
            much, last = 0, None
            for x in re.sub(r"\[[^]]*\]", "c4", line).split():
                if re.match(r"[a-gr]", x.strip("()~")):
                    last = float(x.strip("()~").rstrip(".").split(":")[1].rstrip(".")) if ":" in x else last
                    much += last
            assert abs(much - bar) < 1e-6 or last is None, (metre, inst, line, much)
    assert "e2" in said[0][1], said[0]
print("ok   the patterns that the bands share, in every metre")

# the chords that the tunes for the smallest work out by themselves: the bass below, no root twice when there are four notes, and nobody out of their reach
assert nursery.voicing("G") == ("g2", "d3", "[g3 b3 d4]"), nursery.voicing("G")
assert nursery.voicing("D7") == ("d3", "a2", "[f#3 a3 c4]"), nursery.voicing("D7")
assert nursery.voicing("G/B")[0] == "b2" and nursery.voicing("Bb")[0] == "bb2"
print("ok   the chords of the tunes for the smallest")

# a tune ends at home: its last note is of the chord of its key, and that is the chord under it. Who does not do so has a reason, and a band that takes it home
ELSEWHERE = {
    "greensleeves", "nana-brahms", "fur-elise", "aloha-oe",  # what comes last is an ending of the work or of the arrangement
    "dios-os-guarde", "maria-espinos",  # the last bar has several chords, and the band plays the one that is left
    "boda-mairi", "connacht", "jenny-lind", "branle-chevaux",  # dances that end where they begin again: the bars after them close
}  # fmt: skip


def pitch(x):
    return (abc.STEP[x[0].upper()] + x.count("#") - x[1:].count("b") - x.count("-")) % 12


for i, p in orchestra.known().items():
    if i in ELSEWHERE or not orchestra.source(i):
        continue
    q, _, last, *_ = p.notes()[-1]
    bar = int(q / p.bar + 1e-6)
    inside = p.chords.split("|")[bar].split()
    chord = inside[min(len(inside) - 1, int((q / p.bar - bar) * len(inside) + 1e-6))]
    home = pitch(p.key)
    assert pitch(re.match("[A-G][#b]?", chord)[0]) == home, f"{i}: it ends over {chord}, in {p.key}"
    third = 3 if p.key[0].islower() else 4
    assert (last - home) % 12 in (0, third, 7), f"{i}: its last note is not of the chord of {p.key}"
print("ok   every tune with a band of its own ends at home")

# a line of bows that holds: what comes again goes on, what changes is slurred, and a short note, a breath or a silence lets go
from types import SimpleNamespace  # noqa: E402

from bt.reband import joined  # noqa: E402

line = [
    (0, 0.9, 60, "", 0.5, 0.5),
    (1, 0.9, 60, "", 0.5, 0.5),
    (2, 1, 62, "", 0.5, 0.5),
    (3, 1, 62, ".", 0.5, 0.5),
    (5, 1, 64, "", 0.5, 0.5),
]
bows = SimpleNamespace(parts={("violas", "all"): list(line), ("basses", "all"): [(0, 1, 50, "", 0.5, 0.5)]})
joined(bows)
assert [(n[0], n[1], n[2], n[3]) for n in bows.parts["violas", "all"]] == [
    (0, 2, 60, "t"),
    (2, 1, 62, "s"),
    (3, 1, 62, "."),
    (5, 1, 64, ""),
], bows.parts
assert bows.parts["basses", "all"][0][2] == 38
print("ok   the bows that hold, in one line")

# a line for bows never holds one note for ever
bows = SimpleNamespace(parts={("violas", "all"): [(q, 1, 60, "", 0.5, 0.5) for q in range(6)]})
joined(bows, most=4)
assert [(n[0], n[1], n[3]) for n in bows.parts["violas", "all"]] == [(0, 4, ""), (4, 2, "")], bows.parts
print("ok   a note that comes again and again gets a new bow")

# the hands of a reduction, handed over to instruments: [quarter, quarters, midi, marks, strength, strength]
from bt import hands  # noqa: E402

chords = [[q, 0.25, m, "", 0.5, 0.5] for q in (0, 1, 3) for m in (48, 55, 64)]
assert [n[2] for n in hands.line(chords, 0)] == [48] * 3 and [n[2] for n in hands.line(chords, -1)] == [
    64
] * 3
assert [n[2] for n in hands.line(chords[:1], 0, 1)] == [48], "of one note, one"
assert [n[:2] for n in hands.held(hands.line(chords, 0))] == [[0, 1], [1, 2], [3, 0.25]]
assert [n[2] for n in hands.within(chords[:3], 50, 60)] == [60, 55, 52]
assert [n[:3] for n in hands.gathered(chords[:3], 2, 1.5)] == [[0, 1.5, m] for m in (48, 55, 64)]
quick = [[0, 1, 60, "", 0.5, 0.5], [1, 0.25, 62, "", 0.5, 0.5], [1.25, 0.75, 64, "", 0.5, 0.5]]
assert [n[:3] for n in hands.steady(quick)] == [[0, 1.25, 60], [1.25, 0.75, 64]]
print("ok   the hands of a reduction, handed over")
