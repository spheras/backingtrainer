"""Pello Joxepe: he is at the tavern when somebody comes running to tell him that he is a father. He takes it calmly: he would like to know first who the mother is. The band takes
no side: it laughs a little the first time, and the second it has drunk too.

Who plays, and why. Upright piano: the tavern. Bassoon: Pello Joxepe, who thinks it over in every pause. Plucked strings: the neighbours, whispering. Clarinet: the one who came
running. Violins, violas and cellos: the second round. Trombone: the landlord. Frame drum and tambourine: the table."""

from bt.band import legato

HALL = 1.4
LOUDNESS = -19.5
ROUND = (62, 4)
WHY = "It is a song of the tavern, where nobody is in a hurry to go home. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}
TWO = {"DG": ("D7", "G"), "GD": ("G", "D7")}
ONE = "D7 G G Em Am D7 DG".split()
REST = "G D7 D7 G G C GD D7 G G C Em DG D7 G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def pair(c):
        return TWO.get(c, (c, c))

    def feet(inst, at, what, level, dyn="p"):
        d = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        out = []
        for c in what:
            x, y = pair(c)
            n = V[x][0], V[y][0] if y != x else V[x][1]
            out.append(" ".join(f"{d.get(k, k)}:.5. r" for k in n))
        p(inst, f"{dyn} " + bars(out), at, level=level)

    def off(inst, at, what, level, dyn="p", quick=False):
        one = "r:.5 {0}:.25. {0}." if quick else "r:.5 {0}:.25. r"
        p(
            inst,
            f"{dyn} " + bars(" ".join(one.format(V[k][2]) for k in pair(c)) for c in what),
            at,
            level=level,
        )

    # 0-3: the tavern
    p("bassoon", "p g2:.5. r d3. r | c3. r g2. r | g2. b2. d3. b2. | > a2:1. r", 0, level=0.44)
    off("piano_upright", 0, ["G", "C", "G"], 0.38)
    p("piano_upright", "p [d3 a3 c4]!:1. r", 3, level=0.4)

    # 4-17: he thinks it over
    feet("bassoon", 4, ONE + ONE, 0.4)
    off("violas_pizz", 4, ONE + ONE, 0.38)
    feet("basses_pizz", 11, ONE, 0.38)
    s.beat("frame_drum", "x...", 11, 7, level=0.14)

    # 18-32: the neighbours know more
    feet("piano_upright", 18, REST, 0.44)
    off("piano_upright", 18, REST, 0.36)
    feet("basses_pizz", 18, REST, 0.4)
    p("clarinet", "r:2 | p (c4:.25 d4 e4 f#4 > a4:.8) r:.2 | r:2 | p (b3:.25 d4 g4 a4 > b4:.8) r:.2 | r:2 | p (e4:.25 g4 c5 b4 > g4:.8) r:.2 | r:2 | r:2", 18, level=0.32)  # fmt: skip
    p("violas", legato("ppp < d4:2~ | d4 | pp e4 | > b3:2 | c4:2 | b3:1.6 r:.4"), 27, level=0.5)  # fmt: skip
    p("cellos", legato("ppp < g3:2~ | g3~ | pp g3 | > e3 | d3:2~ | d3:1.6 r:.4"), 26)  # fmt: skip
    s.beat("tambourine", "..o.", 18, 14, level=0.16)

    # 33-46: another round
    feet("cellos_pizz", 33, ONE + ONE, 0.42)
    off("violas_pizz", 33, ONE + ONE, 0.38, quick=True)
    feet("basses_pizz", 33, ONE + ONE, 0.38)
    p("bassoon", "r:2 | p g2:.25. b2. d3. b2. g2:.5. r | r:2 | p e3:.25. d3. b2. g2. e2:.5. r | r:2 | p d3:.25. c3. a2. f#2. d2:.5. r | r:2", 33, level=0.34)  # fmt: skip
    p("violins", legato("ppp < f#4:2 | pp g4~ | g4 | > e4~ | pp e4 | > f#4:2~ | f#4:1 d4:.6 r:.4"), 40)  # fmt: skip
    s.beat("frame_drum", "x.x.", 33, 14, level=0.16)

    # 47-61: the band has drunk too
    feet("piano_upright", 47, REST[:-1], 0.48, "mp")
    off("piano_upright", 47, REST[:-1], 0.38, "mp")
    feet("basses_pizz", 47, REST[:-1], 0.44, "mp")
    p("trombone", "p " + bars(f"{V[pair(c)[0]][1]}:.5. r:1.5" for c in REST[:-1]), 47, level=0.3)
    p("violins", legato("p < d4:2 | f#4~ | mp f#4 | > g4:1.6 r:.4 | p < g4:2~ | mp g4 | > g4:1 f#4 | f#4:1.6 r:.4 | p < g4:2~ | g4 | mp g4:1 e4 | > e4:2 | c4:1 d4 | c4:2 | b3:1.6 r:.4"), 47)  # fmt: skip
    p("violas", legato("p < b3:2 | c4~ | mp c4 | > d4:1.6 r:.4 | p < d4:2 | mp e4 | > d4:1 c4 | c4:1.6 r:.4 | p < d4:2~ | d4 | mp c4 | > b3 | a3:1 b3 | a3:2 | g3:1.6 r:.4"), 47)  # fmt: skip
    p("cellos", legato("p < g3:2 | d3~ | mp d3 | > g3:1.6 r:.4 | p < g3:2~ | mp g3 | > g3:1 d3 | d3:1.6 r:.4 | p < g3:2~ | g3~ | mp g3 | > e3 | d3:1 g3 | d3:2 | g2:1.6 r:.4"), 47)  # fmt: skip
    p("piano_upright", "mp [g2 d3 g3 b3]!:1.5 r:.5", 61, level=0.46)
    s.beat("tambourine", "..o.", 47, 14, level=0.18)
    s.beat("frame_drum", "x.x.", 47, 14, level=0.16)

    # 62-65: he still thinks it over
    p("bassoon", "p c3:.5. r g2. r | g2. b2. d3. b2. | > d3. r a2. r | pp g2:1. r", 62, level=0.42)
    p("violas_pizz", "p r:.5 [g3 c4 e4]:.25. r r:.5 [g3 c4 e4]:.25. r | r:.5 [g3 b3 d4]:.25. r r:.5 [g3 b3 d4]:.25. r | > r:.5 [f#3 a3 c4]:.25. r r:.5 [f#3 a3 c4]:.25. r | pp [g3 b3 d4]:1. r", 62, level=0.36)  # fmt: skip

    s.trim |= {"piano_upright": -5, "bassoon_short": -6, "clarinet": -5, "clarinet_short": -6, "violins": -3, "violas": 0, "cellos": 2, "cellos_pizz": -1, "trombone_short": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.2), (17, 1.15), (18, 0.9), (32, 0.86), (33, 1.15), (46, 1.1), (47, 0.68), (61, 0.66), (62, 1.1), (65, 1.1)])  # fmt: skip
