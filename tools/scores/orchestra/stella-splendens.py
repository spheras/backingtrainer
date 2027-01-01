"""Stella splendens: whoever had walked to Montserrat spent the night in the church, awake, and when one is young and awake one dances. The monks, who knew that it could not be helped, wrote decent songs for them in a red book, and how to dance this one: in a ring.

Who plays, and why. Frame drum and bassoon: the feet that have come all the way, and the mountain, one note underneath. Harp: the candles. Plucked strings: the ring, when it closes. Bell: the one of the abbey, far up.
Oboe: the shawm, that goes with any dance in a square. Violins, violas, cellos and horns: the dawn behind the rocks. Tambourine: somebody from the south."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -20
ROUND = (56, 4)
WHY = "The book that keeps it says that it is danced in a ring, and there are verses for the whole night. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": (
            "e3 | g2 | e3 | d3 | c3 | d3 e3 | g2 d3 | d3 e3 | d3",
            "e3 | e3 | a2 | b2 | a2 | g2 | d3 | e3",
        ),
        "violas": (
            "g3 | b3 | g3 | a3 | g3 | a3 g3 | b3 a3 | a3 g3 | a3",
            "g3 | g3 | a3 | f#3 | a3 | b3 | a3 | g3",
        ),
        "violins": (
            "b3 | d4 | b3 | d4 | e4 | d4 b3 | d4 | d4 b3 | d4",
            "b3 | b3 | c#4 | d4 | c#4 | d4 | d4 | b3",
        ),
    }
    end = {"cellos": "d3 | e3", "violas": "a3 | g3", "violins": "d4 | b3"}

    def first(inst):
        return lines[inst][0]

    def second(inst):
        return " | ".join(lines[inst][0].split(" | ")[:7]) + " | " + end[inst]

    # 0-3: the mountain
    hold("bassoon", 0, "e2 | e2 | e2 | e2", level=0.4)
    s.beat("frame_drum", "o.oo", 0, 22, level=0.18)
    p("bells", "p e5:2 | r:2 | r:2 | r:2", 0, level=0.13)

    # 4-21: awake
    hold("bassoon", 4, "e3 | d3 | e3 | d3 | c3 | d3 e3 | g2 d3 | d3 e3 | d3", level=0.34)
    feet("harp", 4, 22, 0.42)
    off("harp", 4, 22, 0.36)
    hold("cellos", 13, second("cellos"))
    hold("violas", 13, second("violas"))

    # 22-37: the ring closes
    feet("cellos_pizz", 22, 38, 0.44)
    off("violas_pizz", 22, 38, 0.38)
    feet("basses_pizz", 22, 38, 0.38)
    off("harp", 22, 38, 0.28)
    hold("violins", 30, lines["violins"][1])
    hold("bassoon", 30, lines["cellos"][1], level=0.3)
    s.beat("frame_drum", "o.oo", 22, 16, level=0.18)
    s.beat("tambourine", "..o.", 22, 16, level=0.1)

    # 38-55: the whole church, and the bell for the last time: it needs longer to die than the ending lasts
    p("bells", "p e5:2 | r:2 | r:2 | r:2", 38, level=0.13)
    feet("piano", 38, 55, 0.46, "mp")
    off("piano", 38, 55, 0.36, "mp")
    feet("basses_pizz", 38, 55, 0.44, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 38, first(inst), "pp", "mp")
        hold(inst, 47, second(inst), "pp", "mp")
    hold("oboe", 38, first("violins").replace("b3", "e4"), "pp", "p", 0.26)
    hold("oboe", 47, second("violins").replace("b3", "e4"), "pp", "p", 0.26)
    hold("horn", 47, second("violas"), "pp", "p")
    p("piano", "mp [e2 b2 e3 g3]!:2", 55, level=0.44)
    s.beat("frame_drum", "x.oo", 38, 17, level=0.2)
    s.beat("tambourine", "..o.", 38, 17, level=0.12)

    # 56-59: and it gets light
    hold("bassoon", 56, "e2 | e2 | e2 | e2", level=0.36)
    s.beat("frame_drum", "o.oo", 56, 3, level=0.12)
    p("harp", "p [e3 b3 e4]!:2 | r:2 | r:2 | pp [e3 b3 e4]!:1.7 r:.3", 56, level=0.38)

    s.trim |= {"harp": -4, "bells": -8, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "oboe": -7, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (12, 1.05), (13, 0.95), (21, 0.95), (22, 0.98), (37, 0.92), (38, 0.62), (55, 0.62), (56, 1.1), (59, 1.1)])  # fmt: skip
