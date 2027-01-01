"""The Turkish March: somebody practises the piano at home, in Vienna, and the band of the janissaries goes by under the window, with its drums and its bells. The
piano stops to listen, takes it up again, and in the end they are all playing in the street. What the band says of its own is the chord that rolls, at the end.

Who plays, and why. Piano: the piece was written for it, and it keeps here its own left hand, one low note and three chords. Plucked strings, clarinet and bassoon:
they are the house, that begins to hum. Triangle, cymbals, tambourine and bass drum: the four that the bands of the Turks had, and the fashion of that Vienna; even
the pianos had a pedal for them. They play only where the tune turns to major, that is the street. Oboes and horns: the ones who marched with them."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20.5
ROUND = (68, 4)
WHY = "It is a rondo: its first part comes back again and again. The four bars after the last note are for the last time only."
CODA = "ours"

D, DF = ("d3", "[f3 a3]"), ("f3", "[a3 d4]")
AM, AC = ("a2", "[c3 e3]"), ("c3", "[e3 a3]")
F, C7, CE, A7, AE = (
    ("f2", "[c3 f3 a3]"),
    ("c3", "[g3 bb3]"),
    ("e2", "[c3 g3 bb3]"),
    ("a2", "[e3 g3]"),
    ("c#3", "[g3 a3]"),
)
STREET = [F, C7, F, CE, D, A7, D, AE]
# The same chords, for those who do not sit at the piano
HIGH = {
    "d3": "[f3 a3 d4]",
    "f3": "[f3 a3 d4]",
    "a2": "[a3 c4 e4]",
    "c3": "[a3 c4 e4]",
    "f2": "[f3 a3 c4]",
}
SEVEN = {C7: "[g3 bb3 c4]", CE: "[g3 bb3 c4]", A7: "[g3 a3 c#4]", AE: "[g3 a3 c#4]"}


def write(s, _):
    p = s.play
    bars = " | ".join

    def high(c, inst=""):
        x = SEVEN.get(c) or HIGH[c[0]]
        return "[" + x.split(" ", 1)[1] if "violins" in inst else x

    def deep(inst, note):
        """What lies high for the double basses, an octave below"""
        return note.replace("f3", "f2") if "basses" in inst else note

    def left(line, at, level, dyn="p"):
        """The left hand of the piano, as it is written: a low note and three chords"""
        p("piano", f"{dyn} " + bars(f"{b}:.5. {c}. {c}. {c}." for b, c in line), at, level=level)

    def cadence(at, level, dyn="p"):
        p("piano", f"{dyn} a2:.5. [c3 e3 a3]. e2. [g#2 d3 e3].", at, level=level)

    def close(at, level, dyn="p"):
        p("piano", f"{dyn} d3:.5. [f3 a3]. a2. [e3 g3 c#4]. | d3. [f3 a3]. g2. [d3 bb3]. | a2. [d3 a3]. a2. [c#3 g3]. | d2. [f3 a3 d4]. d3. r", at, level=level)  # fmt: skip

    def step(line, at, low, up, level, dyn="p"):
        """The strings: one below and one above, twice in the bar"""
        for inst in low:
            p(
                inst,
                f"{dyn} " + bars(f"{deep(inst, c[0])}:.5. r {deep(inst, c[0])}. r" for c in line),
                at,
                level=level,
            )
        for inst in up:
            p(
                inst,
                f"{dyn} " + bars(f"r:.5 {high(c, inst)}. r {high(c, inst)}." for c in line),
                at,
                level=level * 0.72,
            )

    def lead(at, low, up, level, dyn="p"):
        """The bar of the cadence in A minor, for the strings"""
        for inst in low:
            p(inst, f"{dyn} a2:.5. r e2. r", at, level=level)
        for inst in up:
            a, b = ("[c4 e4]", "[b3 d4]") if "violins" in inst else ("[a3 e4]", "[g#3 e4]")
            p(inst, f"{dyn} r:.5 {a}. r {b}.", at, level=level * 0.72)

    def home(at, low, up, level, dyn="p"):
        """The four bars that close, for the strings"""
        for inst in low:
            p(inst, f"{dyn} d3:.5. r a2. r | d3. r g2. r | a2. r a2. r | d3. r d3. r", at, level=level)
        for inst in up:
            x = ("[a3 d4]", "[c#4 e4]", "[bb3 d4]", "[a3 c#4]") if "violins" in inst else ("[f3 a3]", "[g3 e4]", "[g3 d4]", "[g3 e4]")  # fmt: skip
            p(inst, f"{dyn} r:.5 {x[0]}. r {x[1]}. | r {x[0]}. r {x[2]}. | r {x[0]}. r {x[3]}. | r {x[0]}. {x[0]}. r", at, level=level * 0.72)  # fmt: skip

    HOUSE = [D, D, D, DF, AM, AC]

    def street(at, level, dyn):
        """The janissaries"""
        step(STREET, at, ("cellos_short", "basses_short"), ("violins_short", "violas_short"), level, dyn)
        s.beat("bass_drum", "x...", at, 8, level=0.3)
        s.beat("crash", "o...", at, 8, level=0.09)
        s.beat("triangle", "oooo", at, 8, level=0.26)
        s.beat("tambourine", "..o.", at, 8, level=0.34)
        p("oboe_short", "p " + bars(f"{x}:.5. r {x}. r" for x in ("[f4 a4]", "[e4 g4]", "[f4 a4]", "[e4 g4]", "[d4 f4]", "[c#4 e4]", "[d4 f4]", "[c#4 e4]")), at, level=0.4)  # fmt: skip

    # 0-3: a left hand that warms up
    left([D], 0, 0.5)
    p("piano", "p g2:.5. [d3 bb3]. [d3 bb3]. [d3 bb3].", 1, level=0.5)
    left([DF, A7], 2, 0.5)

    # 4-19: somebody practises
    left(HOUSE, 4, 0.5)
    cadence(10, 0.5)
    left([AM], 11, 0.5)
    left(HOUSE, 12, 0.5)
    cadence(18, 0.5)
    p("piano", "p a2:.5. [c3 e3 a3]. f2. [c3 f3 a3].", 19, level=0.5)
    p("cellos_pizz", "p d2:.5 r:1.5 | d2:.5 r:1.5 | d2:.5 r:1.5 | f2:.5 r:1.5 | a2:.5 r:1.5 | c3:.5 r:1.5 | a2:.5 r e2 r | a2:.5 r f2 r", 12, level=0.44)  # fmt: skip
    p("violas", legato("ppp < a3:2 | a3 | pp bb3 | > a3 | < c4 | > a3 | c4:1 b3 | a3:.9 r:1.1"), 12)

    # 20-27: under the window
    street(20, 0.46, "p")

    # 28-35: the piano takes it up again, and it is not alone
    left(HOUSE[:4], 28, 0.52)
    close(32, 0.52)
    step(HOUSE[:4], 28, ("basses_pizz",), ("violas_pizz",), 0.44)
    home(32, ("basses_pizz",), ("violas_pizz",), 0.44)
    p("bassoon", legato("ppp < d3:2 | f3 | pp a3 | > f3 | < d3:1 a2 | bb2 g2 | a2:2 | > d3:.9 r:1.1"), 28)

    # 36-51: the house has learnt it
    step(HOUSE, 36, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.48)
    lead(42, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.48)
    step([AM], 43, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.48)
    left(HOUSE, 44, 0.48)
    cadence(50, 0.48)
    p("piano", "p a2:.5. [c3 e3 a3]. f2. [c3 f3 a3].", 51, level=0.5)
    step(HOUSE, 44, ("basses_pizz",), ("violins_pizz",), 0.4)
    lead(50, ("basses_pizz",), ("violins_pizz",), 0.4)
    p("clarinet", legato("ppp < d4:2 | f4 | pp a4 | > f4 | < e4 | a4 | > e4:1 d4 | c4:.9 r:1.1"), 44)
    p("cellos", legato("ppp < a2:2 | d3 | pp f3 | > d3 | < c3 | e3 | > c3:1 b2 | a2:.9 r:1.1"), 44)

    # 52-59: this time they come in at the door
    street(52, 0.54, "mp")
    p("horn", legato("pp < c4:2 | > bb3 | < c4 | > g3 | < a3 | > g3 | < a3 | > g3:1.8 r:.2"), 52)
    p("bassoon_short", "mp " + bars(f"{c[0]}:.5. r {c[0]}. r" for c in STREET), 52, level=0.46)

    # 60-67: all together
    left(HOUSE[:4], 60, 0.54, "mf")
    close(64, 0.54, "mf")
    step(HOUSE[:4], 60, ("cellos_short", "basses_short"), ("violins_short", "violas_short"), 0.52, "mp")
    home(64, ("cellos_short", "basses_short"), ("violins_short", "violas_short"), 0.54, "mp")
    s.beat("bass_drum", "x...", 60, 8, level=0.3)
    s.beat("triangle", "oooo", 60, 8, level=0.26)
    s.beat("tambourine", "..o.", 60, 8, level=0.34)
    s.beat("crash", "o...", 60, 1, level=0.12)

    # 68-71: it ends in major, with the chords that roll, as Mozart does
    p("piano", "mf [d3 f#3 a3 d4]!:1 [d3 a3 d4 f#4]! | [d3 f#3 a3 d4]!:.5 [d3 a3 d4 f#4]! [d3 f#3 a3 a4]!:1 | [d2 d3 a3 d4 f#4]:1. [a2 e3 g3 c#4]. | [d2 a2 d3 f#3 a3 d4]:1 r", 68, level=0.6)  # fmt: skip
    for inst, one, two in (("violins_short", "[a3 d4 f#4]", "[c#4 g4]"), ("violas_short", "[f#3 a3 d4]", "[g3 e4]"), ("cellos_short", "d3", "a2"), ("basses_short", "d2", "a1"), ("oboe_short", "[f#4 a4]", "[e4 g4]"), ("horn_short", "[a3 d4]", "[a3 c#4]")):  # fmt: skip
        p(inst, f"mf {one}:1. r | {one}. r | {one}. {two}. | {one}. r", 68, level=0.52)
    s.beat("bass_drum", "x...", 68, 4, level=0.3)
    s.beat("triangle", "oooo | oooo | oooo | x...", 68, 4, level=0.28)
    s.beat("crash", "x... | .... | .... | x...", 68, 4, level=0.14)

    s.trim |= {
        "oboe_short": -6,
        "horn": -5,
        "horn_short": -5,
        "bassoon": -4,
        "bassoon_short": -7,
        "clarinet": -5,
        "violins_short": -4,
        "cellos": -3,
        "basses_pizz": -4,
    }
    s.dynamics([(0, 0.8), (19, 0.8), (20, 0.8), (27, 0.8), (28, 0.8), (51, 0.92), (52, 0.66), (60, 0.55), (67, 0.6), (68, 0.46), (71, 0.5)])  # fmt: skip
