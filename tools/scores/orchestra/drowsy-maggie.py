"""Drowsy Maggie: nobody knows who Maggie was. She fell asleep by the fire while the others were dancing, and somebody wrote a tune about it so quick that she woke up. In the second half she has already got up, and nobody can catch her.

Who plays, and why. Guitar: the fire. Cellos, one note held: she sleeps. Plucked violas and basses: those who walk past on tiptoe. Marimba: the pots on the shelf, that tremble. Violins: when the key opens, the door opens.
Frame drum: the floor. Clarinet: a yawn. Horns and piano: everybody, and Maggie in front."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -20
ROUND = (68, 4)
WHY = "It was made to go round: its last bar falls into the first one. The last note, where it comes to rest, and the four bars after it are of this arrangement and for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 b3]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    a = {
        "cellos": "e3 | e3 d3 | e3 | e3 d3 | e3 | e3 d3 | e3 | e3 d3",
        "violas": "g3 | g3 f#3 | g3 | g3 f#3 | g3 | g3 f#3 | g3 | g3 f#3",
        "violins": "b3 | b3 a3 | b3 | b3 a3 | b3 | b3 a3 | b3 | b3 a3",
    }
    b = {
        "cellos": "d3 a2 | d3 a2 | d3 a2 | g2 d3 | d3 a2 | d3 a2 | d3 | g2 d3",
        "violas": "a3 g3 | a3 g3 | a3 | b3 a3 | a3 g3 | a3 g3 | a3 | b3 a3",
        "violins": "f#4 e4 | f#4 e4 | f#4 e4 | d4 | f#4 e4 | f#4 e4 | f#4 | d4",
    }

    def strings(at, x, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, at, x[inst], soft, loud)

    # 0-3: by the fire
    feet("guitar", 0, 3, 0.44)
    off("guitar", 0, 3, 0.38)
    p("guitar", "> [b2 f#3 a3 d#4]!:2.5 r:1.5", 3, level=0.44)
    hold("cellos", 0, "e3 | e3 | e3 | b2")

    # 4-11: on tiptoe
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | pp < (g4:3 > e4:.6) r:.4", 4, level=0.2)

    # 12-19: the door opens
    feet("guitar", 12, 20, 0.42)
    off("guitar", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.4)
    strings(12, b, ("violins",))

    # 20-35: the pots on the shelf
    feet("cellos_pizz", 20, 36, 0.42)
    off("marimba", 20, 36, 0.3)
    strings(20, a, ("violas",))
    feet("basses_pizz", 28, 36, 0.4)
    strings(28, b, ("violins", "violas"))
    s.beat("frame_drum", "x...x.o.", 20, 16, level=0.16)

    # 36-51: she has got up
    feet("guitar", 36, 52, 0.42)
    off("guitar", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.42)
    strings(36, a, ("violins", "violas", "cellos"))
    strings(44, b, ("violins", "violas", "cellos"), "pp", "p")
    s.beat("frame_drum", "x.o.x.oo", 36, 16, level=0.18)

    # 52-68: nobody can catch her
    feet("piano", 52, 68, 0.48, "mp")
    off("piano", 52, 68, 0.38, "mp")
    feet("basses_pizz", 52, 68, 0.46, "mp")
    strings(52, a, ("violins", "violas", "cellos"), "pp", "mp")
    strings(60, b, ("violins", "violas", "cellos"), "p", "mf")
    hold("horn", 60, b["violas"], "pp", "p")
    s.beat("frame_drum", "x.oox.oo", 52, 16, level=0.2)
    s.beat("tambourine", "..o...o.", 60, 8, level=0.12)
    p("piano", "mf [e2 b2 e3 g3]!:3 r:1", 68, level=0.5)
    p("violins", "mp [b3 e4]:3 r:1", 68)

    # 69-72: and back to sleep
    p("guitar", "p e3:1. [g3 b3 e4]:.5. r b2:1. [g3 b3 e4]:.5. r | a2:1. [a3 c4 e4]:.5. r e3:1. [a3 c4 e4]:.5. r | > b2:1. [f#3 a3 b3]:.5. r f#3:1. [f#3 a3 b3]:.5. r | pp [e3 b3 e4]!:3.5 r:.5", 69, level=0.42)  # fmt: skip
    p("clarinet", "r:4 | r:4 | r:4 | pp < (g4:2 > e4:1) r:1", 69, level=0.18)

    s.trim |= {"guitar": -10, "marimba": -5, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 1), (19, 0.98), (20, 1.02), (27, 1), (28, 0.92), (35, 0.9), (36, 0.86), (51, 0.8), (52, 0.68), (59, 0.66), (60, 0.62), (67, 0.62), (68, 0.46), (69, 1.1), (72, 1.1)])  # fmt: skip
