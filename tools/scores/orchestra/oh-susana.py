"""Oh! Susanna: a porch, and whoever passes by sits down to play. Two strings of a guitar, then a small plucked one that runs under the tune; in the chorus the door
opens and the strings come out. The second time round nobody is left sitting.

Who plays, and why. Guitar and strumstick: the song says that it travels with a banjo on its knee, and the strumstick is its small cousin, and the one of its family of
which there is a free sound. Piano: the one of the saloon, bass and chord. Plucked double basses: the foot that beats time. Violins, violas and cellos with the bow:
the chorus, that is sung wide. Bassoon: a grandfather who jokes in the holes of the tune. Hands and tambourine: only the last time."""

from bt.band import legato

HALL = 1.4
LOUDNESS = -20.5
ROUND = (68, 4)
WHY = "It is a song with a chorus, and nobody ever sang it once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
}
ROLL = {
    "G": ("g3:.25 b3 d4 g4", "d4:.25 b3 g4 d4"),
    "C": ("g3:.25 c4 e4 g4", "e4:.25 c4 g4 e4"),
    "D7": ("f#3:.25 a3 c4 f#4", "c4:.25 a3 f#4 c4"),
    "D": ("f#3:.25 a3 d4 f#4", "d4:.25 a3 f#4 d4"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [(x.split()[0], x.split()[-1]) for x in piece.chords.split("|")]

    def low(x, y, deep=False):
        a, b = V[x][0], V[y][1] if x == y else V[y][0]
        return [n.replace("d3", "d2") if deep else n for n in (a, b)]

    def porch(inst, a, b, level, dyn="p"):
        """Bass and chord, twice in each bar"""
        out = []
        for x, y in song[a:b]:
            m, n = low(x, y)
            out.append(f"{m}:.5 {V[x][2]}:.5. {n}:.5 {V[y][2]}:.5.")
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def foot(inst, a, b, level, dyn="p"):
        p(inst, f"{dyn} " + bars("{}:.5. r {}:.5. r".format(*low(x, y, "basses" in inst)) for x, y in song[a:b]), a, level=level)  # fmt: skip

    def roll(a, b, level, dyn="p"):
        p("strumstick", f"{dyn} " + bars(ROLL[x][0] + " " + ROLL[y][1 if x == y else 0] for x, y in song[a:b]), a, level=level)  # fmt: skip

    def door(at, dyn, high):
        """The chorus: C C G D7 G G G-D7 G"""
        if high:
            p(
                "violins",
                legato(f"pp < g4:2~ | {dyn} g4~ | > g4 | f#4 | < g4 | b4~ | > b4:1 f#4 | g4:1.8 r:.2"),
                at,
            )
        p("violas", legato(f"pp < e4:2~ | {dyn} e4 | > d4 | c4 | < b3 | d4~ | > d4:1 c4 | b3:1.8 r:.2"), at)
        p("cellos", legato(f"pp < c3:2 | {dyn} g3~ | > g3 | a3 | < g3~ | g3~ | > g3:1 d3 | g2:1.8 r:.2"), at)

    # 0-3: two strings
    porch("guitar", 0, 4, 0.5)

    # 4-19: the porch
    porch("guitar", 4, 20, 0.5)
    foot("basses_pizz", 4, 20, 0.36)
    roll(12, 20, 0.34)
    p("bassoon", "r:1 p d3:.5. f#3. | g3:.5. r:1.5", 10, level=0.4)
    p("bassoon", "r:1 p d3:.5. f#3. | g3:.5. d3. b2. g2.", 18, level=0.4)

    # 20-35: the door opens
    porch("piano", 20, 36, 0.44)
    porch("guitar", 20, 36, 0.4)
    foot("basses_pizz", 20, 36, 0.4)
    roll(28, 36, 0.32)
    door(20, "pp", False)
    door(28, "p", True)
    p("bassoon", "r:1 p a2:.5. c3. | b2:.5. r d3. r", 22, level=0.4)

    # 36-51: one more sits down each time
    porch("guitar", 36, 52, 0.48)
    foot("basses_pizz", 36, 52, 0.4)
    foot("bassoon", 36, 44, 0.38)
    roll(36, 52, 0.34)
    for inst, lev in (("violas_pizz", 0.38), ("violins_pizz", 0.34)):
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if "violins" in inst else str
        p(
            inst,
            "p " + bars(f"r:.5 {cut(V[x][2])}:.5. r {cut(V[y][2])}:.5." for x, y in song[44:52]),
            44,
            level=lev,
        )
    porch("piano", 44, 52, 0.4)
    p(
        "clarinet",
        legato("ppp < d4:2 | pp g4~ | > g4 | f#4:1.7 r:.3 | ppp < g4:2 | pp d4 | > g4:1 f#4 | d4:1.7 r:.3"),
        44,
    )

    # 52-67: nobody is left sitting
    porch("piano", 52, 68, 0.48, "mp")
    porch("guitar", 52, 68, 0.46, "mp")
    foot("basses_pizz", 52, 68, 0.46, "mp")
    foot("bassoon", 60, 68, 0.42, "mp")
    roll(52, 68, 0.36)
    door(52, "p", True)
    door(60, "mp", True)
    p("horn", legato("pp < c4:2~ | p c4 | > b3 | a3 | < d4~ | d4~ | > d4:1 c4 | b3:1.8 r:.2"), 60)
    s.beat("clap", ".x", 52, 16, level=0.16)
    s.beat("tambourine", "oxox", 60, 8, level=0.2)
    s.beat("bass_drum", "x.", 60, 8, level=0.16)

    # 68-71: and good night
    roll(68, 70, 0.36)
    porch("guitar", 68, 70, 0.48)
    p("violins", "r:1 p < (d5:.25 e5 f#5 g5 | > b5:.9) r:1.1", 68)
    p("bassoon", "r:2 | r:1 p d3:.5. f#3. | g3:.5. r:1.5", 68, level=0.42)
    for inst, one, two in (("piano", "[d3 f#3 a3 c4]", "[g2 d3 g3 b3]"), ("guitar", "[d3 a3 c4 f#4]", "[g2 d3 g3 b3 d4]"), ("violas_pizz", "[f#3 c4]", "[g3 b3 d4]"), ("basses_pizz", "d2", "g2")):  # fmt: skip
        p(inst, f"mp {one}:.5. r {one}. {one}. | {two}:1. r:1", 70, level=0.5)

    s.trim |= {"bassoon_short": -9, "violins": -5, "violas": -3, "cellos": -3, "bassoon": -5, "clarinet": -6, "horn": -5, "basses_pizz": -4, "guitar": -8, "strumstick": -4}  # fmt: skip
    s.dynamics([(0, 1), (11, 1), (12, 0.88), (19, 0.85), (20, 0.78), (27, 0.78), (28, 0.68), (35, 0.68), (36, 0.95), (43, 0.95), (44, 0.8), (51, 0.8), (52, 0.62), (59, 0.62), (60, 0.56), (67, 0.56), (68, 0.85), (71, 0.8)])  # fmt: skip
