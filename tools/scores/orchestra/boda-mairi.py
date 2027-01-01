"""Mairi's Wedding: everybody goes on foot to Mairi's wedding, arm in arm and step by step, past the myrtle and the bracken. Somebody begins with a guitar; at every gate more people
join; and when they reach the church there is a whole orchestra on the road.

Who plays, and why. Guitar: who begins. Frame drum: the steps. Solo violin with an open string: the fiddler of the village. Plucked strings: shoes that one only wears at weddings.
Harp: Mairi. Violins, violas and cellos: the hills. Horns: the church. Piano: the road full of people. Tambourine and claps: the last stretch."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -19.0
ROUND = (68, 4)
WHY = "It is a song for walking all the way to a wedding, and it ends where it can begin again. The four bars after the last note, that take it home, are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // 4] for i in range(4)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2", "f#3": "f#2"}.get(n, n)

    def second(h):
        return V[h[2]][0] if h[2] != h[0] else V[h[2]][1]

    def feet(inst, a, b, level, dyn="p"):
        f = low if "basses" in inst else str
        p(
            inst,
            f"{dyn} " + bars(f"{f(V[h[0]][0])}:1. r {f(second(h))}:1. r" for h in song[a:b]),
            a,
            level=level,
        )

    def off(inst, a, b, level, dyn="p", quick=False):
        def c(k):
            x = V[k][2]
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst else x

        beat = "r:.5 {0}:.5. r {1}." if quick else "r:1 {1}:.5. r"
        p(inst, f"{dyn} " + bars(beat.format(c(h[0]), c(h[1])) + " " + beat.format(c(h[2]), c(h[3])) for h in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: who begins
    feet("guitar", 0, 3, 0.46)
    off("guitar", 0, 3, 0.36)
    p("guitar", "p d3:1. r [d3 a3 c4 f#4]!:1 r", 3, level=0.44)
    s.beat("frame_drum", "x...x...", 1, 2, level=0.14)

    # 4-19: arm in arm
    feet("guitar", 4, 20, 0.46)
    off("guitar", 4, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.36)
    s.beat("frame_drum", "x...x.x.", 4, 15, level=0.16)

    # 20-35: the fiddler at the second gate
    feet("guitar", 20, 36, 0.42)
    feet("basses_pizz", 20, 36, 0.42)
    off("violas_pizz", 20, 36, 0.38, "p", True)
    p("violin", "p < ([d4 g4]:4 | [d4 g4]:3.6) r:.4 | p < ([c#4 e4]:4 | > [d4 f#4]:3.6) r:.4 | p < ([d4 f#4]:4 | [d4 g4]:3.6) r:.4 | p < ([c4 e4]:4 | > [a3 d4]:3.6) r:.4", 28, level=0.34)  # fmt: skip
    p(
        "horn",
        legato("ppp < b3:4~ | b3 | pp c#4 | > d4:3.6 r:.4 | ppp < d4:4 | b3 | pp > c4 | a3:3.6 r:.4"),
        20,
    )
    s.beat("frame_drum", "x...x.x.", 20, 15, level=0.16)

    # 36-51: Mairi
    wet = {
        "G": "g2:.5 d3 g3 b3 d4 b3 g3 d3",
        "C": "c3:.5 g3 c4 e4 g4 e4 c4 g3",
        "D7": "d3:.5 a3 c4 f#4 a4 f#4 c4 a3",
    }
    p("harp", "p " + bars(wet[h[0]] for h in song[36:52]), 36, level=0.44)
    p(
        "violins",
        legato("ppp < g4:4~ | g4 | pp e4 | > f#4:3.6 r:.4 | ppp < g4:4~ | g4 | pp > e4 | d4:3.6 r:.4"),
        44,
    )
    p("violas", legato("ppp < b3:4~ | b3 | pp c4 | > a3:3.6 r:.4 | ppp < b3:4~ | b3 | pp > c4 | a3:3.6 r:.4 | ppp < d4:4~ | d4 | pp c4 | > a3:3.6 r:.4 | ppp < d4:4~ | d4 | pp > c4~ | c4:3.6 r:.4"), 36)  # fmt: skip
    p("cellos", legato("ppp < g3:4~ | g3~ | pp g3 | > f#3:3.6 r:.4 | ppp < g3:4~ | g3 | pp > e3 | f#3:3.6 r:.4 | ppp < g3:4~ | g3~ | pp g3 | > a3:3.6 r:.4 | ppp < g3:4~ | g3 | pp > e3 | f#3:3.6 r:.4"), 36)  # fmt: skip
    feet("basses_pizz", 44, 52, 0.36)

    # 52-67: the road full of people
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    off("violas_pizz", 52, 67, 0.32, "p", True)
    p("violins", legato("p < g4:4~ | g4 | mp e4 | > f#4:3.6 r:.4 | p < f#4:4 | g4 | mp > e4 | d4:3.6 r:.4 | p < b4:4 | g4 | mp e4 | > f#4:3.6 r:.4 | p < f#4:4 | g4 | mp > e4 | f#4:3 r:1"), 52)  # fmt: skip
    p("cellos", legato("p < g3:4~ | g3 | mp a3~ | > a3:3.6 r:.4 | p < b3:4~ | b3 | mp > a3 | f#3:3.6 r:.4 | p < g3:4~ | g3 | mp a3~ | > a3:3.6 r:.4 | p < b3:4~ | b3 | mp > a3 | d3:3 r:1"), 52)  # fmt: skip
    p("horn", legato("pp < d4:4 | b3 | p c#4 | > d4:3.6 r:.4 | pp < d4:4 | b3 | p > c4 | a3:3 r:1"), 60)
    p("piano", "mp [d3 a3 c4]!:3 r:1", 67, level=0.46)
    s.beat("frame_drum", "x...x.x.", 52, 15, level=0.18)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.16)
    s.beat("clap", "..x...x.", 60, 7, level=0.16)

    # 68-71: they have arrived
    p("harp", "p g2:.5 d3 g3 b3 d4 g4 b4 d5 | c3 g3 c4 e4 g4 c5 e5 c5 | > [d3 a3 c4 f#4]!:4 | pp [g2 d3 g3 b3 d4]!:3.5 r:.5", 68, level=0.44)  # fmt: skip
    p("cellos", legato("ppp < d3:4 | e3 | > d3 | g2:3.6 r:.4"), 68)
    p("horn", legato("ppp < b3:4 | c4~ | > c4 | b3:3.6 r:.4"), 68)
    p("violas", legato("ppp < g3:4~ | g3 | > f#3 | g3:3.6 r:.4"), 68)

    s.trim |= {"guitar": -11, "violin": -5, "harp": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.88), (19, 0.85), (20, 0.95), (35, 0.9), (36, 0.95), (51, 0.9), (52, 0.66), (67, 0.64), (68, 1), (71, 1)])  # fmt: skip
