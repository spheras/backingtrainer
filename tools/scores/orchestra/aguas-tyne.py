"""The Water of Tyne: she is on one bank and he on the other, and there is no boat. The tune lies low, so at first there is only a small harp beside it. The second time
the other bank answers, with a horn and the strings; but nobody crosses, and it ends as it began.

Who plays, and why. Small harp: the instrument of those borders, and the water that goes by. Cellos: the river where it is deep, in long notes. Piano: the second verse,
when one imagines the boat. Violas and violins: the other bank, seen through the mist. Horn: whoever waits there. Plucked cellos: an oar."""

from bt.band import legato

HALL = 2.3
LOUDNESS = -22
ROUND = (36, 4)
WHY = "It is a song of several verses over one tune. The two bars after the last note are for the last time only."
CODA = "ours"

H = {
    "C": "c3:.5 g3 c4 e4 c4 g3",
    "G": "b2:.5 g3 b3 d4 b3 g3",
    "F": "f2:.5 c3 f3 a3 c4 a3",
    "F/A": "a2:.5 c3 f3 a3 c4 a3",
    "G7": "g2:.5 d3 g3 b3 d4 b3",
    "Am": "a2:.5 e3 a3 c4 e4 c4",
    "C/E": "e3:.5 g3 c4 e4 c4 g3",
}
ONE = "C G F C F/A G F G7 C C/E C F C G7 F C".split()
TWO = "C G Am C/E F G7 F/A G C Am C/E F C/E G7 F C".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def water(inst, at, what, level, dyn="p"):
        up = (lambda x: x.replace("f2", "f3").replace("b2", "b3")) if inst == "folk_harp" else str
        p(inst, f"{dyn} " + bars(up(H[x]) for x in what), at, level=level)

    # 0-3: mist
    water("folk_harp", 0, ["C", "F/A", "C"], 0.5)
    p("folk_harp", "p [g2 d3 g3 b3]!:3", 3, level=0.46)
    p("cellos", legato("ppp < c3:3 | a2 | > c3 | g2:2.6 r:.4"), 0)

    # 4-19: this bank
    water("folk_harp", 4, ONE, 0.5)
    p("cellos", legato("ppp < c3:3 | b2 | > a2 | c3:2.6 r:.4 | ppp < a2:3 | b2 | c3 | > d3:2.6 r:.4 | ppp < e3:3~ | e3 | > c3~ | c3:2.6 r:.4 | ppp < c3:3 | b2 | > a2 | c3:2.6 r:.4"), 4)  # fmt: skip

    # 20-35: and the other
    water("piano", 20, TWO, 0.46)
    p(
        "folk_harp",
        "p " + bars(["r:3", "r:3", "r:3", "r:1 g4:.5 e4 c4:1"] * 3 + ["r:3", "r:3"]),
        20,
        level=0.34,
    )
    p("cellos_pizz", "mf " + bars(f"{x}:1. r:2" for x in "c3 b2 a2 e2 f2 g2 a2 g2 c3 a2 e2 f2 e2 g2 f2 c3".split()), 20, level=0.26)  # fmt: skip
    p("violins", legato("ppp < e4:3 | d4 | pp c4~ | > c4:2.6 r:.4 | ppp < a4:3 | g4 | f4 | > d4:2.6 r:.4 | pp < e4:3 | a4 | p g4 | > f4:2.6 r:.4 | ppp < e4:3 | d4 | pp > c4~ | c4:2.6 r:.4"), 20)  # fmt: skip
    p("violas", legato("ppp < g3:3~ | g3 | pp a3 | > g3:2.6 r:.4 | ppp < c4:3 | b3 | a3 | > b3:2.6 r:.4 | pp < c4:3~ | c4 | p e4 | > c4:2.6 r:.4 | ppp < c4:3 | b3 | pp > a3 | g3:2.6 r:.4"), 20)  # fmt: skip
    p("cellos", legato("ppp < c3:3 | b2 | pp a2 | > e3:2.6 r:.4 | ppp < f3:3 | d3 | c3 | > g2:2.6 r:.4 | pp < c3:3 | e3 | p c3 | > a2:2.6 r:.4 | ppp < g2:3~ | g2 | pp > f2 | c3:2.6 r:.4"), 20)  # fmt: skip
    p("horn", legato("r:3 | r:1 ppp < e4:1 d4 | pp > c4:2.6 r:.4 | r:3"), 22)
    p("horn", legato("r:3 | ppp < g3:3 | a3 | pp c4 | > c4:2.6 r:.4"), 27)

    # 36-37: nobody crosses
    p("folk_harp", "p > f3:.5 a3 c4 d4 c4 a3 | pp [c3 g3 c4 e4]!:3", 36, level=0.46)
    p("cellos", "ppp < (f2:3 | > c3:2.6) r:.4", 36)

    s.trim |= {"folk_harp": -2, "violins": -5, "violas": -2, "cellos": 0, "horn": -2, "cellos_pizz": -3}
    s.dynamics([(0, 1), (3, 1), (4, 0.72), (19, 0.72), (20, 0.62), (35, 0.6), (36, 0.95), (37, 0.95)])
