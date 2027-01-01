"""Tres hojitas, madre: a tree with three leaves, and that is all there is. The first time the tree is small and can be counted with a finger: one, two, three. The second the
wind comes, and it is a tree like any other, with all its shade.

Who plays, and why. Guitar: the song is from the yard of a house. Kalimba: the three leaves, always three notes, each time they are named. Plucked strings: the finger that counts.
Clarinet: a bird that had not been counted. Piano, violins, violas and cellos: the wind, and the tree as it will be. Double basses, plucked: the root."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -21.0
ROUND = (44, 4)
WHY = "It is a song to play in a ring, and leaves come back every year. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]", "a2:.5 e3 a3 c4"),
    "Dm": ("d3", "a2", "[a3 d4 f4]", "d3:.5 a3 d4 f4"),
    "E7": ("e3", "b2", "[g#3 b3 d4]", "e3:.5 g#3 b3 d4"),
    "E": ("e3", "b2", "[g#3 b3 e4]", "e3:.5 g#3 b3 e4"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [x.split()[0] for x in piece.chords.split("|")]

    def feet(inst, a, b, level, dyn="p"):
        def f(n):
            return {"d3": "d2", "e3": "e2"}.get(n, n) if "basses" in inst else n

        p(
            inst,
            f"{dyn} " + bars(f"{f(V[c][0])}:.75. r:.25 {f(V[c][1])}:.75. r:.25" for c in song[a:b]),
            a,
            level=level,
        )

    def off(inst, a, b, level, dyn="p", quick=False):
        one = "r:.5 {0}:.25. {0}. r:.5 {0}:.25. r" if quick else "r:.5 {0}:.25. r r:.5 {0}:.25. r"
        p(inst, f"{dyn} " + bars(one.format(V[c][2]) for c in song[a:b]), a, level=level)

    # 0-3: one, two, three
    p("kalimba", "p a4:.5 c5 e5:1 | a4:.5 d5 f5:1 | a4:.5 c5 e5:1 | r:2", 0, level=0.4)
    p(
        "guitar",
        "p [a2 e3 a3]!:2 | [d3 a3 d4]!:2 | [a2 e3 a3 c4]!:2 | > [e3 g#3 b3 d4]!:1.5 r:.5",
        0,
        level=0.46,
    )

    # 4-11: the tree is small
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.36)
    p("kalimba", "p a4:.5 c5 e5:1", 7, level=0.3)

    # 12-23: the finger that counts
    feet("cellos_pizz", 12, 24, 0.44)
    off("violas_pizz", 12, 24, 0.38)
    p("guitar", "p " + bars(V[c][3] for c in song[12:23]) + " | [a2 e3 a3 c4]!:1.5 r:.5", 12, level=0.42)
    p("clarinet", "r:2 | r:2 | r:2 | r:1 p (e4:.25 a4 c5 a4.) | r:2 | r:2 | r:2 | r:1 p (c5:.25 a4 e4 c4.)", 12, level=0.34)  # fmt: skip

    # 24-31: the wind comes
    wet = {"Am": "a2:.25 e3 a3 c4 e4 c4 a3 e3", "Dm": "d3:.25 a3 d4 f4 a4 f4 d4 a3"}
    p("piano", "p " + bars(wet[c] for c in song[24:32]), 24, level=0.46)
    feet("basses_pizz", 24, 32, 0.4)
    p(
        "violins",
        legato("ppp < c4:2 | e4 | pp a4:1 f4 | > e4:1.6 r:.4 | ppp < c4:2 | e4 | pp a4:1 f4 | > a4:1.6 r:.4"),
        24,
    )
    p(
        "violas",
        legato("ppp < a3:2 | c4 | pp d4 | > c4:1.6 r:.4 | ppp < a3:2 | c4 | pp d4 | > c4:1.6 r:.4"),
        24,
    )
    p(
        "cellos",
        legato("ppp < e3:2 | a3 | pp f3 | > e3:1.6 r:.4 | ppp < e3:2 | a3 | pp f3 | > a3:1.6 r:.4"),
        24,
    )
    p("kalimba", "p a4:.5 c5 e5:1 | r:2 | r:2 | r:2 | a4:.5 c5 e5:1", 27, level=0.28)

    # 32-43: as it will be
    run = {"Am": wet["Am"], "E7": "e3:.25 g#3 b3 d4 e4 d4 b3 g#3", "E": "e3:.25 g#3 b3 e4 g#4 e4 b3 g#3"}
    p("piano", "mp " + bars(run[c] for c in song[32:43]) + " | > a2:.25 e3 a3 c4 e4:.6 r:.4", 32, level=0.5)
    feet("basses_pizz", 32, 43, 0.44, "mp")
    off("violas_pizz", 32, 43, 0.34, "p", True)
    p("violins", legato("p < g#4:2 | a4 | mp > g#4:1 e4 | e4:1.6 r:.4 | p < b4:1 g#4 | mp a4:2 | > g#4:1 e4 | e4:1.6 r:.4 | p < g#4:1 b4 | mp a4:2 | > g#4:1 e4 | a4:1.6 r:.4"), 32)  # fmt: skip
    p("violas", legato("p < d4:2 | c4 | mp > b3 | c4:1.6 r:.4 | p < d4:2 | mp c4 | > b3 | c4:1.6 r:.4 | p < d4:2 | mp c4 | > b3 | c4:1.6 r:.4"), 32)  # fmt: skip
    p("cellos", legato("p < b3:2 | a3 | mp > e3 | a3:1.6 r:.4 | p < b3:2 | mp a3 | > e3 | a3:1.6 r:.4 | p < b3:2 | mp a3 | > e3 | a2:1.6 r:.4"), 32)  # fmt: skip
    s.beat("triangle", "..o.", 32, 11, level=0.16)

    # 44-47: one, two, three
    p(
        "guitar",
        "p [d3 a3 d4 f4]!:2 | [a2 e3 a3 c4]!:2 | > [e3 g#3 b3 d4]!:2 | pp [a2 e3 a3 c4 e4]!:1.6 r:.4",
        44,
        level=0.44,
    )
    p("kalimba", "p a4:.5 d5 f5:1 | a4:.5 c5 e5:1 | r:2 | p a4:.5 c5 e5:1", 44, level=0.34)
    p("cellos", legato("ppp < f3:2 | e3 | > e3 | a2:1.6 r:.4"), 44)

    s.trim |= {"guitar": -11, "kalimba": -5, "clarinet": -4, "clarinet_short": -6, "violins": -4, "violas": -1, "cellos": 0, "basses_pizz": -4, "cellos_pizz": -2}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.95), (11, 0.95), (12, 0.88), (23, 0.86), (24, 0.78), (31, 0.76), (32, 0.56), (43, 0.56), (44, 1), (47, 1)])  # fmt: skip
