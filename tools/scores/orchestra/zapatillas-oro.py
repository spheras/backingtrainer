"""Oh, Dem Golden Slippers: somebody keeps in a box the shoes they will wear on the great day. First they are only looked at, by lamplight; then they are tried on, in the
kitchen; and in the end the day has come, and there is a parade down the street.

Who plays, and why. Guitar and strumstick: the kitchen. Upright piano: the room with the good furniture. Solo violin: who looks at the shoes. Violins, violas and cellos: what one
imagines with the box open. Glockenspiel: the gold, four times. Trumpets, trombone, tuba and snare: the parade, that still goes past every New Year's Day in Philadelphia with this
tune."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -19.0
ROUND = (68, 4)
WHY = "It is a parade, and a parade goes round the block. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 c4 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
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
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst or "trumpet" in inst else x

        beat = "r:.5 {0}:.5. r {1}." if quick else "r:1 {1}:.5. r"
        p(inst, f"{dyn} " + bars(beat.format(c(h[0]), c(h[1])) + " " + beat.format(c(h[2]), c(h[3])) for h in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: the box
    p("violin", "p < (f#4:2 a4 | > b4:2 g4 | pp f#4:2 a4 | > g4:2.5) r:1.5", 0, level=0.42)
    p(
        "guitar",
        "p [d3 a3 d4]!:4 | [g2 d3 g3 b3]!:4 | [d3 a3 d4 f#4]!:4 | > [a2 e3 g3 c#4]!:2.5 r:1.5",
        0,
        level=0.44,
    )

    # 4-19: in the kitchen
    feet("guitar", 4, 20, 0.46)
    off("guitar", 4, 20, 0.34)
    off("strumstick", 12, 20, 0.36, "p", True)
    feet("basses_pizz", 12, 20, 0.42)
    s.beat("cajon", "x...x...", 12, 8, level=0.16)

    # 20-35: with the box open
    feet("piano_upright", 20, 36, 0.44)
    off("piano_upright", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.42)
    p("violins", legato("pp < f#4:4~ | f#4 | p g4 | > g4:2 g#4:1.6 r:.4 | pp < a4:4 | g4 | p f#4:2 g4 | > a4:3.6 r:.4 | pp < f#4:4 | a4 | p g4 | > e4:2 g#4:1.6 r:.4 | pp < a4:4 | c#5 | p a4:2 > g4 | f#4:3 r:1"), 20)  # fmt: skip
    p("violas", legato("pp < d4:4 | c4 | p b3 | > b3:2 d4:1.6 r:.4 | pp < e4:4 | c#4 | p a3:2 c#4 | > d4:2 c#4:1.6 r:.4 | pp < d4:4 | c4 | p b3 | > b3:2 d4:1.6 r:.4 | pp < e4:4 | g4 | p d4:2 > c#4 | a3:3 r:1"), 20)  # fmt: skip
    p("cellos", legato("pp < d3:4 | f#3 | p g3 | > e3:3.6 r:.4 | pp < a3:4 | e3 | p d3:2 e3 | > d3:2 a2:1.6 r:.4 | pp < d3:4 | f#3 | p g3 | > e3:3.6 r:.4 | pp < a3:4 | e3 | p d3:2 > a2 | d3:3 r:1"), 20)  # fmt: skip
    p("glockenspiel", "r:1 p f#5:.5 a5 d6:2 | " + "r:4 | " * 7 + "r:1 f#5:.5 a5 d6:2", 20, level=0.22)

    # 36-51: they are tried on
    feet("piano_upright", 36, 52, 0.46)
    off("strumstick", 36, 52, 0.36, "p", True)
    off("violas_pizz", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.44)
    p("violin", "r:4 | r:2 p < (a4:.5 f#4 a4. r) | r:4 | r:2 p < (g4:.5 e4 c#4. r) | r:4 | r:2 p < (c#4:.5 e4 g4. r) | r:4 | r:4", 44, level=0.36)  # fmt: skip
    s.beat("snare_tap", "..o...o.", 36, 15, level=0.18)

    # 52-67: and the day has come
    feet("piano_upright", 52, 67, 0.46, "mp")
    off("piano_upright", 52, 67, 0.36, "mp")
    feet("tuba_short", 52, 67, 0.36, "mp")
    off("trumpet_short", 60, 67, 0.3, "p")
    p("trombone", legato("p < f#3:4 | a3 | mp b3 | > b3:2 g#3:1.6 r:.4 | p < a3:4 | g3 | mp f#3:2 a3 | > a3:3.6 r:.4 | p < f#3:4 | a3 | mp b3 | > b3:2 g#3:1.6 r:.4 | p < a3:4 | g3 | mp a3:2 > g3 | f#3:3 r:1"), 52, level=0.3)  # fmt: skip
    p("violins", legato("p < f#4:4 | a4 | mp g4 | > g4:2 g#4:1.6 r:.4 | p < a4:4 | g4 | mp f#4:2 g4 | > a4:3.6 r:.4 | p < f#4:4 | a4 | mp g4 | > g4:2 g#4:1.6 r:.4 | p < a4:4 | c#5 | mp a4:2 > g4 | f#4:3 r:1"), 52)  # fmt: skip
    p("violas", legato("p < d4:4 | c4 | mp d4 | > e4:2 d4:1.6 r:.4 | p < e4:4 | c#4 | mp a3:2 c#4 | > d4:2 c#4:1.6 r:.4 | p < d4:4 | c4 | mp d4 | > e4:2 d4:1.6 r:.4 | p < e4:4 | g4 | mp d4:2 > c#4 | a3:3 r:1"), 52)  # fmt: skip
    p("piano_upright", "mp [d3 f#3 a3 d4]:3. r:1", 67, level=0.46)
    s.beat("bass_drum", "x...x...", 52, 15, level=0.18)
    s.beat("snare_tap", "..o.o.o.", 52, 15, level=0.2)
    p("glockenspiel", "r:4 | r:1 p f#5:.5 a5 d6:2", 59, level=0.22)

    # 68-71: back into the box
    p(
        "guitar",
        "p [g2 d3 g3 b3]!:4 | [d3 a3 d4 f#4]!:4 | > [a2 e3 g3 c#4]!:4 | pp [d3 a3 d4 f#4]!:3.5 r:.5",
        68,
        level=0.44,
    )
    p("violin", "p < (b4:2 d5 | > a4:2 f#4 | pp g4:2 e4 | > d4:3.5) r:.5", 68, level=0.38)
    p("glockenspiel", "r:1 p f#5:.5 a5 d6:2", 71, level=0.2)

    s.trim |= {"guitar": -11, "strumstick": -6, "piano_upright": -3, "violin": -5, "violins": -5, "violas": -1, "cellos": 0, "trombone": -2, "tuba_short": -4, "trumpet_short": -5, "basses_pizz": -4, "glockenspiel": -8}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.95), (19, 0.9), (20, 0.68), (35, 0.66), (36, 0.8), (51, 0.76), (52, 0.48), (67, 0.46), (68, 0.95), (71, 0.95)])  # fmt: skip
