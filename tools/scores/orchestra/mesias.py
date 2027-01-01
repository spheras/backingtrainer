"""Mesias sarritan: they have been told so many times that he is coming that they hardly believe it any more; and the tune goes up, step by step, as one who goes up to the window again, just in case. This time there is somebody on the road.

Who plays, and why. Harp: the steps to the window. Cellos: the years of waiting. Oboe: the one who looks out. Plucked strings: somebody on the road, still far away. Horn: the mountain on the other side of the valley.
Violins and violas: the light that comes in when it is opened. Piano and double basses: all of them going downstairs. Bassoon: the grandmother, who always said so."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -20
ROUND = (68, 4)
WHY = "It is a carol, and it was sung from one farm to the next. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | b2 | d3 | g2 | d3 | b2 | a2 | d3",
            "b3 | b3 | a3 | b3 | a3 | b3 | a3 | a3",
            "d4 | d4 | f#4 | d4 | c4 | d4 | c#4 | c4",
        ),
        "b": (
            "d3 | g2 | c3 | b2 | d3 | g2 | a2 d3 | g2",
            "a3 | b3 | g3 | b3 | a3 | b3 | a3 | g3",
            "f#4 | d4 | c4 | d4 | f#4 | d4 | c4 | b3",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: steps
    p("harp", "p g2:.5 d3 g3 b3 | c3 g3 c4 e4 | g2 d3 g3 b3 | > [d3 a3 c4 f#4]!:1.5 r:.5", 0, level=0.44)

    # 4-19: the years of waiting
    wave("harp", 4, 20, 0.42)
    strings(12, "a", ("cellos",))

    # 20-35: the one who looks out
    wave("harp", 20, 36, 0.4)
    strings(20, "bb", ("cellos", "violas"))
    feet("basses_pizz", 28, 36, 0.34)
    p("oboe", "r:2 | r:2 | r:2 | r:.5 p (d5:.5 b4 > g4:.4) r:.1", 24, level=0.24)

    # 36-51: somebody on the road
    feet("cellos_pizz", 36, 52, 0.42)
    off("violas_pizz", 36, 52, 0.38)
    feet("basses_pizz", 36, 52, 0.38)
    strings(44, "a", ("violins",))
    hold("bassoon", 36, parts["a"][0], level=0.32)
    hold("horn", 44, parts["a"][1], level=0.34)

    # 52-67: all of them downstairs
    feet("piano", 52, 67, 0.46, "mp")
    off("piano", 52, 67, 0.36, "mp")
    wave("harp", 52, 67, 0.3)
    feet("basses_pizz", 52, 67, 0.44, "mp")
    strings(52, "bb", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 60, parts["b"][1], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:1.6 r:.4", 67, level=0.44)

    # 68-71: the door stays open
    p(
        "harp",
        "p c3:.5 g3 c4 e4 | g2 d3 g3 b3 | > [d3 a3 c4 f#4]!:1.5 r:.5 | pp [g2 d3 g3 b3]!:1.7 r:.3",
        68,
        level=0.42,
    )
    hold("cellos", 68, "c3 | b2 | a2 | g2")
    p("oboe", "r:2 | p (b4:.5 d5 > b4:.8) r:.2 | r:2 | r:2", 68, level=0.22)

    s.trim |= {"harp": -4, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 0.98), (19, 0.98), (20, 0.9), (35, 0.88), (36, 0.96), (51, 0.94), (52, 0.52), (67, 0.52), (68, 1.05), (71, 1.05)])  # fmt: skip
