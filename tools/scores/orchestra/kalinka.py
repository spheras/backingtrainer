"""Kalinka: a village band that begins as if it did not want to, stops to look at the garden, and comes back quicker each time. The pulse never moves: what hurries
is the band. In the first refrain it gives one chord for each beat, in the second one two, and in the last one four. What it says of its own is a sigh of the
basses, E F# G, that opens each refrain.

Who plays, and why. Guitar: the Russian one goes with these songs as much as the balalaika, of which there is no free sound that is good enough; the strings that are
plucked take its place, many together, as in the bands of balalaikas. Cellos, violas and bassoon with long notes: the verse belongs to a choir of men, low and slow,
and they are the ones who sing it here. Clarinet: it answers in the silences. Violins with the bow, timpani, tambourine and cymbal: the last refrain, that is danced."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -20.5
ROUND = (84, 4)
WHY = "It is a song with a refrain, and the refrain is asked for again and again. The two bars after the last note are for the last time only."
CODA = "ours"

E, EB, B7, BF, BD = (
    ("e2", "[g3 b3 e4]"),
    ("b2", "[g3 b3 e4]"),
    ("b2", "[a3 b3 d#4]"),
    ("f#2", "[a3 b3 d#4]"),
    ("d#3", "[a3 b3 f#4]"),
)
CALL = [(B7, BF), (B7, BF), (B7, BD), (E, EB)]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(inst, chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if "violins" in inst and chord[1:3] == "g3" else chord

    def refrain(at, times, low, high, level, quick, dyn="p"):
        """`quick`: how many chords in each beat"""
        beat = {1: "r:.5 {0}:.5.", 2: "{0}:.5. {0}.", 4: "{0}:.25. {0}. {0}. {0}."}[quick]
        for inst in low:
            line = bars(f"{a[0]}:.5. r {b[0]}. r" for a, b in CALL * times)
            p(inst, f"{dyn} {line.replace('d#3', 'd#2') if 'basses' in inst else line}", at, level=level)
        for inst in high:
            line = bars(" ".join(beat.format(above(inst, h[1])) for h in b) for b in CALL * times)
            p(inst, f"{dyn} {line}", at, level=level * 0.72)

    def garden(at, full):
        """The verse: 24 bars, wide"""
        v = "mp" if full else "p"
        p("cellos", legato(f"{v} < g2:2 | f#2 | > g2 | b2 | < g2 | a2 | > b2 | g2:1.8 r:.2 | {v} < c3:2 | e3 | > d3 | c3 | < b2 | d3 | > g2 | b2:1.8 r:.2 | {v} < c3:2 | e3 | > d3 | c3 | < f#2 | a2 | > g2 | b2:.9 r:1.1"), at)  # fmt: skip
        p("violas", legato(f"{v} < d4:2 | c4 | > b3 | d4 | < b3 | c4 | > d4 | b3:1.8 r:.2 | {v} < g3:2 | c4 | > a3 | c4 | < b3 | d4 | > b3 | d4:1.8 r:.2 | {v} < c4:2 | g3 | > a3 | c4 | < a3 | c4 | > d4 | d#4:.9 r:1.1"), at)  # fmt: skip
        p("bassoon", legato("pp < b2:2 | a2 | > d3 | g2 | < b2 | f#2 | > d3 | g2:1.8 r:.2 | pp < e3:2 | g3 | > f#3 | f#3 | < g3 | b3 | > g3 | g3:1.8 r:.2 | pp < e3:2 | g3 | > f#3 | f#3 | < a3 | f#3 | > g3 | f#3:.9 r:1.1"), at)  # fmt: skip
        p("basses_pizz", "p " + bars(f"{x}:1 r" for x in "g2 d3 g2 g2 g2 d3 g2 g2 c3 c3 d3 d3 g2 d3 g2 g2 c3 c3 d3 d3 d3 d3 g2 b2".split()), at, level=0.44)  # fmt: skip
        # Where the tune waits on its last note, somebody answers from the other side of the hedge
        p("clarinet", "ppp < (b4:1 d5 | > g4:1.8) r:.2", at + 14)

    # 0-3: the basses sigh
    p(
        "guitar",
        "p e2:1 [g3 b3 e4]:.5 r | a2:1 [a3 c4 e4]:.5 r | b2:1 [g3 b3 e4]:.5 r | b2:.5 d#3 f#3 r",
        0,
        level=0.5,
    )
    p("cellos", "pp < (e2:1 f#2 | g2 a2 | > b2:1.8) r:.2 | r:2", 0)
    p("bassoon", "ppp < (e3:1 f#3 | g3 a3 | > g3:1.8) r:.2 | r:2", 0)

    # 4-11: as if it did not want to
    refrain(4, 2, ("guitar", "basses_pizz"), ("guitar",), 0.5, 1)
    p(
        "violas_pizz",
        "p " + bars(["r:.5 [a3 d#4] r [a3 d#4]"] * 3 + ["r:.5 [g3 b3] r [g3 b3]"]),
        8,
        level=0.36,
    )
    p("cellos", "r:1 ppp < (e3:.5 d3 | > b2:1.8) r:.2", 11)

    # 12-35: the garden
    p("guitar", "p " + bars(f"{x}:.5 {y}:.5 {z} {y}" for x, y, z in (("g2", "d3", "b3"), ("d3", "a3", "c4"), ("g2", "d3", "b3"), ("g2", "d3", "b3")) * 2), 12, level=0.44)  # fmt: skip
    p("guitar", "p " + bars(f"{x}:.5 {y}:.5 {z} {y}" for x, y, z in (("c3", "g3", "e4"), ("c3", "g3", "e4"), ("d3", "a3", "c4"), ("d3", "a3", "c4"), ("g2", "d3", "b3"), ("g2", "d3", "b3"), ("g2", "d3", "b3"), ("g2", "d3", "b3"), ("c3", "g3", "e4"), ("c3", "g3", "e4"), ("d3", "a3", "c4"), ("d3", "a3", "c4"), ("d3", "a3", "c4"), ("d3", "a3", "c4"), ("g2", "d3", "b3"))), 20, level=0.44)  # fmt: skip
    p("guitar", "p b2:1 r", 35, level=0.44)
    garden(12, False)

    # 36-51: two for each beat
    refrain(36, 2, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "guitar"), 0.48, 2)
    refrain(44, 2, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz", "guitar"), 0.5, 2)
    p(
        "clarinet",
        legato(
            "ppp < f#4:2 | > d#4 | < f#4:1 a4 | > g4:.9 r:1.1 | pp < f#4:2 | > d#4 | < f#4:1 a4 | > g4:.9 r:1.1"
        ),
        44,
    )
    s.beat("tambourine", "..o.", 44, 8, level=0.24)

    # 52-75: the garden, in the evening
    garden(52, True)
    p("violins", legato("pp < g4:2 | a4 | > g4 | b4 | < g4 | f#4 | > g4 | b4:1.8 r:.2 | p < e5:2 | c5 | > d5 | a4 | < b4 | d5 | > g4 | b4:1.8 r:.2 | p < e5:2 | c5 | > d5 | a4 | < f#4 | a4 | > g4 | a4:.9 r:1.1"), 52)  # fmt: skip
    p("horn", "ppp < c4:2 | e4 | pp > d4 | c4 | > b3:1.8 r:.2", 60)
    p("timpani_roll", "r:.5 p < b2:.9 r:.6", 75)

    # 76-83: four for each beat
    refrain(
        76,
        2,
        ("cellos_short", "basses_short", "bassoon_short"),
        ("violins_short", "violas_short"),
        0.54,
        4,
        "mp",
    )
    refrain(76, 2, ("guitar",), ("violins_pizz", "violas_pizz"), 0.48, 2, "mp")
    p("violins", "r:1 p < (d#5:.25 e5 f#5 a5 | b5:.9) r:1.1", 78)
    p(
        "horn",
        legato("pp < d#4:2 | > a3 | < d#4 | > b3:1.8 r:.2 | p < d#4:2 | > a3 | < d#4 | > b3:1.8 r:.2"),
        76,
    )
    p("timpani", "mp " + bars(["b2:1 r", "b2:1 r", "b2:1 b2", "e3:1 r"] * 2), 76, level=0.42)
    s.beat("tambourine", "oooo", 76, 8, level=0.24)
    s.beat("bass_drum", "x...", 76, 8, level=0.2)
    s.beat("crash", "x...", 76, 1, level=0.14)

    # 84-85: hey!
    p("violins", "mp < (b4:.25 c#5 d#5 e5 f#5 g5 a5 b5) | r:2", 84)
    for inst, one, two in (("violins_short", "[a3 d#4]", "[b3 e4 g4]"), ("violas_short", "[a3 b3]", "[g3 b3 e4]"), ("cellos_short", "b2", "e2"), ("basses_short", "b1", "e2"), ("bassoon_short", "b2", "e3"), ("violas_pizz", "[a3 d#4]", "[g3 b3 e4]"), ("guitar", "[b2 a3 d#4]", "[e2 b2 e3 g3 b3 e4]")):  # fmt: skip
        p(inst, f"mf {one}:.5. r {one}. {one}. | {two}:1. r", 84, level=0.56)
    p("timpani", "mp b2:1 b2:.5 b2 | mf e3:1 r", 84, level=0.46)
    s.beat("tambourine", "xoxo | x...", 84, 2, level=0.3)
    s.beat("crash", ".... | x...", 84, 2, level=0.16)

    s.trim |= {
        "violins": -5,
        "violins_short": -5,
        "violas": 0,
        "cellos": 0,
        "bassoon": -3,
        "bassoon_short": -7,
        "clarinet": -6,
        "horn": -4,
        "timpani": -2,
        "basses_pizz": -4,
        "guitar": -8,
    }
    s.dynamics([(0, 0.95), (11, 0.95), (12, 1.2), (35, 1.2), (36, 0.85), (51, 0.8), (52, 1.1), (75, 1.0), (76, 0.45), (85, 0.45)])  # fmt: skip
