"""Come, all ye shepherds: from Bohemia, where shepherds had bagpipes. Of these one hears first the note that never stops, and only then, when everybody is awake, what is danced over it.

Who plays, and why. Bassoon and cellos: the drone. Oboe: the pipe that answers from the other flock. Plucked violas: clogs on the frost. Frame drum: the cold, and how to get rid of it.
Piano, violins, violas and double basses: the whole village on the way. Horns: the hills. Sleigh bells: the ram that goes in front."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (46, 4)
WHY = "It is a carol of three verses at least, and a dance. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_p = "g2:2 c3:1 | g2:2 c3:1 | g2:2 d3:1 | g2"
    mid_p = "b3:2 c4:1 | b3:2 c4:1 | b3:2 a3:1 | g3"
    top_p = "d4:2 e4:1 | d4:2 e4:1 | d4:2 c4:1 | b3"
    low_q = "g2 | g2:2 d3:1 | g2 | g2:2 d3:1 | g2:2 d3:1 | g2"
    mid_q = "b3 | b3:2 a3:1 | b3 | b3:2 a3:1 | b3:2 a3:1 | g3"
    top_q = "d4 | d4:2 c4:1 | d4 | d4:2 c4:1 | d4:2 c4:1 | b3"

    def verse(a, soft, loud):
        for inst, x, y in (("violins", top_p, top_q), ("violas", mid_p, mid_q), ("cellos", low_p, low_q)):
            hold(inst, a, x, soft, loud)
            hold(inst, a + 4, x, soft, loud)
            hold(inst, a + 8, y, soft, loud)

    # 0-3: the note that never stops
    hold("bassoon", 0, "g2 | g2 | g2 | g2", level=0.38)
    hold("cellos", 0, "d3 | d3 | d3 | d3")
    p("oboe", "r:3 | r:3 | r:1 p (d5:.5 b4 > g4:.8) r:.2 | r:3", 0, level=0.28)

    # 4-17: the first flock
    hold("bassoon", 4, "g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2 | g2", level=0.36)
    hold("cellos", 4, "d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3 | d3")
    off("violas_pizz", 8, 18, 0.38)
    s.beat("frame_drum", "o.....", 8, 10, level=0.16)

    # 18-31: the other one wakes up
    feet("cellos_pizz", 18, 32, 0.44)
    off("violas_pizz", 18, 32, 0.38)
    feet("basses_pizz", 18, 32, 0.38)
    p("oboe", "r:3 | r:1 p (d5:.5 b4 > g4:.8) r:.2", 24, level=0.24)
    hold("violas", 26, mid_q)
    hold("cellos", 26, low_q)
    s.beat("frame_drum", "o...o.", 18, 14, level=0.17)
    s.beat("sleigh_bells", "o.o.o.", 26, 6, level=0.08)

    # 32-45: all on the way
    feet("piano", 32, 45, 0.48, "mp")
    off("piano", 32, 45, 0.38, "mp")
    feet("basses_pizz", 32, 45, 0.46, "mp")
    verse(32, "pp", "mp")
    hold("horn", 40, "b3 | b3:2 a3:1 | b3 | b3:2 a3:1 | b3:2 a3:1 | g3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 45, level=0.46)
    s.beat("frame_drum", "x...o.", 32, 13, level=0.2)
    s.beat("sleigh_bells", "o.o.o.", 32, 13, level=0.09)

    # 46-49: and the note is still there
    hold("bassoon", 46, "g2 | g2 | g2 | g2", level=0.36)
    hold("cellos", 46, "d3 | d3 | d3 | d3")
    p("oboe", "r:1 p (e5:.5 c5 > g4:.8) r:.2 | r:1 p (d5:.5 b4 > g4:.8) r:.2 | r:3 | r:3", 46, level=0.26)

    s.trim |= {"oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.95), (7, 1.95), (8, 1.15), (17, 1.15), (18, 1.1), (31, 1), (32, 0.64), (45, 0.64), (46, 1.1), (49, 1.1)])  # fmt: skip
