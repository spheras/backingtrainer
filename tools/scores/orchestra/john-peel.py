"""John Peel: a neighbour who got up before the sun every morning, put on a grey coat and blew a horn until the whole valley was awake. Those who sing it were still in bed. The horn
is heard from far away, then under the window, and in the end one gets up, because there is no other way.

Who plays, and why. Horns: the horn, naturally, and it only plays the notes that a horn without valves has. Guitar: who tells it, by the fire. Bassoon: one of the dogs. Plucked
strings: the other dogs. Violins, violas and cellos: the mist going up. Piano: the whole village, up at last. Frame drum: hoofs."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -19.0
ROUND = (37, 4)
WHY = "It is a song of the morning, and there is one every day. The four bars after the last note are for the last time only."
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

    # 0-3: far away
    p(
        "horn",
        "pp < (d4:1 g4:.9) r:.1 (d4:1 g4:.9) r:.1 | r:4 | pp d4:.5. d4. g4. d4. > (g4:1.9) r:.1 | r:4",
        0,
        level=0.36,
    )
    p("cellos", legato("ppp < [g2 d3]:4~ | pp [g2 d3]~ | [g2 d3]~ | > [g2 d3]:3.5 r:.5"), 0)

    # 4-11: by the fire
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.36)
    p("cellos", legato("ppp < g3:4~ | pp g3 | > f#3~ | f#3:3.6 r:.4 | ppp < g3:4~ | pp > g3:4 | g3:2 d3 | f#3:2 g3:1.6 r:.4"), 4)  # fmt: skip

    # 12-19: the dogs
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    p("bassoon", "r:4 | r:2 p g2:.5. b2. d3. r | r:4 | r:2 p a2:.5. c3. d3. r | r:4 | r:4 | r:4 | r:3 p g2:.5. r", 12, level=0.34)  # fmt: skip
    p("horn", "r:4 | r:4 | r:4 | r:4 | r:2 pp d4:.5. d4. g4. r | r:4 | r:4 | r:4", 12, level=0.32)
    s.beat("frame_drum", "x..xx..x", 12, 7, level=0.14)

    # 20-27: the mist goes up
    feet("harp", 20, 28, 0.42)
    off("harp", 20, 28, 0.38)
    feet("basses_pizz", 20, 28, 0.38)
    p("violins", legato("ppp < g4:4~ | pp g4 | > f#4~ | f#4:3.6 r:.4 | ppp < d4:4 | pp e4:2 g4 | > e4 d4 | f#4 d4:1.6 r:.4"), 20)  # fmt: skip
    p(
        "violas",
        legato(
            "ppp < d4:4~ | pp d4 | > c4~ | c4:3.6 r:.4 | ppp < b3:4 | pp c4:2 d4 | > c4 b3 | c4 b3:1.6 r:.4"
        ),
        20,
    )
    p("cellos", legato("ppp < b3:4~ | pp b3 | > a3~ | a3:3.6 r:.4 | ppp < g3:4~ | pp g3:2 b3 | > g3:4 | a3:2 g3:1.6 r:.4"), 20)  # fmt: skip

    # 28-36: everybody up
    feet("piano", 28, 35, 0.5, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    off("violas_pizz", 28, 35, 0.34, "p", True)
    p(
        "violins",
        legato(
            "p < b4:4~ | mp b4 | > a4~ | a4:3.6 r:.4 | p < d4:4 | mp a4:2 g4 | > e4 d4 | f#4 d4~ | d4:3.5 r:.5"
        ),
        28,
    )
    p("cellos", legato("p < g3:4~ | mp g3 | > f#3~ | f#3:3.6 r:.4 | p < g3:4~ | mp g3:2 b3 | > g3:4 | a3:2 g2~ | g2:3.5 r:.5"), 28)  # fmt: skip
    p("horn", "p (g4:1 d4 g4 > d4:.9) r:.1 | r:4 | p (d4:1 a3 d4 > a3:.9) r:.1 | r:4 | p (g4:1 d4 b3 > g3:.9) r:.1 | r:4 | r:4 | r:2 p < (d4:2~ | > d4:3.5) r:.5", 28, level=0.34)  # fmt: skip
    p("piano", "mp d3:1. [f#3 a3 c4]:.5. r [g2 d3 g3 b3]!:2~ | > [g2 d3 g3 b3]:3.5 r:.5", 35, level=0.46)
    s.beat("frame_drum", "x..xx..x", 28, 7, level=0.18)
    s.beat("tambourine", "..o...o.", 28, 7, level=0.16)

    # 37-40: on the other side of the hill
    p(
        "horn",
        "pp < (d4:1 g4:.9) r:.1 (d4:1 g4:.9) r:.1 | r:4 | ppp < (d4:1 g4:.9) r:.1 (d4:1 g4:.9) r:.1 | r:4",
        37,
        level=0.3,
    )
    p("cellos", legato("ppp < [g2 d3]:4~ | [g2 d3]~ | > [g2 d3]~ | [g2 d3]:3.5 r:.5"), 37)
    p("harp", "r:4 | r:4 | r:4 | pp [g2 d3 g3 b3 d4]!:4", 37, level=0.38)

    s.trim |= {"guitar": -11, "harp": -4, "horn": -2, "horn_short": -4, "bassoon_short": -7, "violins": -2, "violas": 0, "cellos": 2, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1.2), (4, 1), (11, 1), (12, 1.15), (19, 1.1), (20, 0.95), (27, 0.9), (28, 0.66), (36, 0.64), (37, 1.2), (40, 1.2)])  # fmt: skip
