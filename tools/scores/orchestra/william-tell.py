"""The gallop of William Tell: somebody brings a piece of news on horseback. First it is only hooves behind a hill, then the horses are here, then they are lost
from sight for a moment, and everybody goes by. What the band says of its own is the call that sends them off, on one note: ta-ka-ta, ta-ka-ta, ta.

Who plays, and why. They are those of Rossini. Trumpets and horns: the call; in the overture they begin alone, and the strings start to run only after them. Plucked
strings, and then short ones: the hooves, one below and one above. Bassoon and cellos: one long line under so many quick notes, so that the ear has the
ground to rest on. Clarinet: the dark part in the middle. Timpani, trombone, snare, cymbal and bass drum: those who go by at the end."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -21
ROUND = (37, 4)
WHY = "It is the refrain of the gallop, that comes back again and again in the overture. The two bars after the last note are for the last time only."
CODA = "ours"

G, GB, GD = ("g2", "[g3 b3 d4]"), ("b2", "[g3 b3 d4]"), ("d3", "[g3 b3 d4]")
D7, DA, DF = ("d3", "[f#3 c4 d4]"), ("a2", "[f#3 c4 d4]"), ("f#2", "[f#3 c4 d4]")
E, EB = ("e2", "[g3 b3 e4]"), ("b2", "[g3 b3 e4]")
RIDE = [(G, GB), (G, D7), (G, GB), (DA, G)]
DARK = [(E, EB), (E, EB), (E, EB)]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if chord[1:3] in ("g3", "f#") else chord

    def hooves(line, at, low, high, level, dyn="p"):
        for inst in low:
            p(
                inst,
                f"{dyn} " + bars(" ".join(f"{h[0]}:.5. r {h[0]}. r" for h in b) for b in line),
                at,
                level=level,
            )
        for inst in high:
            f = above if "violins" in inst else str
            p(inst, f"{dyn} " + bars(" ".join(f"r:.5 {f(h[1])}. r {f(h[1])}." for h in b) for b in line), at, level=level * 0.72)  # fmt: skip

    def turn(at, low, high, level, dyn="p"):
        """The bar that leads back: E minor, A7, D"""
        for inst in low:
            p(inst, f"{dyn} e2:.5. r a2. r d3. r d2. r", at, level=level)
        for inst in high:
            a, b, c = (
                ("[b3 e4]", "[c#4 e4]", "[a3 d4]")
                if "violins" in inst
                else ("[g3 b3]", "[g3 a3]", "[f#3 a3]")
            )
            p(inst, f"{dyn} r:.5 {a}. r {b}. r {c}. r {c}.", at, level=level * 0.72)

    # 0-3: the call, and the answer of the other valley
    p("trumpet_short", "mf d4:.5. d4:.25. d4. d4:.5. d4:.25. d4. d4:1. r | r:4 | r | r", 0, level=0.6)
    p("horn_short", "r:4 | mp d4:.5. d4:.25. d4. d4:.5. d4:.25. d4. [b3 d4]:1. r | r:4 | r", 0, level=0.56)
    p("timpani", "r:3 mp g2:1 | r:4 | r | p < d3:.5 r d3 r d3 d3 d3:1", 0, level=0.4)
    hooves([(G, G), (DA, D7)], 2, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.46)

    # 4-11: behind the hill
    hooves(RIDE, 4, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.48)
    hooves(RIDE, 8, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5)
    p("bassoon", legato("ppp < g2:2 b2 | p d3 c3 | < b2 g3 | > f#3 g3:1 r"), 8)

    # 12-15: a cloud goes over the road
    hooves(DARK, 12, ("cellos_pizz", "basses_pizz"), ("violas_pizz",), 0.46)
    turn(15, ("cellos_pizz", "basses_pizz"), ("violas_pizz",), 0.46)
    p("clarinet", legato("ppp < g4:2 e4 | > g4 e4 | < g4 b4 | > g4:1 e4 f#4:1.5 r:.5"), 12)
    p("horn", "ppp < e4:4~ | e4:4~ | pp > e4:3.8 r:.2 | ppp < e4:2 d4:1.9 r:.1", 12)

    # 16-19: here they are
    hooves(RIDE, 16, ("cellos_short", "basses_pizz"), ("violas_short", "violins_short"), 0.46)
    s.beat("snare_tap", "o.ooo.oo", 16, 4, level=0.24)

    def everybody(at, level):
        hooves(RIDE, at, ("cellos_short", "basses_short", "bassoon_short"), ("violins_short", "violas_short", "horn_short"), level, "mf")  # fmt: skip
        p("trombone", legato("p < b2:2 d3 | > g3 f#3 | < g3 d3 | > c3 b2:1.8 r:.2"), at)
        p("timpani", "mp g2:1 r g2 r | g2 r d3 r | g2 r g2 g2:.5 g2 | d3:1 r g2 r", at, level=0.42)
        s.beat("snare", "o.ooo.oo", at, 4, level=0.9)
        s.beat("bass_drum", "x...x...", at, 4, level=0.22)
        s.beat("crash", "x.......", at, 1, level=0.2)

    # 20-23: and they go by
    everybody(20, 0.56)

    # 24-27: lost from sight
    hooves(RIDE, 24, ("basses_pizz",), ("violas_pizz",), 0.48)
    s.beat("triangle", "..o...o.", 24, 4, level=0.22)
    p("cellos", legato("pp < b2:2 d3 | > g3 f#3 | < g3 d3 | > c3 b2:1.8 r:.2"), 24)

    # 28-31: the cloud, and something that comes under it
    hooves(DARK, 28, ("cellos_short", "basses_pizz"), ("violas_short",), 0.48)
    turn(31, ("cellos_short", "basses_short"), ("violas_short", "violins_short"), 0.54, "mp")
    p("violins", legato("ppp < e4:4 | pp g4 | < b4:2 g4 | mp > e5:1 c#5 d5:1.8 r:.2"), 28)
    p("horn", "ppp < e4:4~ | e4:4~ | pp > e4:3.8 r:.2 | pp < e4:2 d4:1.9 r:.1", 28)
    p("timpani_roll", "ppp < d3:1.9 r:.1", 31.5)
    s.beat("snare_tap", "o...o.oo", 28, 3, level=0.24)

    # 32-36: everybody, and the news
    everybody(32, 0.6)
    p("violins", "r:2 mp < (g4:.25 a4 b4 c5 d5 e5 f#5:.5)", 35)
    for inst, chord in (("violins_short", "[b3 d4]"), ("violas_short", "[g3 b3]"), ("cellos_short", "g2"), ("basses_short", "g2"), ("bassoon_short", "g2")):  # fmt: skip
        p(inst, f"mf {chord}:.5. r {chord}. {chord}:.25. {chord}. {chord}:.5. r {chord}. r", 36, level=0.52)
    p("trumpet_short", "mp r:2 d4:.5. d4:.25. d4. d4:.5. r", 36, level=0.5)

    # 37-38: the call for the last time
    p("trumpet_short", "mf d4:.5. d4:.25. d4. d4:.5. d4:.25. d4. g4:1. r | [d4 g4]:1. r:3", 37, level=0.54)
    p("horn_short", "mf [b3 d4]:.5. [b3 d4]:.25. [b3 d4]. [b3 d4]:.5. [b3 d4]:.25. [b3 d4]. [b3 d4]:1. r | [b3 d4]:1. r:3", 37, level=0.54)  # fmt: skip
    for inst, chord in (("violins_short", "[b4 d5 g5]"), ("violas_short", "[g3 b3 d4]"), ("cellos_short", "[g2 d3]"), ("basses_short", "g2"), ("bassoon_short", "g2"), ("trombone_short", "[b2 d3]")):  # fmt: skip
        p(inst, f"mf r:2 {chord}:1. r | {chord}:1. r:3", 37, level=0.58)
    p("timpani", "mp g2:1 g2:.5 g2 g2:1 d3:.5 d3 | mf g2:1 r:3", 37, level=0.46)
    s.beat("crash", "x.......", 38, 1, level=0.18)

    s.trim |= {
        "trumpet_short": -6,
        "trombone": -6,
        "trombone_short": -5,
        "horn": -4,
        "horn_short": -4,
        "bassoon": -4,
        "bassoon_short": -7,
        "violins": -8,
        "violins_short": -5,
        "clarinet": -5,
        "cellos": -2,
        "cellos_short": -2,
        "basses_pizz": -3,
    }
    s.dynamics([(0, 0.7), (4, 0.95), (19, 0.9), (20, 0.6), (23.9, 0.55), (24, 0.95), (28, 0.92), (31, 0.8), (32, 0.56), (36, 0.55), (38, 0.6)])  # fmt: skip
