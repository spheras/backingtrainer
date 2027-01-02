"""Tenpenny Bit: an old coin, worn so thin that the king has no nose left. It has paid for bread, for a horse, for silence and for this tune, and it still goes from hand to hand under the table.

Who plays, and why. Plucked cellos and violas: fingers that count. Harpsichord: the coin, on the wood. Bassoon, with long notes: the drone of a bag of wind that somebody forgot in a corner. Guitar: the hand that pays.
Violins: those who get up to dance with what is left. Clarinet: the landlord. Frame drum: the table. Horns, piano and plucked basses: the last round."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -20
ROUND = (68, 4)
WHY = "A jig is played for as long as there are people dancing, and each half leads to the other. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G/B": ("b2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    a = {
        "cellos": "a2 | g2 | a2 | g2 | a2 | g2 | a2 b2 | a2",
        "violas": "c4 | b3 | c4 | b3 | c4 | b3 | c4 b3 | c4",
        "violins": "e4 | d4 | e4 | d4 | e4 | d4 | e4 d4 | e4",
    }
    b = {
        "cellos": "a2 | g2 | a2 | g2 | a2 | g2 | c3 b2 | a2",
        "violas": "c4 | b3 | c4 | b3 | c4 | b3 | g3 b3 | c4",
        "violins": "e4 | g4 | e4 | g4 | e4 | g4 | e4 d4 | e4",
    }

    def strings(at, x, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, at, x[inst], soft, loud)

    # 0-3: the coin on the wood
    feet("harpsichord", 0, 3, 0.42)
    off("harpsichord", 0, 3, 0.34)
    p("harpsichord", "> [e3 g#3 b3 d4]!:1.5 r:1.5", 3, level=0.42)

    # 4-19: fingers that count
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    hold("bassoon", 12, a["cellos"].replace("a2", "a3").replace("g2", "g3").replace("b2", "b3"), level=0.28)

    # 20-35: the hand that pays
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 28, 36, 0.4)
    strings(28, b, ("violas", "cellos"))
    s.beat("frame_drum", "x....o", 20, 16, level=0.16)

    # 36-51: what is left
    feet("harpsichord", 36, 52, 0.4)
    off("harpsichord", 36, 52, 0.32)
    feet("basses_pizz", 36, 52, 0.4)
    strings(36, a, ("violins",))
    strings(44, a, ("violins", "violas", "cellos"))
    p("clarinet", "r:3 | r:3 | r:3 | pp < (b4:1 g4:.5 > d4:1) r:.5", 36, level=0.24)
    s.beat("frame_drum", "x..x.o", 36, 16, level=0.16)

    # 52-67: the last round
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    strings(52, b, ("violins", "violas", "cellos"), "pp", "mp")
    strings(60, b, ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 60, b["violas"], "pp", "p")
    s.beat("frame_drum", "x.ox.o", 52, 16, level=0.2)
    s.beat("tambourine", "..o..o", 60, 8, level=0.12)
    p("piano", "mp [a2 e3 a3 c4]!:2.5 r:.5", 67, level=0.48)

    # 68-71: it is still going round under the table
    p("harpsichord", "p a2:1. r:.5 e3:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > a2:1. r:.5 e3:1. r:.5 | pp [a2 e3 a3 c4]!:2.5 r:.5", 68, level=0.4)  # fmt: skip
    s.beat("frame_drum", "x....o", 68, 3, level=0.14)

    s.trim |= {"harpsichord": -8, "guitar": -10, "bassoon": -5, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 1.02), (19, 1), (20, 1), (27, 0.96), (28, 0.9), (35, 0.88), (36, 0.92), (51, 0.82), (52, 0.66), (67, 0.62), (68, 1.1), (71, 1.1)])  # fmt: skip
