"""python tests/denemo_test.py     the reader of Denemo: small pieces of its XML, written here on purpose, and the ABC and the chords that must come out"""

import gzip
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bt import continuo, copied
from bt import denemo as D

LONG = {
    "b": "breve",
    "1": "whole",
    "2": "half",
    "4": "quarter",
    "8": "eighth",
    "16": "sixteenth",
    "32": "thirty-second",
}


def key(k):
    note, mode = k.split()
    acc = {"b": "flat", "#": "sharp"}.get(note[1:])
    inside = f'<accidental name="{acc}"/>' if acc else ""
    return f'<modal-key-signature note-name="{note[0]}" mode="{mode}">{inside}</modal-key-signature>'


def time(t):
    return "<simple-time-signature><numerator>{}</numerator><denominator>{}</denominator></simple-time-signature>".format(
        *t.split("/")
    )


def order(text, tag="X", shown=""):
    text = text.replace("&", "&amp;").replace("<", "&lt;")
    return f"<lily-directive><tag>{tag}</tag><postfix>{text}</postfix><display>{shown}</display></lily-directive>"


def note(s):
    """'9#/8.~(' : the step from middle C, its accidental, /length, dots, and: ~ tie, ( slur begins, ) ends, g small, [6] figures, \\trill an order; several notes with +"""
    import re

    m = re.fullmatch(r"([-\d#b+=]+|r)/(\d+|b)(\.*)([~()g]*)(\[[^\]]*\])?((?:\\\w+)*)", s)
    assert m, s
    d = f'<duration base="{LONG[m[2]]}"><dots>{len(m[3])}</dots></duration>'
    if m[1] == "r":
        return f"<rest>{d}</rest>"
    ps = ""
    for x in m[1].split("+"):
        n = re.match(r"-?\d+", x)[0]
        a = {"#": "sharp", "##": "double-sharp", "b": "flat", "bb": "double-flat"}.get(x[len(n) :])
        ps += f"<note><middle-c-offset>{n}</middle-c-offset>{f'<accidental name={chr(34)}{a}{chr(34)}/>' if a else ''}</note>"
    return (
        ('<chord grace="true">' if "g" in m[4] else "<chord>")
        + d
        + "<tie/>" * ("~" in m[4])
        + "<slur-begin/>" * ("(" in m[4])
        + "<slur-end/>" * (")" in m[4])
        + (f"<figure>{m[5][1:-1]}</figure>" if m[5] else "")
        + (f"<directives><directive><postfix>-{m[6]}</postfix></directive></directives>" if m[6] else "")
        + f"<notes>{ps}</notes></chord>"
    )


def bar(s):
    out = ""
    for x in s.split():
        if x == "3[":
            out += "<tuplet-start><multiplier><numerator>2</numerator><denominator>3</denominator></multiplier></tuplet-start>"
        elif x == "]":
            out += "<tuplet-end/>"
        elif x[0] == "!":
            out += {
                "!:|": order('\\bar ":|."'),
                "!|:": order('\\bar ".|:"'),
                "!:|:": order('\\bar ":..:"'),
                "!1": order('\\set Score.repeatCommands = #\'((volta "1"))'),
                "!2": order('\\set Score.repeatCommands = #\'((volta "2"))'),
                "!end": order("\\set Score.repeatCommands = #'((volta #f))"),
                "!p": order(" \\p", "DynamicText", "p"),
                "!{": order("\n%{\n"),
                "!}": order("\n%}\n"),
                "!break": order("\\break", "LineBreak"),
            }[x]
        elif x.startswith("up="):
            out += order(f"\\partial {x[3:]} ", "Upbeat")
        elif x.startswith("time="):
            out += f"<time-signature>{time(x[5:])}</time-signature>"
        elif x.startswith("key="):
            out += f"<key-signature>{key(x[4:].replace('_', ' '))}</key-signature>"
        else:
            out += note(x)
    return f"<measure>{out}</measure>"


def piece(*voices, k="G major", t="4/4", title="I - Largo"):
    vs = "".join(
        f'<voice><voice-info><voice-name>v{i}</voice-name></voice-info><initial-voice-params><clef name="{"bass" if i else "treble"}"/>'
        f"<key-signature>{key(k)}</key-signature><time-signature>{time(t)}</time-signature></initial-voice-params><measures>{''.join(map(bar, v))}</measures></voice>"
        for i, v in enumerate(voices)
    )
    return (
        '<?xml version="1.0"?><score xmlns="http://denemo.org/xmlns/Denemo"><movement><header-directives><directive><tag>TitledPiece</tag>'
        f"<display>{title}</display></directive></header-directives><voices>{vs}</voices></movement></score>"
    )


with tempfile.TemporaryDirectory() as tmp:

    def read(text, packed=False):
        f = Path(tmp) / "x.denemo"
        f.write_bytes(gzip.compress(gzip.compress(text.encode())) if packed else text.encode())
        return D.movements(D.load(f))[0]

    def abc(*voices, **how):
        _, vs, _ = read(piece(*voices, **how))
        out = Path(tmp) / "x.abc"
        bad = D.write(out, "x", [v.bars for v in vs])  # this one compares every note with the source
        assert not bad, bad
        return out.read_text("utf-8"), copied.read(out)[1]

    def line(*bars, **how):
        """The first voice, with its spaces made one"""
        return " ".join(abc(bars, **how)[0].partition("V:1\n")[2].split())

    # What there is: gzipped (even twice) or not, the title without its number's dash
    name, vs, lost = read(piece(["9/4 9/4 9/2"], ["-3/1"]), packed=True)
    assert name == "I Largo" and [v.clef for v in vs] == ["treble", "bass"] and not lost, (name, lost)

    CASES = {
        # Accidentals: Denemo says all of them, ABC only those that the key and the bar do not give
        "accidentals": (["3#/4 3/4 3#/4 3#/4", "3#/1", "6b/2 6/2"], {}, "F4 =F4 ^F4 F4 | F16 | _B8 =B8 |"),
        "flats": (["6b/4 9b/4 6/4 9/4"], {"k": "F major"}, "B4 _e4 =B4 =e4 |"),
        "minor": (["2b/4 5b/4 6b/4 6/4"], {"k": "C minor"}, "E4 A4 B4 =B4 |"),
        "octaves": (["-1/4 0/4 7/4 14/4"], {"k": "C major"}, "B,4 C4 c4 c'4 |"),
        "double sharp": (["3##/1"], {}, "^^F16 |"),
        "dots": (["7/4. 8/8 9/8.. 8/32 7/4"], {"k": "C major"}, "c6 d2 e7/2d/2 c4 |"),
        # Ties go with their note, and slurs may share it
        "ties": (["9/2 9/2~", "9/4 8/4 7/2"], {"k": "C major"}, "e8 e8- | e4 d4 c8 |"),
        "slurs": (["9/8( 8/8) 7/8( 8/8)( 9/4) r/4"], {"k": "C major"}, "(e2d2) (c2(d2) e4) z4 |"),
        "slurs with one end": (["9/4g( 8/4) 7/4( 8/4 9/4"], {"k": "C major"}, "{e4}d4 c4 d4 e4 |"),
        "trills": (["8/2\\trill 9/4\\fermata 8/4\\staccato"], {}, "Td8 He4 .d4 |"),
        # Small notes lean on the beat with the length that they have; before a bar line they finish what was there
        "small notes": (["8/8g 7/2 9/16g( 8/16g 7/2)"], {"k": "C major"}, "{d2}c8 {e1d1}c8 |"),
        "triplets": (["3[ 7/8( 8/8 9/8) ] 7/4 r/2"], {"k": "C major"}, "(3(c2d2e2) c4 z8 |"),
        "unequal triplets": (["3[ 7/4 8/8 ] 9/4 r/2"], {"k": "C major"}, "(3:2:2c4d2 e4 z8 |"),
        "a dotted triplet": (["3[ 7/8. 8/16 9/8 ] 7/4 r/2"], {"k": "C major"}, "(3c3de2 c4 z8 |"),
        "a rest in a triplet": (["3[ r/8 8/8 9/8 ] 7/4 r/2"], {"k": "C major"}, "(3z2d2e2 c4 z8 |"),
        "dynamics": (["!p 9/2 8/2"], {}, "!p!e8 d8 |"),
        "an upbeat": (["up=4 8/4", "9/1"], {}, "d4 | e16 |"),
        "a bar of silence": (["9/1", "", "9/1"], {}, "e16 | z16 | e16 |"),
        "commented out": (["9/2 !{ 8/2 !} 7/2"], {}, "e8 c8 |"),
        "a new line says nothing": (["9/2 !break 7/2"], {}, "e8 c8 |"),
        "a new key at the end of a bar is for the next": (
            ["3#/1 key=C_major", "3#/1"],
            {},
            "F16 |[K:C] ^F16 |",
        ),
        "a new time": (["9/1", "time=3/4 9/2."], {}, "e16 |[M:3/4] e12 |"),
    }
    for what, (bars, how, want) in CASES.items():
        got = line(*bars, **how)
        assert got.replace(" ", "") == want.replace(" ", ""), (what, got, want)

    # Repeats: with their upbeats, and with first and second endings
    def played(*bars, **how):
        v = abc(bars, **how)[1][0]
        return copied.unfold(v), v

    order_, v = played("up=4 8/4", "9/1", "9/2. !:|: 8/4", "9/1", "9/2. !:|")
    assert order_ == [0, 1, 2, 0, 1, 2, 3, 4, 5, 3, 4, 5] and [sum(n.d for n in b.notes) for b in v] == [
        1,
        4,
        3,
        1,
        4,
        3,
    ], (order_, v)
    order_, v = played("9/1", "8/1", "!1 7/1 !:|", "!2 6/1 !end", "5/1")
    assert order_ == [0, 1, 2, 0, 1, 3, 4] and [b.ending for b in v] == [0, 0, 1, 2, 0], (order_, v)
    order_, _ = played("9/1", "!|: 8/1", "7/1 !:|", "6/1")
    assert order_ == [0, 1, 2, 1, 2, 3], order_

    # A bar that does not add up is said, not mended; an octave stop keeps its outer note, and it is said
    assert D.faults(read(piece(["9/2", "9/1", "9/2", "9/1"]))[1][0].bars) == [(2, 2, 4)]
    _, vs, lost = read(piece(["9+11/1"], ["-3+4/1"]))
    assert [v.bars[0].notes[0].pitch for v in vs] == [(11, 0), (-3, 0)] and lost == {"double stop": 2}, (
        vs,
        lost,
    )
    try:
        read(piece(["9/1"]).replace("<measure>", "<measure><mystery/>"))
        raise SystemExit("what is not known must stop it")
    except AssertionError as e:
        assert "mystery" in str(e)

    # Figures: the bass (steps from middle C), what is written over it, the key, and the notes of the chord
    def pcs(s):
        return {"C C# D Eb E F F# G Ab A Bb B".split().index(x) for x in s.split()}

    for p, figures, k, want in [
        ((-7, 0), "5", 0, "C E G"),
        ((-7, 0), "_", 0, None),  # nothing written: the ear decides
        ((-7, 0), "", 0, None),
        ((-5, 0), "6", 0, "E G C"),
        ((-5, 0), "_+", 0, "E Ab B"),
        ((-3, 0), "_-", 1, "G Bb D"),
        ((-3, 0), "7", 0, "G B D F"),
        ((-1, 0), "6 5", 0, "B D F G"),
        ((-1, 0), "5/", 0, "B D F G"),
        ((-4, 0), "4+", 0, "F G B D"),
        ((-4, 0), "4 2", 0, "F G B D"),
        ((-3, 0), "6 4", 0, "G C E"),
        ((-3, 0), "4", 0, "G C D"),
        ((-4, 1), "_+", 1, "F# Bb C#"),  # a dominant has a perfect fifth, whatever the key says
        ((-4, 1), "6-", 1, "F# A D"),
        ((-7, 0), "4-", 1, "C F G"),
        ((-1, 0), "7", 0, "B D F A"),
        ((-2, 1), "6", 1, "Bb C# F#"),  # the third over a leading note is never diminished
        ((-5, 0), "6 4+", 1, "E F# Bb C#"),
        ((-2, 0), "6-", 1, "A C F"),
        ((-6, 0), "4 3", 0, "D F G B"),
        ((-6, 0), "9", 0, "D F A"),
    ]:
        got = D.chord(p, figures, k)
        assert got == (pcs(want) if want else None), (p, figures, k, got, want)

    # Over a long note, `4|3` is shared out; and the chords that come out are those of the composer
    _, vs, _ = read(piece(["9/2 8/2", "7/1"], ["-3/2[6] -3/2[4|3]", "-7/1"], k="C major"))
    got = D.figured(vs[1].bars)
    assert got == [(0, 2, pcs("G B E")), (2, 1, pcs("G C D")), (3, 1, pcs("G B D"))], got
    voices = abc(["9/2 8/2", "7/1"], ["-3/2[6] -3/2[4|3]", "-7/1"], k="C major")[1]
    assert continuo.harmony(*voices, 0, F(1), got) == [["Em", "Em", "Gsus4", "G"], ["C"] * 4]
    assert continuo.tones("Gsus4") == [7, 0, 2]
    # The 4 waits for its 3 over a passing note, and the keyboard rests with the bass
    bass = ["-3/4[4] -4/4 -3/4[_+] r/4"]
    _, vs, _ = read(piece(["7/1"], bass, k="C major"))
    got = D.figured(vs[1].bars)
    assert got == [(0, 2, pcs("G C D")), (2, 1, pcs("G B D"))], got
    two = abc(["7/1"], bass, k="C major")[1][1]
    assert D.quiet([["G"] * 4], two, F(1)) == [["G", "G", "G", "-"]]
    flute = abc(["14/1"], bass, k="C major")[1][0]
    assert all(
        q < 3 for q, _, _ in continuo.realize([["Gsus4", "Gsus4", "G", "-"]], F(1), flute, two, 1)["piano"]
    )
print("denemo:", len(CASES), "cases and their figures")
