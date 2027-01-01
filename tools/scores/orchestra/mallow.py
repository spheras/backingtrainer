"""The Rakes of Mallow: young men with money and no sense, who came to take the waters of the town of Mallow and drank everything else. It begins with good manners, in the assembly room
of the baths, with a harpsichord; the good manners last for one page.

Who plays, and why. Harpsichord: the assembly room. Plucked strings: bows and curtsies. Solo violin: the fiddler who was waiting outside. Guitar and frame drum: the tavern across
the road. Bassoon: the one who cannot stand up any more. Violins, violas and cellos: the whole street. Piano: the landlady, who wants to close."""

from bt.band import legato

HALL = 1.5
LOUDNESS = -19.0
ROUND = (68, 4)
WHY = (
    "It is a polka, and those never went home. The four bars after the last note are for the last time only."
)
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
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

    # 0-3: with good manners
    feet("harpsichord", 0, 3, 0.46)
    off("harpsichord", 0, 3, 0.36)
    p("harpsichord", "p d3:1. r [d3 a3 c4 f#4]!:1 r", 3, level=0.46)

    # 4-19: the assembly room
    feet("harpsichord", 4, 20, 0.44)
    off("harpsichord", 4, 20, 0.34)
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.36)

    # 20-35: the one who was waiting outside
    feet("guitar", 20, 36, 0.46)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.42)
    p("violin", "p < ([d4 g4]:4 | [d4 g4]:2 > [a3 f#4]:1.5) r:.5 | p < ([d4 g4]:4 | [d4 g4]:2 > [a3 f#4]:1.5) r:.5 | p < ([e4 g4]:4 | [d4 g4]:2 > [e4 g4]:1.5) r:.5 | p < ([c4 e4]:2 [a3 d4] | > [b3 d4]:2.5) r:1.5", 20, level=0.34)  # fmt: skip
    off("violas_pizz", 28, 36, 0.36, "p", True)
    s.beat("frame_drum", "x..xx.x.", 20, 15, level=0.16)

    # 36-51: the one who cannot stand up
    feet("bassoon", 36, 52, 0.4)
    off("violas_pizz", 36, 52, 0.38)
    off("violins_pizz", 44, 52, 0.3, "p", True)
    feet("basses_pizz", 36, 52, 0.38)
    s.beat("tambourine", "..o...o.", 36, 15, level=0.14)

    # 52-67: the whole street
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    off("guitar", 52, 67, 0.34, "p", True)
    p("violins", legato("p < d4:4 | g4:2 f#4 | mp d4:4 | > g4:2 f#4:1.6 r:.4 | p < g4:4~ | g4 | mp e4:2 c4 | > b3:3.6 r:.4 | p < b4:4 | g4:2 f#4 | mp b4:4 | > g4:2 f#4:1.6 r:.4 | p < g4:4~ | g4 | mp e4:2 > c4 | b3:3 r:1"), 52)  # fmt: skip
    p("violas", legato("p < b3:4 | d4:2 c4 | mp b3:4 | > d4:2 c4:1.6 r:.4 | p < e4:4 | d4:2 b3 | mp c4 a3 | > g3:3.6 r:.4 | p < d4:4~ | d4:2 c4 | mp d4:4~ | > d4:2 c4:1.6 r:.4 | p < e4:4 | d4:2 b3 | mp c4 > a3 | g3:3 r:1"), 52)  # fmt: skip
    p("cellos", legato("p < g3:4~ | g3:2 d3 | mp g3:4~ | > g3:2 d3:1.6 r:.4 | p < e3:4 | g3:2 e3 | mp a3 d3 | > g3:3.6 r:.4 | p < g3:4~ | g3:2 d3 | mp g3:4~ | > g3:2 d3:1.6 r:.4 | p < e3:4 | g3:2 e3 | mp a3 > d3 | g2:3 r:1"), 52)  # fmt: skip
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)
    s.beat("frame_drum", "x..xx.x.", 52, 15, level=0.18)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.16)

    # 68-71: the good manners, the day after
    p("harpsichord", "p c3:1. [g3 c4 e4]:.5. r g2:1. [g3 c4 e4]:.5. r | g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | > d3:1. [f#3 a3 c4]:.5. r a2:1. [f#3 a3 c4]:.5. r | [g2 d3 g3 b3]!:3 r:1", 68, level=0.42)  # fmt: skip

    s.trim |= {"harpsichord": -7, "guitar": -11, "violin": -5, "violins": -2, "violins_pizz": -2, "violas": 0, "cellos": 2, "bassoon_short": -7, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.95), (19, 0.9), (20, 0.9), (35, 0.85), (36, 1.15), (51, 1.1), (52, 0.66), (67, 0.64), (68, 1), (71, 1)])  # fmt: skip
