"""Arroyo claro, fuente serena: somebody asks the stream who washes your handkerchief, and the stream answers that it was a mountain girl, in running water. The water is there
from the first bar to the last: thin at the spring, with stones halfway, and wide at the end.

Who plays, and why. Harp: the spring. Guitar: who asks. Kalimba and triangle: drops. Plucked strings: the stones she steps on. Piano: the stream when it is no longer thin.
Oboe: the mountain girl, who never answers with the same words. Violins, violas and cellos: the light on the water. Double basses, plucked: how deep it is."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -21.0
ROUND = (52, 4)
WHY = "It is a song of questions and answers, and water does not stop. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "f#3 a3 d4", "d3:.25 a3 d4 f#4 a4 f#4 d4 a3"),
    "G": ("g2", "d3", "g3 b3 d4", "g2:.25 d3 g3 b3 d4 b3 g3 d3"),
    "A7": ("a2", "e3", "g3 a3 c#4", "a2:.25 e3 g3 c#4 e4 c#4 g3 e3"),
}
HALF = {"DG": "d3:.25 a3 d4 f#4 g3 b3 d4 b3", "DBm": "d3:.25 a3 d4 f#4 b2 f#3 b3 d4"}
ONE = ("DG", "D", "DG", "D", "DBm", "G", "A7", "D")
FEET = {"DG": ("d3", "g2"), "DBm": ("d3", "b2")}
CHORDS = {"DG": ("f#3 a3 d4", "g3 b3 d4"), "DBm": ("f#3 a3 d4", "f#3 b3 d4")}


def write(s, _):
    p = s.play
    bars = " | ".join

    def water(inst, a, level, n=8, dyn="p"):
        p(inst, f"{dyn} " + bars(HALF.get(c) or V[c][3] for c in ONE[:n]), a, level=level)

    def feet(inst, a, level, dyn="p"):
        def f(n):
            return "d2" if "basses" in inst and n == "d3" else n

        both = [FEET.get(c) or V[c][:2] for c in ONE]
        p(inst, f"{dyn} " + bars(f"{f(x)}:.75. r:.25 {f(y)}:.75. r:.25" for x, y in both), a, level=level)

    def steps(inst, a, level, dyn="p", quick=False):
        both = [CHORDS.get(c) or (V[c][2],) * 2 for c in ONE]
        one = "r:.25 [{0}]. r [{0}]." if quick else "r:.5 [{0}]:.25. r"
        p(inst, f"{dyn} " + bars(one.format(x) + " " + one.format(y) for x, y in both), a, level=level)

    # 0-3: the spring
    p("harp", "p d4:.5 a4 d5:1 | g3:.25 b3 d4 g4 b4:1 | d3:.25 a3 d4 f#4 a4 f#4 d4 a3 | > [a2 e3 g3 c#4]!:1.5 r:.5", 0, level=0.48)  # fmt: skip

    # 4-11: who asks
    water("harp", 4, 0.42)
    p(
        "cellos",
        legato("ppp < d3:2~ | pp d3 | d3~ | > d3:1.6 r:.4 | ppp < f#3:1 b3 | pp g3:2 | > e3 | d3:1.6 r:.4"),
        4,
    )

    # 12-19: the guitar repeats it
    feet("guitar", 12, 0.46)
    steps("guitar", 12, 0.36)
    p(
        "kalimba",
        "r:1 p d5:.5 b4 | r:2 | r:1 p d5:.5 b4 | r:2 | r:2 | r:2 | r:2 | r:1 p a4:.5 d5",
        12,
        level=0.3,
    )
    p("violas", legato("ppp < a3:1 b3 | pp a3:1.6 r:.4 | ppp < a3:1 b3 | pp a3:1.6 r:.4 | ppp < f#3:2 | pp g3:2 | > g3 | f#3:1.6 r:.4"), 12)  # fmt: skip

    # 20-27: the stones
    feet("cellos_pizz", 20, 0.44)
    feet("basses_pizz", 20, 0.38)
    steps("violas_pizz", 20, 0.38)
    steps("guitar", 20, 0.36, quick=True)
    p(
        "oboe",
        "p < (f#4:1 g4 | > f#4:1.4) r:.6 | p < (f#4:1 g4 | > f#4:1.4) r:.6 | r:2 | r:2 | r:2 | r:2",
        20,
        level=0.34,
    )

    # 28-35: the mountain girl
    water("harp", 28, 0.38)
    feet("basses_pizz", 28, 0.4)
    p("oboe", "r:2 | r:1.5 p (d4:.25 e4) | (f#4:1 > g4 | f#4:1.4) r:.6 | p < (f#4:1 d4 | > d4:1.4) r:.6 | p < (c#4:1 g4 | > f#4:1.4) r:.6", 28, level=0.34)  # fmt: skip
    p("violas", legato("ppp < a3:1 b3 | pp a3:1.6 r:.4 | ppp < a3:1 b3 | pp a3:1.6 r:.4 | ppp < a3:1 b3 | pp b3:2 | > c#4 | a3:1.6 r:.4"), 28)  # fmt: skip
    p("cellos", legato("ppp < f#3:1 g3 | pp f#3:1.6 r:.4 | ppp < f#3:1 g3 | pp d3:1.6 r:.4 | ppp < d3:1 f#3 | pp d3:2 | > e3 | d3:1.6 r:.4"), 28)  # fmt: skip

    # 36-51: wide
    for a, level, dyn in ((36, 0.46, "p"), (44, 0.5, "mp")):
        water("piano", a, level, 8 if a == 36 else 7, dyn)
        feet("basses_pizz", a, 0.42, dyn)
    p("harp", "mp [d3 a3 d4 f#4]!:2", 51, level=0.44)
    p("piano", "mp d3:.25 a3 d4 f#4 a4:1", 51, level=0.46)
    steps("violas_pizz", 36, 0.34)
    p("violins", legato("pp < f#4:1 g4 | p > f#4:1.6 r:.4 | pp < f#4:1 g4 | p > f#4:1.6 r:.4 | pp < f#4:2 | p g4:2 | > e4 | f#4:1.6 r:.4 | pp < f#4:1 g4 | p > f#4:1.6 r:.4 | pp < a4:1 g4 | p > f#4:1.6 r:.4 | p < a4:1 b4 | mp g4:2 | > e4 | d4:1.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("p < d4:2 | mp > d4:1.6 r:.4 | p < d4:1 b3 | mp > a3:1.6 r:.4 | p < d4:2 | mp d4:2 | > c#4 | a3:1.6 r:.4"), 44)  # fmt: skip
    p("cellos", legato("pp < d3:1 g3 | p > d3:1.6 r:.4 | pp < d3:1 g3 | p > d3:1.6 r:.4 | pp < f#3:1 b2 | p d3:2 | > e3 | d3:1.6 r:.4 | p < d3:1 g3 | mp > f#3:1.6 r:.4 | p < d3:1 g3 | mp > f#3:1.6 r:.4 | p < f#3:2 | mp g3:2 | > a2 | d3:1.6 r:.4"), 36)  # fmt: skip
    s.beat("triangle", "..o.", 44, 7, level=0.16)

    # 52-55: and the spring, that was always there
    p("harp", "p g2:.25 d3 g3 b3 d4 b3 g3 d3 | d3 a3 d4 f#4 a4 f#4 d4 a3 | > a2 e3 g3 c#4 e4:1 | pp [d3 a3 d4 f#4 a4]!:2", 52, level=0.44)  # fmt: skip
    p("cellos", legato("ppp < g3:2 | f#3 | > e3 | d3:1.6 r:.4"), 52)
    p("kalimba", "r:1 p d5:.5 b4 | r:1 a4:.5 d5 | r:2 | r:1 p f#5:.5 d5", 52, level=0.28)

    s.trim |= {"harp": -3, "guitar": -12, "kalimba": -6, "oboe": -8, "violins": -3, "violas": 0, "cellos": 2, "basses_pizz": -4, "cellos_pizz": -2}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1.05), (12, 0.9), (19, 0.85), (20, 0.62), (27, 0.62), (28, 0.95), (35, 0.9), (36, 0.72), (43, 0.72), (44, 0.62), (51, 0.55), (52, 1), (55, 1)])  # fmt: skip
