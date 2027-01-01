"""Little Brown Jug: a couple who own nothing but a jug, and are very happy with it. The jug plays: who blows across its mouth gets one low note, and with that there is a
band. By the end the jug has hired a dance orchestra.

Who plays, and why. Bassoon: the jug, and it has a verse of its own. Upright piano: the one of the saloon, a little tired. Strumstick: the husband. Clarinet and muted trumpet:
the dance orchestra that made the song famous seventy years later, and that only comes in the second half. Violins and violas: what the two of them think of each other.
Trombone: the cork. Snare with brushes, woodblock and hi-hat: feet on the boards."""

from bt.band import legato

HALL = 1.3
LOUDNESS = -18.5
ROUND = (52, 4)
WHY = "It is a drinking song, and a jug is never empty. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "G7": ("g2", "d3", "[f3 g3 b3]"),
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

    def jug(a, b, level, dyn="p"):
        """The last beat blows from below to the next bar"""
        up = {"C": "c3:1. g2. c3. g2:.5. a2.", "F": "f2:1. c3. f2. f2:.5. f#2.", "G7": "g2:1. d3. g2. a2:.5. b2.", "D7": "f2:1. c3. d3. d2:.5. f#2."}  # fmt: skip
        p("bassoon", f"{dyn} " + bars(up[h[0] if h[3] != "D7" else "D7"] for h in song[a:b]), a, level=level)

    # 0-3: the jug blows
    p("bassoon", "p c3:1. g2. c3. g2:.5. a2. | f2:1. c3. f2. f2:.5. f#2. | c3:1. g2. c3. g2:.5. a2. | mp g2:1. r g2:.5. r r:1", 0, level=0.5)  # fmt: skip
    p("piano_upright", "r:4 | r:1 p [a3 c4 f4]:.5. r r:1 [a3 c4 f4]:.5. r | r:1 [g3 c4 e4]:.5. r r:1 [g3 c4 e4]:.5. r | [f3 g3 b3]:1. r [f3 g3 b3]:.5. r r:1", 0, level=0.4)  # fmt: skip

    # 4-11: nothing but a jug
    jug(4, 12, 0.42)
    off("strumstick", 4, 12, 0.4)
    s.beat("claves", "....x...", 4, 7, level=0.16)

    # 12-19: and a piano
    feet("piano_upright", 12, 20, 0.44)
    off("piano_upright", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.44)
    off("strumstick", 12, 20, 0.34, "p", True)
    s.beat("hihat", "..x...x.", 12, 8, level=0.18)

    # 20-27: what they think of each other
    feet("piano_upright", 20, 28, 0.42)
    off("piano_upright", 20, 28, 0.34)
    feet("basses_pizz", 20, 28, 0.44)
    p(
        "violins",
        legato("pp < g4:4 | a4 | p f4 | > e4:3.6 r:.4 | pp < g4:4 | a4:2 f#4 | p f4:4 | > e4:3 r:1"),
        20,
    )
    p("violas", legato("pp < e4:4 | f4 | p d4 | > c4:3.6 r:.4 | pp < e4:4 | c4 | p d4 | > c4:3 r:1"), 20)
    p(
        "cellos",
        legato("pp < c3:4 | f3 | p g3 | > g3:3.6 r:.4 | pp < c3:4 | f3:2 d3 | p g3:4 | > c3:3 r:1"),
        20,
    )

    # 28-35: the jug has the floor
    jug(28, 36, 0.5, "mp")
    off("violas_pizz", 28, 36, 0.38)
    off("strumstick", 28, 36, 0.36, "p", True)
    s.beat("claves", "..x...xx", 28, 7, level=0.16)

    # 36-43: the dance orchestra
    feet("piano_upright", 36, 44, 0.44)
    off("piano_upright", 36, 44, 0.34)
    feet("basses_pizz", 36, 44, 0.46)
    riff = {"C": "r:1.5 [e4 g4]:.5. r [e4 g4]. r:1", "F": "r:1.5 [f4 c5]:.5. r [f4 c5]. r:1", "G7": "r:1.5 [f4 b4]:.5. r [f4 b4]. r:1"}  # fmt: skip
    p("trumpet_muted", "p " + bars(riff[h[0]] for h in song[36:44]), 36, level=0.34)
    p("trombone", "p " + bars(f"{V[h[0]][1]}:1. r:3" for h in song[36:44]), 36, level=0.3)
    p("clarinet", "r:4 | r:2 p (c5:.5 a4 f4. r) | r:4 | r:2 p (c5:.5 g4 e4. r) | r:4 | r:2 p (f4:.5 a4 c5. r) | r:4 | r:3 p (g4:.5 a4)", 36, level=0.38)  # fmt: skip
    s.beat("hihat", "x.xxx.xx", 36, 8, level=0.18)
    s.beat("snare_tap", "..o...o.", 36, 8, level=0.18)

    # 44-51: everybody, and the jug
    feet("piano_upright", 44, 52, 0.48, "mp")
    off("piano_upright", 44, 52, 0.38, "mp")
    feet("basses_pizz", 44, 52, 0.48, "mp")
    jug(44, 51, 0.36)
    p("trumpet_muted", "mp " + bars(riff[h[0]] for h in song[44:51]) + " | [e4 g4]:1. r:3", 44, level=0.34)
    p("trombone", "p " + bars(f"{V[h[0]][1]}:1. r:3" for h in song[44:51]), 44, level=0.32)
    p(
        "violins",
        legato("p < g4:4 | a4 | mp f4 | > e4:3.6 r:.4 | p < g4:4 | a4:2 f#4 | mp f4:4 | > e4:3 r:1"),
        44,
    )
    p("violas", legato("p < e4:4 | f4 | mp d4 | > c4:3.6 r:.4 | p < e4:4 | c4 | mp d4 | > c4:3 r:1"), 44)
    p(
        "cellos",
        legato("p < c3:4 | f3 | mp g3 | > g3:3.6 r:.4 | p < c3:4 | f3:2 d3 | mp g3:4 | > c3:3 r:1"),
        44,
    )
    s.beat("hihat", "x.xxx.xx", 44, 7, level=0.2)
    s.beat("snare_tap", "..o...o.", 44, 7, level=0.2)

    # 52-55: the last drop
    p(
        "bassoon",
        "p f2:1. c3. f2. f2:.5. f#2. | c3:1. g2. c3. r | mp g2:1. a2. b2. r | c3:1. g2. c3. r",
        52,
        level=0.46,
    )
    p("piano_upright", "p r:1 [a3 c4 f4]:.5. r r:1 [a3 c4 f4]:.5. r | r:1 [g3 c4 e4]:.5. r r:1 [g3 c4 e4]:.5. r | [f3 g3 b3]:1. [f3 a3 c4]. [f3 g3 d4]. r | mp [e3 g3 c4]:1. r [c3 g3 c4 e4]. r", 52, level=0.44)  # fmt: skip
    p("basses_pizz", "r:4 | r:4 | r:4 | mp c3:1. r c2. r", 52, level=0.44)

    s.trim |= {"piano_upright": -3, "strumstick": -5, "bassoon_short": -7, "violins": -5, "violas": -1, "cellos": 0, "clarinet": -4, "clarinet_short": -6, "trumpet_muted": -6, "trombone_short": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.35), (11, 1.35), (12, 0.75), (19, 0.8), (20, 0.62), (27, 0.62), (28, 0.85), (35, 0.85), (36, 0.66), (43, 0.64), (44, 0.5), (51, 0.5), (52, 0.95), (55, 0.95)])  # fmt: skip
