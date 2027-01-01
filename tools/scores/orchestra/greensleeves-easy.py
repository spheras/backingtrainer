"""Greensleeves, the easy one: she has left him, after all that he has given her, and he goes over the list: the handkerchiefs, the jewels, the gown of green silk. He is not as angry as he says. Nobody who is really angry rocks like this.

Who plays, and why. Guitar: the lute under the window. Plucked strings: the list, one thing after another. Cellos and violas: the night. Oboe: the window, when it is opened a little. Harp: silk.
Violins and horn: what he does not say. Piano and double basses: the refrain, when he forgets that he was angry. Triangle: one of the jewels."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -20
ROUND = (36, 4)
WHY = "It was printed with eighteen verses. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
    "E": ("e3", "b2", "[g#3 b3 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "a2 | g2 | a2 | e3 | a2 | g2 | a2 e3 | a2",
            "a3 | b3 | a3 | g#3 | a3 | b3 | a3 g#3 | a3",
            "e4 | d4 | c4 | b3 | e4 | d4 | c4 b3 | c4",
        ),
        "b": (
            "c3 | g2 | a2 | e3 | c3 | g2 | a2 e3 | a2",
            "g3 | b3 | a3 | g#3 | g3 | b3 | a3 g#3 | a3",
            "e4 | d4 | c4 | b3 | e4 | d4 | c4 b3 | c4",
        ),
    }

    # 0-3: under the window
    p(
        "guitar",
        "p a2:.5 e3 a3 c4 a3 e3 | d3 a3 d4 f4 d4 a3 | a2 e3 a3 c4 a3 e3 | > [e3 b3 d4 g#4]!:2.5 r:.5",
        0,
        level=0.46,
    )

    # 4-11: a lute
    wave("guitar", 4, 12, 0.44)
    hold("cellos", 8, " | ".join(parts["a"][0].split(" | ")[4:]))

    # 12-19: the list
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    off("guitar", 12, 20, 0.3)
    feet("basses_pizz", 12, 20, 0.34)
    p("oboe", "r:3 | r:3 | r:3 | r:1.5 p (b4:.5 c5 > d5:.4) r:.1", 12, level=0.2)
    s.beat("triangle", "o.....", 16, 4, level=0.09)

    # 20-27: silk
    wave("harp", 20, 28, 0.4)
    hold("violas", 20, parts["a"][1])
    hold("cellos", 20, parts["a"][0])
    feet("basses_pizz", 20, 28, 0.34)

    # 28-35: what he does not say
    feet("piano", 28, 35, 0.46, "mp")
    off("piano", 28, 35, 0.36, "mp")
    wave("harp", 28, 35, 0.3)
    feet("basses_pizz", 28, 35, 0.44, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 28, parts["b"][("cellos", "violas", "violins").index(inst)], "pp", "mp")
    hold("horn", 28, parts["b"][1], "pp", "p")
    p("piano", "mp [a2 e3 a3 c4]!:2.5 r:.5", 35, level=0.44)
    s.beat("triangle", "o.....", 28, 7, level=0.1)

    # 36-39: the window is closed
    p(
        "guitar",
        "p d3:.5 a3 d4 f4 d4 a3 | a2 e3 a3 c4 a3 e3 | > [e3 b3 d4 g#4]!:2.5 r:.5 | pp [a2 e3 a3 c4]!:2.6 r:.4",
        36,
        level=0.42,
    )
    hold("cellos", 36, "d3 | c3 | b2 | a2")

    s.trim |= {"guitar": -10, "harp": -4, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.98), (19, 0.96), (20, 0.9), (27, 0.9), (28, 0.66), (35, 0.66), (36, 1.05), (39, 1.05)])  # fmt: skip
