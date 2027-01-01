"""Let us sing together: whoever has come on foot as far as the mountain is as tired as can be, and dances. It goes in threes and very small, as children skip, and the monk who copied it put beside it a little drawing so that nobody should go wrong in the turn.

Who plays, and why. Small frame drum: the heels of the children. Guitar: a pilgrim from the plain. Bassoon and cellos: the mountain, that gives always the same two notes. Plucked strings: the turn.
Oboe: the shawm of the town. Violas, violins and horns: the valley, when the mist goes up. Bell: the abbey. Piano and double basses: the whole ring. Tambourine: a girl from the coast."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -19.5
ROUND = (84, 4)
WHY = (
    "The book says that it is danced in a ring. The four bars after the last note are for the last time only."
)
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | f2 | g2 | f2 | g2 | f2 | g2 | g2",
            "bb3 | a3 | bb3 | a3 | bb3 | a3 | bb3 | g3",
            "d4 | c4 | d4 | c4 | d4 | c4 | d4 | d4",
        ),
        "b": (
            "g2 | g2 | f2 | g2 | f2 | a2 | f2 | g2",
            "bb3 | bb3 | a3 | bb3 | a3 | a3 | a3 | g3",
            "d4 | d4 | c4 | d4 | c4 | c4 | c4 | d4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the heels
    s.beat("frame_drum_small", "x.o", 0, 20, level=0.17)
    p("bells", "p g4:1.5 | r:1.5 | r:1.5 | r:1.5", 0, level=0.12)
    hold("bassoon", 0, "g2 | g2 | g2 | d3", level=0.36)

    # 4-19: the pilgrim from the plain
    feet("guitar", 4, 20, 0.46)
    off("guitar", 4, 20, 0.4)
    hold("bassoon", 12, parts["a"][0], level=0.32)

    # 20-35: the turn
    feet("cellos_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.36)
    strings(28, "b", ("violins",))
    s.beat("frame_drum", "o..", 20, 16, level=0.16)
    s.beat("tambourine", "..o", 20, 16, level=0.1)

    # 36-59: the mist goes up
    feet("guitar", 36, 60, 0.42)
    off("guitar", 36, 60, 0.36)
    feet("basses_pizz", 36, 60, 0.38)
    strings(44, "aa", ("violas", "cellos"))
    hold("oboe", 52, parts["a"][2], level=0.2)
    s.beat("frame_drum_small", "x.o", 36, 24, level=0.15)

    # 60-83: the whole ring
    feet("piano", 60, 83, 0.48, "mp")
    off("piano", 60, 83, 0.38, "mp")
    feet("basses_pizz", 60, 83, 0.46, "mp")
    strings(60, "bba", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 68, parts["b"][1], "pp", "p")
    hold("horn", 76, parts["a"][1], "pp", "p")
    p("piano", "mp [g2 d3 g3 bb3]!:1.2 r:.3", 83, level=0.46)
    p("bells", "p g4:1.5 | r:1.5", 60, level=0.12)
    s.beat("frame_drum", "x.o", 60, 23, level=0.19)
    s.beat("tambourine", "..o", 60, 23, level=0.12)

    # 84-87: nobody has gone wrong
    s.beat("frame_drum_small", "x.o", 84, 3, level=0.11)
    p(
        "guitar",
        "p [c3 g3 c4 eb4]!:1.5 | [g2 d3 g3 bb3]!:1.5 | > [d3 a3 c4 f#4]!:1.2 r:.3 | pp [g2 d3 g3 bb3]!:1.5",
        84,
        level=0.42,
    )
    p("bells", "r:1.5 | r:1.5 | r:1.5 | pp g4:1.5", 84, level=0.1)

    s.trim |= {"guitar": -10, "bells": -8, "bassoon": -5, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (19, 1.05), (20, 0.98), (35, 0.94), (36, 1), (43, 1), (44, 0.94), (59, 0.9), (60, 0.62), (83, 0.62), (84, 1.1), (87, 1.1)])  # fmt: skip
