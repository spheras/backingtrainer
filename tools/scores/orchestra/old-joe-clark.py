"""Old Joe Clark: in those mountains everybody has a story of old Joe, and each one is a bigger lie than the one before. So the band goes on in the same way: each time round
somebody else sits down by the fire and makes it bigger, and at the end nobody knows who he was.

Who plays, and why. Strumstick: it has the strings of the mountain dulcimer, and the tune is in the same old scale. Solo violin with an open string below: the first who remembers
him. Frame drum: the heel on the earth. Plucked strings: those who laugh. Piano: the fire. Violins, violas and cellos in bare fifths: the mountain, older than Joe. Horns: the
night, at the back."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It has dozens of verses, and there is always one more. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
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

    def drone(a, b, level, dyn="p"):
        """The open strings, and a finger that moves over them"""
        g = "[g3 d4]:.5. r [g3 d4]:.25 [g3 d4] [g3 d4]:.5."
        f = "[f3 c4]:.5. r [f3 c4]:.25 [f3 c4] [f3 c4]:.5."
        p("strumstick", f"{dyn} " + bars(" ".join(f if k == "F" else g for k in (h[0], h[2])) for h in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: by the fire
    p("strumstick", "p [g3 d4]:.5. r [g3 d4]:.25 [g3 d4] [g3 d4]:.5. [g3 d4]. r [g3 d4]:.25 [g3 d4] [g3 d4]:.5. | [g3 c4]:.5. r [g3 c4]:.25 [g3 c4] [g3 c4]:.5. [g3 c4]. r [g3 c4]:.25 [g3 c4] [g3 c4]:.5. | [g3 d4]:.5. r [g3 d4]:.25 [g3 d4] [g3 d4]:.5. [g3 d4]. r [g3 d4]:.25 [g3 d4] [g3 d4]:.5. | > [a3 d4]:1. r [a3 d4]. r", 0, level=0.48)  # fmt: skip
    s.beat("frame_drum", "x...x...", 0, 3, level=0.16)

    # 4-19: the first who remembers him
    drone(4, 20, 0.42)
    feet("guitar", 12, 20, 0.42)
    p("violin", "p < ([d4 g4]:4~ | [d4 g4]:3.6) r:.4 | p < ([d4 g4]:4 | > a4:2 f4:1.5) r:.5 | p < ([d4 g4]:4~ | [d4 g4]:3.6) r:.4 | p < ([d4 g4]:2 [c4 f4] | > [d4 g4]:2.5) r:1.5", 12, level=0.38)  # fmt: skip
    s.beat("frame_drum", "x...x.x.", 4, 15, level=0.16)

    # 20-35: those who laugh
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.32)
    feet("basses_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.36, "p", True)
    off("violins_pizz", 28, 36, 0.32)
    s.beat("frame_drum", "x...x...", 20, 15, level=0.18)

    # 36-51: the fire, and the mountain
    wet = {"G": "g2:.5 d3 g3 b3 d4 b3 g3 d3", "F": "f2:.5 c3 f3 a3 c4 a3 f3 c3"}
    p("piano", "p " + bars(wet[h[0]] if h[0] == h[2] else "g2:.5 d3 g3 d3 f2 c3 f3 a3" for h in song[36:51]) + " | > g2:.5 d3 g3 b3 d4:1.6 r:.4", 36, level=0.46)  # fmt: skip
    p("violins", legato("ppp < g4:4~ | g4 | pp g4 | > a4:2 f4:1.6 r:.4 | ppp < g4:4~ | g4 | pp d4:2 f4 | > g4:3.6 r:.4 | ppp < d4:4 | g4 | pp d4 | > f4:3.6 r:.4 | ppp < d4:4 | g4 | pp d4:2 c4 | > b3:3 r:1"), 36)  # fmt: skip
    p("violas", legato("ppp < d4:4~ | d4 | pp d4 | > c4:3.6 r:.4 | ppp < d4:4~ | d4 | pp b3:2 c4 | > d4:3.6 r:.4 | ppp < b3:4 | d4 | pp b3 | > c4:3.6 r:.4 | ppp < b3:4 | d4 | pp b3:2 a3 | > g3:3 r:1"), 36)  # fmt: skip
    p("cellos", legato("ppp < [g2 d3]:4~ | [g2 d3]~ | pp [g2 d3] | > [f2 c3]:3.6 r:.4 | ppp < [g2 d3]:4~ | [g2 d3]~ | pp [g2 d3]:2 [f2 c3] | > [g2 d3]:3.6 r:.4 | ppp < [g2 d3]:4~ | [g2 d3]~ | pp [g2 d3] | > [f2 c3]:3.6 r:.4 | ppp < [g2 d3]:4~ | [g2 d3]~ | pp [g2 d3]:2 [f2 c3] | > [g2 d3]:3 r:1"), 36)  # fmt: skip
    p(
        "horn",
        legato("ppp < g3:4 | b3 | pp g3 | > a3:3.6 r:.4 | ppp < g3:4 | b3 | pp g3:2 a3 | > b3:3 r:1"),
        44,
    )

    # 52-67: and nobody knows who he was
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    drone(52, 67, 0.36, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    p("violins", legato("p < d4:4 | g4 | mp d4 | > f4:3.6 r:.4 | p < d4:4 | g4 | mp d4:2 c4 | > d4:3.6 r:.4 | p < g4:4 | b4 | mp g4 | > f4:3.6 r:.4 | p < g4:4 | b4 | mp g4:2 f4 | > g4:3 r:1"), 52)  # fmt: skip
    p("violas", legato("p < b3:4 | d4 | mp b3 | > c4:3.6 r:.4 | p < b3:4 | d4 | mp b3:2 a3 | > b3:3.6 r:.4 | p < d4:4~ | d4 | mp d4 | > c4:3.6 r:.4 | p < d4:4~ | d4 | mp d4:2 c4 | > d4:3 r:1"), 52)  # fmt: skip
    p("cellos", legato("p < g3:4~ | g3 | mp g3 | > f3:3.6 r:.4 | p < g3:4~ | g3 | mp g3:2 f3 | > g3:3.6 r:.4 | p < g3:4~ | g3 | mp g3 | > f3:3.6 r:.4 | p < g3:4~ | g3 | mp g3:2 f3 | > g2:3 r:1"), 52)  # fmt: skip
    p("horn", legato("pp < d4:4~ | d4 | p d4 | > c4:3.6 r:.4 | pp < d4:4~ | d4 | p d4:2 c4 | > b3:3 r:1"), 60)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)
    s.beat("frame_drum", "x.x.x.xx", 52, 15, level=0.2)
    s.beat("clap", "..x...x.", 60, 7, level=0.18)

    # 68-71: the last one puts out the fire
    drone(68, 70, 0.42)
    p("strumstick", "> [g3 d4]:1. r [f3 c4]. r | pp [g3 d4]:3. r:1", 70, level=0.42)
    p("violin", "p < ([d4 g4]:4~ | [d4 g4]:2 [c4 f4] | > [d4 g4]:4~ | [d4 g4]:3.5) r:.5", 68, level=0.36)

    s.trim |= {"guitar": -11, "strumstick": -5, "violin": -5, "violins": -5, "violins_pizz": -3, "violas": -1, "cellos": -1, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.9), (19, 0.85), (20, 0.78), (35, 0.76), (36, 0.72), (51, 0.68), (52, 0.48), (67, 0.46), (68, 0.95), (71, 0.95)])  # fmt: skip
