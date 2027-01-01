"""You come down from the stars: in Italy the shepherds came down to the towns before Christmas with their big bagpipe and a small pipe, and played in front of each image for a few coins. They come from far off, play, and go back up.

Who plays, and why. Bassoon and cellos: the big bagpipe. Oboe: the small pipe, that decorates the ends of the sentences. Harp: the stars. Violins and violas: the cold clear air. Horns: the mountains.
Glockenspiel: a star, one or two. Double basses, plucked: the steps, downhill. Triangle: the coins."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -21
ROUND = (56, 4)
WHY = "It is a carol of several verses, and there is another image round the corner. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "C7": ("c3", "g2", "[e3 g3 bb3]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("f3 c3 | f2 | a2 | c3", "c4 bb3 | c4 | c4 | bb3", "f4 e4 | f4 | f4 | e4"),
        "b": ("c3 | c3 g2 | c3 | f2", "bb3 | bb3 | c4 bb3 | a3", "e4 | e4 d4 | f4 e4 | f4"),
        "c": ("c3 | f2 | c3 | f2", "bb3 | c4 | bb3 | c4", "e4 | f4 | e4 | f4"),
        "d": ("a2 | c3", "c4 | bb3", "f4 | e4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for x in kinds:
            for inst in who:
                hold(inst, a, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)
            a += 2 if x == "d" else 4

    # 0-3: from far off
    hold("bassoon", 0, "f2 | f2 | f2 | c3", level=0.36)
    hold("cellos", 0, "c3 | c3 | c3 | g3")
    p("oboe", "r:3 | r:3 | r:1.5 p (c5:.25 d5 c5:.5 > a4:.4) r:.1 | r:3", 0, level=0.28)

    # 4-29: in front of the first image
    wave("harp", 4, 30, 0.42)
    hold("bassoon", 4, "f2 c3 | f2 | f2 | c3 | c3 | c3 g2 | c3 | f2", level=0.3)
    strings(12, "bcdbb", ("cellos",))
    strings(20, "dbb", ("violas",))
    p("oboe", "r:3 | r:3 | r:3 | r:1.5 p (c5:.25 d5 c5:.5 > a4:.4) r:.1", 16, level=0.22)
    feet("basses_pizz", 20, 30, 0.34)

    # 30-55: and of the second
    feet("harp", 30, 55, 0.42)
    off("harp", 30, 55, 0.36)
    feet("basses_pizz", 30, 55, 0.38)
    strings(30, "abbcdbb", ("violas", "cellos"), "ppp", "p")
    strings(38, "bcdbb", ("violins",), "ppp", "p")
    hold("horn", 46, "a3 | g3 | g3 | g3 | a3 g3 | a3 | g3 | g3 | a3 g3 | a3", "ppp", "p")
    p("glockenspiel", "r:3 | r:1.5 p c6:.5 f6 a6", 40, level=0.11)
    p("harp", "p [f2 c3 f3 a3]!:2.6 r:.4", 55, level=0.42)
    s.beat("triangle", "...o..", 46, 9, level=0.1)

    # 56-59: back up
    hold("bassoon", 56, "bb2 | f2 | c3 | f2", level=0.34)
    hold("cellos", 56, "f3 | c3 | g3 | c3")
    p("oboe", "r:3 | r:1.5 p (c5:.25 d5 c5:.5 > a4:.4) r:.1 | r:3 | r:3", 56, level=0.24)
    p("glockenspiel", "r:3 | r:3 | r:3 | p c6:.5 f6 a6:1.6 r:.4", 56, level=0.11)
    p("harp", "r:3 | r:3 | r:3 | pp [f2 c3 f3 a3 c4]!:3", 56, level=0.4)

    s.trim |= {"harp": -4, "glockenspiel": -8, "oboe": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "bassoon": -5, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1), (11, 1), (12, 0.95), (29, 0.88), (30, 0.84), (37, 0.82), (38, 0.76), (55, 0.72), (56, 1.1), (59, 1.1)])  # fmt: skip
