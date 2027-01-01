"""The horses’ branle: a canon of the church, who was nearly seventy, wrote down how it is danced: the young men and the girls face each other, and the foot strikes the ground as a horse does when the master is late. He did not say that it is not proper; he said how it is counted.

Who plays, and why. Claves and small frame drum: the hooves, in the second part, and there only. Short bassoon: the big horse of the mill. Plucked strings: the trot. Guitar: the lute of the canon.
Oboe: the mare that answers. Violins, violas and cellos: the meadow. Piano, horns and double basses: when somebody leaves the gate open."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (36, 4)
WHY = "A branle is danced in a chain, until the last couple is out of breath. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | c3 a2 | g2 | c3 g2 | g2 | c3 a2 | g2 d3 | g2",
            "b3 | g3 a3 | b3 | g3 b3 | b3 | g3 a3 | b3 a3 | b3",
            "d4 | e4 | d4 | c4 d4 | d4 | e4 | d4 | d4",
        ),
        "b": (
            "g2 a2 | c3 g2 | f2 | a2 | g2 a2 | c3 g2 | a2 f2 | g2",
            "b3 a3 | g3 b3 | a3 | a3 | b3 a3 | g3 b3 | a3 | b3",
            "d4 c4 | e4 d4 | c4 | c4 | d4 c4 | e4 d4 | c4 | d4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    def hooves(a, level):
        """Two strokes and a silence, where the feet paw the ground"""
        s.beat("claves", "o.o.....", a, 8, level=level)
        s.beat("frame_drum_small", "....o.o.", a, 8, level=level * 1.5)

    # 0-3: the lute of the canon
    p(
        "guitar",
        "p [g2 d3 g3 b3]!:2 [g3 b3 d4]:1. r | [c3 g3 c4 e4]!:2 [g3 c4 e4]:1. r | [g2 d3 g3 b3]!:2 [g3 b3 d4]:1. r | > [d3 a3 c4 f#4]!:2.5 r:1.5",
        0,
        level=0.44,
    )
    s.beat("claves", "o.o.....", 3, 1, level=0.08)

    # 4-11: face to face
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)
    feet("bassoon_short", 8, 12, 0.34)

    # 12-19: the trot
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    strings(12, "a", ("violins",))
    s.beat("frame_drum", "o...o...", 12, 8, level=0.15)
    p("oboe", "r:2 p (b4:.5 d5 > b4:.7) r:.3", 19, level=0.22)

    # 20-27: they paw the ground
    hooves(20, 0.1)
    feet("bassoon_short", 20, 28, 0.38)
    off("violas_pizz", 20, 28, 0.38)
    off("guitar", 20, 28, 0.32)
    feet("basses_pizz", 20, 28, 0.38)
    strings(20, "b", ("violas",))

    # 28-35: somebody has left the gate open
    hooves(28, 0.12)
    feet("piano", 28, 35, 0.48, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    strings(28, "b", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 28, parts["b"][1], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 35, level=0.46)
    s.beat("frame_drum", "x...o...", 28, 7, level=0.18)

    # 36-39: already in the next meadow
    s.beat("claves", "o.o.....", 36, 3, level=0.06)
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:2 [g3 c4 e4]:1. r | [g2 d3 g3 b3]!:2 [g3 b3 d4]:1. r | > [d3 a3 c4 f#4]!:2.5 r:1.5 | pp [g2 d3 g3 b3]!:3 r:1",
        36,
        level=0.42,
    )
    p("bassoon_short", "p c3:1. r g2. r | g2. r d3. r | r:4 | r:4", 36, level=0.32)

    s.trim |= {"guitar": -10, "oboe": -7, "bassoon_short": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.92), (19, 0.92), (20, 0.94), (27, 0.94), (28, 0.62), (35, 0.62), (36, 1.1), (39, 1.1)])  # fmt: skip
