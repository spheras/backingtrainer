"""Cripple Creek: a stream in the mountains that goes crooked, and a girl who lives up there. One goes up it in three stretches: first with what fits in the hands; then there
is a fiddle on a porch; and at the top everybody from the valley is already there.

Who plays, and why. Strumstick: the nearest thing there is to the banjo, and this tune is of the banjo. Guitar: the walk. Solo violin: the porch, with an open string that goes
on sounding below. Harmonica: it answers from the other bank. Piano: the water, that jumps from stone to stone. Violins, violas and cellos: the mountain. Double basses: boots.
Cajon: the boards of the porch. Claps: the valley."""

from bt.band import legato

HALL = 1.5
LOUDNESS = -19.0
ROUND = (53, 4)
WHY = "It is a tune to dance, and it has never had an end. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // 4] for i in range(4)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2"}.get(n, n)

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

    def roll(a, b, level, dyn="p"):
        """Three fingers that turn on the strings of the chord"""
        out = []
        for h in song[a:b]:
            bar = []
            for k in (h[0], h[2]):
                x, y, z = V[k][2][1:-1].split()
                bar.append(f"{x}:.5 {y} {z} {y}")
            out.append(" ".join(bar))
        p("strumstick", f"{dyn} " + bars(out), a, level=level)

    # 0-3: the path
    roll(0, 4, 0.5)
    p("guitar", "r:4 | r:4 | p g2:1. r d3. r | > [d3 a3 c4 f#4]!:2 r:2", 0, level=0.44)

    # 4-19: with what fits in the hands
    roll(4, 12, 0.46)
    feet("guitar", 4, 20, 0.44)
    off("guitar", 12, 20, 0.36)
    off("strumstick", 12, 20, 0.38, "p", True)
    feet("basses_pizz", 12, 20, 0.42)
    s.beat("cajon", "x...x...", 12, 8, level=0.16)

    # 20-35: a fiddle on a porch
    roll(20, 28, 0.38)
    feet("guitar", 20, 36, 0.42)
    off("guitar", 28, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.44)
    p("violin", "p < ([d4 g4]:3.5) r:.5 | ([e4 g4]:2 > [a3 d4]:1.5) r:.5 | p < ([d4 g4]:3.5) r:.5 | ([a3 d4]:2 > [d4 g4]:1.5) r:.5 | p < ([d4 g4]:3.5) r:.5 | ([e4 g4]:2 > [a3 d4]:1.5) r:.5 | p < ([d4 g4]:3.5) r:.5 | ([a3 d4]:2 > [d4 g4]:1.5) r:.5", 20, level=0.38)  # fmt: skip
    p("harmonica", "r:4 | r:2 p (d5:.5 b4 a4. r) | r:4 | r:2 p (b4:.5 d5 g5. r) | r:4 | r:2 p (d5:.5 b4 a4. r) | r:4 | r:4", 28, level=0.32)  # fmt: skip
    off("violas_pizz", 28, 36, 0.36, "p", True)
    s.beat("cajon", "x...x.x.", 20, 15, level=0.18)

    # 36-43: the water
    wet = {"G": "g3:.5 d4 g4 b4", "C": "g3:.5 c4 e4 g4", "D7": "f#3:.5 a3 c4 d4"}
    p("piano", "p " + bars(f"{wet[h[0]]} {wet[h[2]]}" for h in song[36:44]), 36, level=0.46)
    feet("basses_pizz", 36, 44, 0.42)
    p("violins", legato("ppp < b4:4 | pp g4:2 > f#4:1.6 r:.4 | ppp < b4:4 | pp a4:2 > g4:1.6 r:.4 | ppp < b4:4 | pp g4:2 > f#4:1.6 r:.4 | ppp < b4:4 | pp a4:2 > g4:1.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("ppp < d4:4 | pp e4:2 > c4:1.6 r:.4 | ppp < d4:4 | pp c4:2 > b3:1.6 r:.4 | ppp < d4:4 | pp e4:2 > c4:1.6 r:.4 | ppp < d4:4 | pp c4:2 > b3:1.6 r:.4"), 36)  # fmt: skip
    p("cellos", legato("ppp < g3:4 | pp c3:2 > d3:1.6 r:.4 | ppp < g3:4 | pp d3:2 > g3:1.6 r:.4 | ppp < g3:4 | pp c3:2 > d3:1.6 r:.4 | ppp < g3:4 | pp d3:2 > g3:1.6 r:.4"), 36)  # fmt: skip

    # 44-52: everybody from the valley
    feet("piano", 44, 51, 0.5, "mp")
    off("piano", 44, 51, 0.4, "mp")
    feet("basses_pizz", 44, 51, 0.48, "mp")
    roll(44, 51, 0.38)
    p("violins", legato("p < d4:4 | mp e4:2 > f#4:1.6 r:.4 | p < d4:4 | mp c4:2 > b3:1.6 r:.4 | p < d4:4 | mp e4:2 > f#4:1.6 r:.4 | p < d4:4 | mp c4:2 > d4~ | d4:3.5 r:.5"), 44)  # fmt: skip
    p("violas", legato("p < b3:4 | mp c4:2 > a3:1.6 r:.4 | p < b3:4 | mp a3:2 > g3:1.6 r:.4 | p < b3:4 | mp c4:2 > a3:1.6 r:.4 | p < b3:4 | mp a3:2 > b3~ | b3:3.5 r:.5"), 44)  # fmt: skip
    p("cellos", legato("p < g3:4 | mp g3:2 > d3:1.6 r:.4 | p < g3:4 | mp d3:2 > g2:1.6 r:.4 | p < g3:4 | mp g3:2 > d3:1.6 r:.4 | p < g3:4 | mp d3:2 > g2~ | g2:3.5 r:.5"), 44)  # fmt: skip
    p("piano", "mp d3:1. [f#3 a3 c4]. [g2 d3 g3 b3]:2~ | > [g2 d3 g3 b3]:3.5 r:.5", 51, level=0.46)
    p("basses_pizz", "mp d2:1. r g2:1 r", 51, level=0.48)
    s.beat("cajon", "x...x.x.", 44, 7, level=0.2)
    s.beat("clap", "..x...x.", 44, 7, level=0.18)

    # 53-56: and back down with the water
    p(
        "guitar",
        "p c3:1. r g2. r | g2. r d3. r | > d3:1. r a2. r | [g2 d3 g3 b3 d4]!:3.5 r:.5",
        53,
        level=0.44,
    )
    p("strumstick", "p g3:.5 c4 e4 c4 g3 c4 e4 c4 | g3 b3 d4 b3 g3 b3 d4 b3 | > f#3 a3 c4 a3 f#3 a3 c4 a3 | [g3 b3 d4]:2. r", 53, level=0.44)  # fmt: skip
    p("harmonica", "p < (e5:1 d5 c5:2 | > d5:1 b4 g4:1.5) r:.5 | r:4 | r:4", 53, level=0.3)

    s.trim |= {"guitar": -11, "strumstick": -5, "violin": -5, "harmonica": -6, "harmonica_short": -8, "violins": -5, "violas": -1, "cellos": 0, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.9), (11, 0.9), (12, 0.75), (19, 0.72), (20, 0.78), (27, 0.78), (28, 0.72), (35, 0.72), (36, 0.92), (43, 0.9), (44, 0.72), (52, 0.7), (53, 0.95), (56, 0.95)])  # fmt: skip
